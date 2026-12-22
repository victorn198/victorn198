from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import shutil
import tempfile
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from scripts.check_site import BASE, PREFIX, ROUTES, local_url, site_files, stamp_assets
from scripts.preview import create_server

ROOT = Path(__file__).resolve().parents[1]


class SiteTests(unittest.TestCase):
    def test_four_translated_routes_and_asset_graph(self):
        files = site_files(ROOT)
        for r in ROUTES:
            self.assertIn(r + "index.html", files)
        self.assertIn("og.png", files)
        self.assertNotIn("README.md", files)

    def mutate(self, path, before, after, error):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for f in site_files(ROOT):
                target = root / f
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / f, target)
            file = root / path
            s = file.read_text(encoding="utf-8")
            self.assertIn(before, s)
            file.write_text(s.replace(before, after, 1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, error):
                site_files(root)

    def test_alternate_must_refer_to_other_language_of_same_surface(self):
        self.mutate(
            "en/recruiter/index.html",
            'hreflang="pt-BR" href="' + BASE + "recrutador/",
            'hreflang="pt-BR" href="' + BASE,
            "language alternates",
        )

    def test_content_not_canonicalized_to_wrong_page(self):
        self.mutate(
            "en/index.html",
            'rel="canonical" href="' + BASE + "en/",
            'rel="canonical" href="' + BASE,
            "canonical",
        )

    def test_local_assets_cannot_escape_real_mount(self):
        self.mutate(
            "index.html",
            'src="assets/editorial-v1/hero-1600.webp',
            'src="/assets/editorial-v1/hero-1600.webp',
            "escapes project mount",
        )

    def test_share_card_dimensions_match_the_actual_png(self):
        self.mutate(
            "en/recruiter/index.html",
            'property="og:image:width" content="1734"',
            'property="og:image:width" content="1740"',
            "share image dimensions",
        )

    def test_image_candidates_are_real(self):
        self.mutate(
            "index.html", "hero-800.webp 800w", "hero-800.webp 850w", "srcset width"
        )

    def test_explicit_sibling_project_is_an_external_navigation(self):
        self.assertIsNone(
            local_url(
                BASE,
                "https://victorn198.github.io/nextgen-analytics-platform/",
                sibling_project=True,
            )
        )
        with self.assertRaisesRegex(ValueError, "escapes project mount"):
            local_url(BASE, "/styles.css")

    def test_content_version_changes_only_when_its_asset_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for f in site_files(ROOT):
                dst = root / f
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / f, dst)
            before = (root / "index.html").read_bytes()
            stamp_assets(root)
            self.assertEqual(before, (root / "index.html").read_bytes())
            with (root / "styles.css").open("a") as css:
                css.write("\n/* test only */")
            with self.assertRaisesRegex(ValueError, "outdated styles.css"):
                site_files(root)
            stamp_assets(root)
            self.assertNotEqual(before, (root / "index.html").read_bytes())
            site_files(root)

    def test_real_prefix_serves_all_public_assets_and_rejects_private_or_unmounted_files(
        self,
    ):
        with redirect_stderr(StringIO()), create_server(ROOT, 0) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            urlopen = build_opener(ProxyHandler({})).open
            origin = f"http://127.0.0.1:{server.server_port}"
            try:
                for route in ROUTES:
                    with urlopen(
                        origin + PREFIX + route + "?demo=signalpath", timeout=3
                    ) as response:
                        self.assertEqual(response.status, 200)
                        self.assertIn(b"<html", response.read())
                for name in site_files(ROOT):
                    with urlopen(
                        Request(origin + PREFIX + name, method="HEAD"), timeout=3
                    ) as response:
                        self.assertEqual(
                            int(response.headers["Content-Length"]),
                            (ROOT / name).stat().st_size,
                        )
                        self.assertEqual(response.read(), b"")
                for bad in [
                    "/",
                    "/en/",
                    PREFIX + "AGENTS.md",
                    PREFIX + ".git/config",
                    PREFIX + "tests/test_site.py",
                    PREFIX + "assets/editorial-v1/README.md",
                    PREFIX + "assets/",
                    PREFIX + "%2e%2e/README.md",
                ]:
                    with self.assertRaises(HTTPError) as err:
                        urlopen(origin + bad, timeout=3)
                    self.assertEqual(err.exception.code, 404)
            finally:
                server.shutdown()
                thread.join(timeout=3)
