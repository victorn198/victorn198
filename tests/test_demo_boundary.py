"""Offline public-lab contracts: a page visit or a shared ?demo link must not embed an external app."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
APP_HOSTS = {
    "signalpath": "signalpath-growth-intelligence.pages.dev",
    "aisleflow": "aisleflow-retail-planning.pages.dev",
    "clearline": "clearline-semantic-lab.amateei1957.chatgpt.site",
    "portsignal": "portsignal-decision-operations.amateei1957.chatgpt.site",
    "metriclab": "metric-lab-conferencia-relatorios.amateei1957.chatgpt.site",
    "marginops": "app.hex.tech",
}


class Markup(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.elements = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


def validate_page(body):
    tags = Markup(body).elements
    errors = []
    if any(tag in {"iframe", "embed", "object"} for tag, _ in tags):
        errors.append("Embed present before opt-in")
    tabs = [(tag, el) for tag, el in tags if "data-product" in el]
    if sorted(el["data-product"] for _, el in tabs) != sorted(APP_HOSTS):
        errors.append("Incomplete/duplicate demo set")
    for tag, el in tabs:
        key = el["data-product"]
        if tag != "a" or el.get("target") != "_blank" or not {"noopener", "noreferrer"}.issubset(el.get("rel", "").split()):
            errors.append("Every choice needs a protected ordinary link")
        for attr in ("href", "data-dashboard"):
            dest = urlsplit(el.get(attr, ""))
            if dest.scheme != "https" or dest.netloc != APP_HOSTS.get(key):
                errors.append("Unexpected destination for " + key)
    opening = [el for tag, el in tags if tag == "a" and el.get("id") == "open-dashboard"]
    if len(opening) != 1 or not {"noopener", "noreferrer"}.issubset(opening[0].get("rel", "").split()):
        errors.append("Direct fallback not protected")
    return errors


class DemoBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = (ROOT / "index.html").read_text(encoding="utf-8")

    def test_both_locales_expose_six_real_links_without_embedding(self):
        for home in (self.home, (ROOT / "en/index.html").read_text(encoding="utf-8")):
            self.assertEqual(validate_page(home), [])

    def test_detects_an_accidentally_eager_demo(self):
        self.assertIn("Embed present before opt-in", validate_page(self.home + '<iframe src="about:blank"></iframe>'))

    def test_detects_link_drift_even_if_the_tab_still_looks_right(self):
        changed = self.home.replace('data-dashboard="https://signalpath-growth-intelligence.pages.dev/"',
                                    'data-dashboard="https://example.invalid/"')
        self.assertIn("Unexpected destination for signalpath", validate_page(changed))


if __name__ == "__main__":
    unittest.main()
