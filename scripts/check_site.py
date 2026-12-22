"""Offline acceptance for a branch-based project site. No web calls or build toolchain."""

from __future__ import annotations

import argparse
import hashlib
import re
import struct
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import parse_qsl, urlencode, unquote, urljoin, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://victorn198.github.io/victorn198/"
PREFIX = urlsplit(BASE).path
# The first member of each pair is the site's default language.
PAIRS = (("", "en/"), ("recrutador/", "en/recruiter/"))
ROUTES = tuple(route for pair in PAIRS for route in pair)
STYLES = ("styles.css", "visual-refresh.css")
PUBLIC_FIXED = {"og.png", "sitemap.xml", "portfolio.js", *STYLES}
MEDIA_TYPES = {".webp", ".png", ".svg", ".jpg", ".jpeg", ".woff2", ".avif"}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.head, self.all, self.ids, self.active = [], [], set(), False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "head":
            self.active = True
        if self.active:
            self.head.append((tag, attr))
        self.all.append((tag, attr))
        if attr.get("id"):
            self.ids.add(attr["id"])

    def handle_endtag(self, tag):
        if tag == "head":
            self.active = False


def local_url(base, ref, *, sibling_project=False):
    """Resolve exactly as a browser would at the real /victorn198/ mount."""
    url = urlsplit(urljoin(base, ref))
    if url.scheme not in ("http", "https") or url.netloc != urlsplit(BASE).netloc:
        return None
    path = unquote(url.path)
    if not path.startswith(PREFIX):
        # A fully-qualified link may intentionally point to another GitHub Pages project.
        if sibling_project and urlsplit(ref).scheme in ("http", "https"):
            return None
        raise ValueError(f"local URL escapes project mount: {ref}")
    return path.removeprefix(PREFIX), unquote(url.fragment)


def public_asset(name):
    path = PurePosixPath(name)
    return name in PUBLIC_FIXED or (
        path.parts
        and path.parts[0] == "assets"
        and path.suffix.lower() in MEDIA_TYPES
        and not any(p.startswith(".") for p in path.parts)
    )


def version(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def stamp_assets(root):
    """Version only local stylesheet/script URLs. Preserve pages, fragments and foreign resources."""
    for route in ROUTES:
        file = root / route / "index.html"
        old = file.read_text(encoding="utf-8")

        def tag(match):
            fragment = match.group()

            def attribute(attr):
                key, quote, raw = attr.groups()
                url = urlsplit(raw.replace("&amp;", "&"))
                if url.scheme or url.netloc or not url.path:
                    return attr.group()
                resolved = local_url(BASE + route, url.path)
                if resolved is None or resolved[0] not in (*STYLES, "portfolio.js"):
                    return attr.group()
                values = [
                    (k, v)
                    for k, v in parse_qsl(url.query, keep_blank_values=True)
                    if k != "v"
                ]
                values.append(("v", version(root / resolved[0])))
                return (
                    key
                    + "="
                    + quote
                    + urlunsplit(
                        ("", "", url.path, urlencode(values), url.fragment)
                    ).replace("&", "&amp;")
                    + quote
                )

            return re.sub(r"""\b(href|src)=(["'])(.*?)\2""", attribute, fragment)

        new = re.sub(r"<(?:link|script)\b[^>]*>", tag, old, flags=re.I)
        if new != old:
            file.write_text(new, encoding="utf-8")


def dimensions(path):
    with path.open("rb") as stream:
        h = stream.read(32)
    if h[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", h[16:24])
    if h[:4] == b"RIFF" and h[8:12] == b"WEBP":
        if h[12:16] == b"VP8X":
            return 1 + int.from_bytes(h[24:27], "little"), 1 + int.from_bytes(
                h[27:30], "little"
            )
        if h[12:16] == b"VP8 " and h[23:26] == b"\x9d\x01\x2a":
            return int.from_bytes(h[26:28], "little") & 16383, int.from_bytes(
                h[28:30], "little"
            ) & 16383
        if h[12:16] == b"VP8L" and h[20:21] == b"\x2f":
            value = int.from_bytes(h[21:25], "little")
            return 1 + (value & 16383), 1 + ((value >> 14) & 16383)
    raise ValueError(f"invalid image header: {path.name}")


def require(condition, diagnostic):
    if not condition:
        raise ValueError(diagnostic)


def site_files(root, *, check=True):
    """Return the exact public dependency graph, not every file in the checkout."""
    root = Path(root).resolve()
    files = set()
    pages = {}
    links = []

    def add(name):
        p = root / name
        require(
            p.is_file() and p.resolve() == p and p.is_relative_to(root),
            f"missing or unsafe local file: {name}",
        )
        files.add(name)
        return p

    for route in ROUTES:
        pages[route] = Page(add(route + "index.html").read_text(encoding="utf-8"))
    for pair in PAIRS:
        for route, lang in zip(pair, ("pt-BR", "en"), strict=True):
            page = pages[route]
            uri = BASE + route
            if check:
                require(
                    [d.get("lang") for t, d in page.all if t == "html"] == [lang],
                    f"{uri}: incorrect page language",
                )
                canonical = [
                    d.get("href")
                    for t, d in page.head
                    if t == "link" and d.get("rel") == "canonical"
                ]
                require(canonical == [uri], f"{uri}: missing/incorrect canonical")
                localized = {
                    k: BASE + x for k, x in zip(("pt-BR", "en"), pair, strict=True)
                }
                localized["x-default"] = BASE + pair[0]
                alternate = [
                    (d.get("hreflang"), d.get("href"))
                    for t, d in page.head
                    if t == "link" and d.get("rel") == "alternate"
                ]
                require(
                    len(alternate) == len(localized) and dict(alternate) == localized,
                    f"{uri}: incomplete reciprocal language alternates",
                )

                def meta(key, by):
                    values = [
                        d.get("content")
                        for t, d in page.head
                        if t == "meta" and d.get(by) == key
                    ]
                    require(
                        len(values) == 1 and values[0],
                        f"{uri}: missing/duplicate {key}",
                    )
                    return values[0]

                require(meta("og:url", "property") == uri, f"{uri}: wrong social URL")
                require(
                    meta("og:image", "property")
                    == meta("twitter:image", "name")
                    == BASE + "og.png",
                    f"{uri}: wrong share image",
                )
                width, height = dimensions(add("og.png"))
                require(
                    (
                        meta("og:image:width", "property"),
                        meta("og:image:height", "property"),
                    )
                    == (str(width), str(height)),
                    f"{uri}: declared share image dimensions do not match bytes",
                )
                for key in ("og:title", "og:description", "og:image:alt"):
                    meta(key, "property")
                require(
                    meta("referrer", "name") == "no-referrer",
                    f"{uri}: missing referrer policy",
                )
            for tag, d in page.all:
                refs = []
                if tag in ("a", "link") and d.get("href"):
                    refs.append((d["href"], None))
                if tag in ("script", "img", "source", "video") and d.get("src"):
                    refs.append((d["src"], None))
                if tag in ("img", "source") and d.get("srcset"):
                    for item in d["srcset"].split(","):
                        parts = item.strip().split()
                        require(
                            len(parts) == 2 and re.fullmatch(r"[1-9][0-9]*w", parts[1]),
                            f"{uri}: malformed image candidate",
                        )
                        refs.append((parts[0], int(parts[1][:-1])))
                for ref, w in refs:
                    here = local_url(uri, ref, sibling_project=tag == "a")
                    if here is None:
                        continue
                    name, fragment = here
                    if name in pages:
                        if check and fragment:
                            links.append((name, fragment))
                    else:
                        require(
                            public_asset(name),
                            f"{uri}: unexpected local publication path: {name}",
                        )
                        p = add(name)
                        if (
                            check
                            and tag in ("script", "link")
                            and name in (*STYLES, "portfolio.js")
                        ):
                            values = [
                                v for k, v in parse_qsl(urlsplit(ref).query) if k == "v"
                            ]
                            require(
                                values == [version(p)],
                                f"{uri}: outdated {name} version; run --stamp-assets",
                            )
                        if check and w:
                            require(
                                dimensions(p)[0] == w,
                                f"{uri}: declared srcset width disagrees with {name}",
                            )
    for name, fragment in links:
        require(
            fragment in pages[name].ids, f"{name or '/'}: missing fragment #{fragment}"
        )
    # Styles can load fonts independently of HTML. Never package private source files.
    for css in list(files):
        if not css.endswith(".css"):
            continue
        for ref in re.findall(
            r'url\(\s*[\'"]?([^()\'"]+)[\'"]?\s*\)',
            (root / css).read_text(encoding="utf-8"),
        ):
            if ref.startswith(("#", "data:")):
                continue
            here = local_url(BASE + css, ref)
            if here:
                name = here[0]
                require(public_asset(name), f"unexpected CSS asset: {name}")
                add(name)
                if name.endswith(".woff2"):
                    add(str(PurePosixPath(name).parent / "OFL.txt"))
    if check or (root / "sitemap.xml").exists():
        p = add("sitemap.xml")
        if check:
            urls = [e.text for e in ET.parse(p).findall("{*}url/{*}loc")]
            require(
                len(urls) == len(ROUTES) and set(urls) == {BASE + x for x in ROUTES},
                "sitemap does not contain exactly the four canonical routes",
            )
    add("og.png")
    return sorted(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--stamp-assets",
        action="store_true",
        help="refresh content-derived local CSS/JS query versions",
    )
    args = parser.parse_args()
    try:
        if args.stamp_assets:
            stamp_assets(args.root)
        result = site_files(args.root)
    except (ValueError, OSError, ET.ParseError) as exc:
        sys.exit(str(exc))
    print(
        f"Verified {len(ROUTES)} routes under {PREFIX}, {len(result)} public files. No deploy."
    )
