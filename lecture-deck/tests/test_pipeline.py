"""The deck pipeline must stay reproducible and single-source."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import deck  # noqa: E402

EXAMPLE = ROOT / "courses" / "example"


class TemplateTests(unittest.TestCase):
    def test_template_has_every_placeholder(self):
        template = (ROOT / "template" / "deck.html").read_text(encoding="utf-8")
        for key in deck.PLACEHOLDERS:
            self.assertIn(key, template)


class RenderTests(unittest.TestCase):
    def test_one_deck_renders_clean(self):
        data = json.loads((EXAMPLE / "decks" / "lec01.json").read_text(encoding="utf-8"))
        html = deck.render(data)
        self.assertEqual(deck.validate(html), [])
        self.assertIn('<section id="map"', html)
        self.assertNotIn("{{", html)

    def test_output_is_self_contained(self):
        data = json.loads((EXAMPLE / "decks" / "lec01.json").read_text(encoding="utf-8"))
        html = deck.render(data)
        self.assertNotRegex(html, r"https?://")

    def test_validate_catches_broken_svg(self):
        data = json.loads((EXAMPLE / "decks" / "lec01.json").read_text(encoding="utf-8"))
        broken = deck.render(data).replace("</section>", "<svg><g></svg></section>", 1)
        self.assertTrue(any("SVG" in item for item in deck.validate(broken)))

    def test_validate_catches_external_link(self):
        self.assertTrue(any("外部链接" in item for item in deck.validate('<section id="a"></section><a href="https://x.y"></a>')))


class ManifestTests(unittest.TestCase):
    def test_manifest_matches_files_on_disk(self):
        manifest = json.loads((EXAMPLE / "course.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(manifest["decks"]), 1)
        for item in manifest["decks"]:
            self.assertTrue((EXAMPLE / item["data"]).is_file(), item["data"])
            data = json.loads((EXAMPLE / item["data"]).read_text(encoding="utf-8"))
            self.assertEqual(data["source"]["pdf"], item["pdf"])


if __name__ == "__main__":
    unittest.main()
