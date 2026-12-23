from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
NEXTGEN = "https://victorn198.github.io/nextgen-analytics-platform/"
MERCORA = "https://ba9ba428-78e2-4e6e-ac79-8a6dfe44fc99.plotly.app/"
REPOS = (
    "https://github.com/victorn198/nextgen-analytics-platform",
    "https://github.com/victorn198/mercora-commerce-intelligence",
)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = []
        self.frames = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "a":
            self.anchors.append(values)
        if tag == "iframe":
            self.frames.append(values.get("src"))


class PublicEntrypoints(unittest.TestCase):
    def test_both_homes_offer_the_demo_and_its_source_without_js(self):
        for route in ("index.html", "en/index.html"):
            with self.subTest(route=route):
                parser = Links()
                parser.feed((ROOT / route).read_text(encoding="utf-8"))
                for url in (NEXTGEN, MERCORA, *REPOS):
                    self.assertIn(url, [a.get("href") for a in parser.anchors])
                for url in (NEXTGEN, MERCORA):
                    self.assertNotIn(url, parser.frames)

    def test_profile_readme_links_both_languages_to_live_demos(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for section in readme.split("## Português\n", 1)[1].split("## English\n"):
            for url in (NEXTGEN, MERCORA, *REPOS):
                self.assertIn("(" + url + ")", section)
