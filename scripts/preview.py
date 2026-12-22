"""Serve only the portfolio's public dependency graph, on the actual GitHub Pages project prefix."""

from __future__ import annotations

import argparse
import mimetypes
import shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

if __package__:
    from .check_site import PREFIX, ROOT, ROUTES, site_files
else:
    from check_site import PREFIX, ROOT, ROUTES, site_files


def create_server(root, port=4173):
    root = Path(root).resolve()
    public = frozenset(site_files(root, check=False))

    class PublicFiles(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_file(True)

        def do_HEAD(self):
            self.send_file(False)

        def send_file(self, body):
            parsed = urlsplit(self.path)
            path = unquote(parsed.path)
            folder = path.removeprefix(PREFIX)
            if (
                path == PREFIX[:-1]
                or path.startswith(PREFIX)
                and folder
                and folder + "/" in ROUTES
            ):
                self.send_response(301)
                self.send_header(
                    "Location",
                    parsed.path + "/" + ("?" + parsed.query if parsed.query else ""),
                )
                self.end_headers()
                return
            if (
                not path.startswith(PREFIX)
                or "\\" in path
                or any(p in (".", "..") for p in path.split("/"))
            ):
                self.send_error(404)
                return
            name = folder + "index.html" if folder in ROUTES else folder
            target = root / name
            if name not in public or not target.is_file() or target.resolve() != target:
                self.send_error(404)
                return
            self.send_response(200)
            mime = mimetypes.guess_type(name)[0] or "application/octet-stream"
            self.send_header(
                "Content-Type",
                mime
                + (
                    "; charset=utf-8"
                    if mime
                    in ("text/html", "text/css", "text/javascript", "application/xml")
                    else ""
                ),
            )
            self.send_header("Content-Length", str(target.stat().st_size))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            if body:
                with target.open("rb") as f:
                    shutil.copyfileobj(f, self.wfile)

    return ThreadingHTTPServer(("127.0.0.1", port), PublicFiles)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--port", type=int, default=4173)
    opts = parser.parse_args()
    with create_server(opts.root, opts.port) as server:
        print(
            f"Local preview: http://127.0.0.1:{server.server_port}{PREFIX}", flush=True
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
