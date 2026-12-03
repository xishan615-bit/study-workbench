"""Workspace-local course catalog and packaged example."""
import json
import re

from .lessons.probability import GROUPS, NODES, PAGES


COURSE_FILE = "course.local.json"
EXAMPLE_INDEX = "概率与统计-复习.html"
COURSE_INDEX = "课程总复习.html"
VALID_ROLES = {"overview", "family", "method", "variant", "metric", "diagnostic"}


def load_course(workspace):
    manifest = workspace / COURSE_FILE
    if not manifest.is_file():
        return {"groups": GROUPS, "nodes": NODES, "pages": PAGES, "meta": {}}
    course = json.loads(manifest.read_text(encoding="utf-8"))
    course["pages"] = {int(page): detail for page, detail in course["pages"].items()}
    nodes = {node["id"]: node for node in course["nodes"]}
    if not nodes:
        raise ValueError("课程应至少包含一个知识点")
    groups = {group[0] for group in course["groups"]}
    if len(nodes) != len(course["nodes"]):
        raise ValueError("课程中存在重复的知识点 ID")
    for id, node in nodes.items():
        if (not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", id)
                or node["section"] not in groups
                or not node["refs"]
                or any(page not in course["pages"] for page in node["refs"])
                or any(related not in nodes for related in node.get("related", []))):
            raise ValueError(f"知识点或引用格式无效：{id}")
        if "beginner" in node and (not isinstance(node["beginner"], list)
                                   or not node["beginner"]
                                   or not all(isinstance(p, str) and p.strip() for p in node["beginner"])):
            raise ValueError(f"零基础讲解格式无效：{id}")
        if node.get("role") and node["role"] not in VALID_ROLES:
            raise ValueError(f"节点角色类型无效：{id}")
        if node.get("parent") and node["parent"] not in nodes:
            raise ValueError(f"父节点引用不存在：{id} -> {node['parent']}")
    if any(id not in nodes for _, _, ids in course["pages"].values() for id in ids):
        raise ValueError("有页码链接指向不存在的知识点")
    expected = int(course["meta"]["sourcePageCount"])
    if set(course["pages"]) != set(range(1, expected + 1)):
        raise ValueError("课程页码索引不连续")
    return course
