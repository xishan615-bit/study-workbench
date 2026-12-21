import json
from pathlib import Path
import re
import shutil
import uuid
import threading
import unittest
from contextlib import contextmanager
from http.client import HTTPConnection

from study_workbench.app import STATE_NAME, WorkbenchServer


BASE = Path(__file__).resolve().parent.parent / "_work" / "test-runs"


@contextmanager
def workspace_dir():
    """Sandbox-friendly stand-in for TemporaryDirectory (new dirs under the repo)."""
    BASE.mkdir(parents=True, exist_ok=True)
    path = BASE / uuid.uuid4().hex[:10]
    path.mkdir()
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


@contextmanager
def running_workbench(workspace, tutor=None):
    options = {"tutor": tutor} if tutor is not None else {}
    server = WorkbenchServer(("127.0.0.1", 0), workspace, workspace / STATE_NAME, **options)
    worker = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
    worker.start()
    try:
        yield server.server_port
    finally:
        server.shutdown()
        server.server_close()
        worker.join()


def request(port, method, path, payload=None):
    connection = HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        headers = {"Origin": f"http://127.0.0.1:{port}", "Content-Type": "application/json"}
        data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        connection.request(method, path, body=data, headers=headers)
        response = connection.getresponse()
        return response.status, response.read().decode("utf-8")
    finally:
        connection.close()


class WorkbenchTests(unittest.TestCase):
    def test_reopens_last_position_draft_and_conversation_from_disk(self):
        with workspace_dir() as workspace:
            current = {
                "node": "p-value",
                "scroll": 742,
                "quote": "at least as extreme",
                "rev": 10,
                "threads": {
                    "p-value": {
                        "messages": [{"role": "user", "text": "包括等号吗？"}],
                        "draft": "还没确认的草稿",
                        "notes": [{"text": "至少一样极端，包含等号。"}],
                    }
                },
            }
            with running_workbench(workspace) as port:
                self.assertEqual(request(port, "POST", "/api/state", current)[0], 200)
                stale = dict(current, rev=8, scroll=0)
                self.assertEqual(request(port, "POST", "/api/state", stale)[0], 200)
            with running_workbench(workspace) as port:
                status, state = request(port, "GET", "/api/state")
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(state), current)

    def test_exports_confirmed_notes_without_dialogue_or_drafts(self):
        with workspace_dir() as workspace:
            state = {
                "rev": 1, "node": "p-value",
                "threads": {
                    "p-value": {
                        "draft": "未确认说明",
                        "notes": [{"text": "已确认笔记"}],
                        "messages": [{"role": "user", "text": "个人问答内容"}],
                    }
                },
            }
            with running_workbench(workspace) as port:
                self.assertEqual(request(port, "POST", "/api/state", state)[0], 200)
                status, html = request(port, "GET", "/export")
                self.assertEqual(status, 200)
                saved = re.search(r'id="export-data" type="application/json">(.*?)</script>', html)
                self.assertIsNotNone(saved)
                self.assertEqual(json.loads(saved[1]), {"threads": {"p-value": {"notes": [{"text": "已确认笔记"}]}}})
                course = re.search(r'id="course-data" type="application/json">(.*?)</script>', html)
                self.assertIsNotNone(course)
                bundled = json.loads(course[1])
                bayes = next(node for node in bundled["nodes"] if node["id"] == "bayes")
                self.assertIn("蓝章", bayes["beginner"][0])
                self.assertNotIn("个人问答内容", html)
                self.assertNotIn("未确认说明", html)

    def test_uses_workspace_catalog_for_full_course_and_export(self):
        catalog = {
            "groups": [["1.1", "计数"]],
            "nodes": [{
                "id": "roll-a-die", "section": "1.1", "title": "掷骰子", "en": "Rolling a die",
                "refs": [1], "zh": "公平骰子有六个等可能的结果。", "terms": "fair die（公平骰子）",
                "question": "What is the probability of rolling a six?", "answer": "One sixth.",
                "point": "数清所有等可能的结果。", "beginner": ["把骰子的六个面分别摊开来看。"],
            }],
            "pages": {"1": ["掷骰子", "1", ["roll-a-die"]]},
            "meta": {
                "full": True, "title": "测试课程", "en": "Test course", "sourcePageCount": 1,
                "initialNode": "roll-a-die", "notice": "演示数据",
                "chapters": [{
                    "id": "1", "label": "Chapter 1", "title": "计数", "en": "Counting",
                    "start": 1, "span": "1", "focus": "数结果。",
                }],
            },
        }
        with workspace_dir() as workspace:
            (workspace / "course.local.json").write_text(json.dumps(catalog), encoding="utf-8")
            with running_workbench(workspace) as port:
                for route in ("/", "/export"):
                    status, html = request(port, "GET", route)
                    self.assertEqual(status, 200)
                    expected = dict(catalog, images={})
                    course = re.search(r'id="course-data" type="application/json">(.*?)</script>', html)
                    self.assertEqual(json.loads(course[1]), expected)

    def test_question_includes_selected_sentence_and_saved_notes(self):
        observed = []

        def tutor(context):
            observed.append(context)
            return {"reply": "包括观察值。", "draft": "至少一样极端：包含等号。", "usedMemory": True, "mode": "live"}

        with workspace_dir() as workspace, running_workbench(workspace, tutor) as port:
                status, reply = request(port, "POST", "/api/ask", {
                    "id": "p-value",
                    "quote": "at least as extreme",
                    "text": "我还没理解包含等号的地方。",
                    "history": [{"role": "assistant", "text": "右尾应当看更大的值。"}],
                    "previous": ["先确认检验方向。"],
                })
        self.assertEqual(status, 200)
        answer = json.loads(reply)
        self.assertEqual(answer["draft"], "至少一样极端：包含等号。")
        self.assertTrue(answer["usedMemory"])
        self.assertEqual(observed[0]["quote"], "at least as extreme")
        self.assertEqual(observed[0]["previous"], ["先确认检验方向。"])
