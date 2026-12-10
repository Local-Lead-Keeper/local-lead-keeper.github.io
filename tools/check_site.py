"""Checks every internal link, script, stylesheet, image and #anchor on the built site.

Run: python tools/check_site.py   -> prints "OK: ..." or one line per broken link (max 20). Standard library only.
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if a.get(key) and not (tag == "link" and a.get("rel") == "canonical"):
                self.links.append(a[key])


def pages():
    return [p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "tools" not in p.parts]


def parse(path: Path) -> Page:
    pg = Page()
    pg.feed(path.read_text(encoding="utf-8"))
    return pg


def target(page: Path, link: str) -> tuple[Path | None, str]:
    parts = urlsplit(link)
    if parts.scheme or link.startswith("//"):
        return None, ""
    if not parts.path:
        return page, parts.fragment
    base = ROOT if parts.path.startswith("/") else page.parent
    p = (base / unquote(parts.path.lstrip("/"))).resolve()
    if parts.path.endswith("/") or p.is_dir():
        p = p / "index.html"
    return p, parts.fragment


def main():
    parsed = {p.resolve(): parse(p) for p in pages()}
    bad = []
    count = 0
    for page, pg in parsed.items():
        for link in pg.links:
            if re.match(r"^(mailto|tel):", link):
                continue
            t, frag = target(page, link)
            if t is None:
                continue
            count += 1
            if not t.exists():
                bad.append(f"{page.relative_to(ROOT)}: {link} (missing file)")
                continue
            if frag and t.suffix == ".html":
                ids = parsed[t].ids if t in parsed else parse(t).ids
                if frag not in ids:
                    bad.append(f"{page.relative_to(ROOT)}: {link} (no #{frag})")
    for line in bad[:20]:
        print(line)
    if bad:
        print(f"FAILED: {len(bad)} broken of {count} internal links on {len(parsed)} pages")
        sys.exit(1)
    print(f"OK: {count} internal links on {len(parsed)} pages all work")


if __name__ == "__main__":
    main()
