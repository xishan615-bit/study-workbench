"""Prompt contract: the tutor prompt shipped with the project must stay "ambitious + verifiable"."""
import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent.parent


class PromptContractTests(unittest.TestCase):
    def test_tutor_prompt_keeps_success_criterion_and_self_check(self):
        source = (ROOT / "study_workbench" / "app.py").read_text(encoding="utf-8")
        prompt = re.search(r'prompt = """(.*?)"""', source, re.S).group(1)
        for needle in ("唯一验收标准", "交卷自检", "p.页码", "不许编"):
            self.assertIn(needle, prompt)
        # the ambition must be a falsifiable outcome, not an adjective
        self.assertIn("做满分", prompt)
        self.assertIn("还得再问一遍", prompt)


if __name__ == "__main__":
    unittest.main()
