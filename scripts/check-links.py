#!/usr/bin/env python3
"""Fail on broken local links, missing images and dead anchors in docs/.

Checks href/src references: relative paths, root-relative paths, and absolute
URLs on https://noelbennettz.github.io (canonical, hreflang and in-site links).
A link to a directory resolves to its index.html; a fragment must name an id
on the target page. Other external URLs are out of scope.
"""
import html
import os
import re
import sys
import urllib.parse

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
ROOT = os.path.normpath(ROOT)
SITE_HOST = "noelbennettz.github.io"
REF = re.compile(r'(?:href|src)="([^"]+)"', re.IGNORECASE)
ID = re.compile(r'\bid="([^"]+)"')


def resolve(page, ref):
    """Return (target_path, fragment) or None for an out-of-scope reference."""
    ref = html.unescape(ref).strip()
    if not ref or ref.startswith("//"):
        return None
    parsed = urllib.parse.urlsplit(ref)
    if parsed.scheme:
        if parsed.scheme not in ("http", "https") or parsed.netloc != SITE_HOST:
            return None
    path = urllib.parse.unquote(parsed.path)
    fragment = parsed.fragment
    if not path:
        if not fragment:
            return None
        return page, fragment
    if parsed.scheme:
        target = os.path.normpath(os.path.join(ROOT, path.lstrip("/")))
    elif path.startswith("/"):
        target = os.path.normpath(os.path.join(ROOT, path.lstrip("/")))
    else:
        target = os.path.normpath(os.path.join(os.path.dirname(page), path))
    if os.path.isdir(target):
        target = os.path.join(target, "index.html")
    return target, fragment


def main():
    problems = []
    pages = 0
    ids_cache = {}

    def ids_of(path):
        if path not in ids_cache:
            try:
                ids_cache[path] = set(ID.findall(open(path, encoding="utf-8").read()))
            except OSError:
                ids_cache[path] = set()
        return ids_cache[path]

    for base, _, files in os.walk(ROOT):
        for name in files:
            if not name.endswith(".html"):
                continue
            page = os.path.join(base, name)
            pages += 1
            rel = os.path.relpath(page, ROOT)
            try:
                text = open(page, encoding="utf-8").read()
            except OSError as exc:
                problems.append(f"{rel}: {exc}")
                continue
            for match in REF.finditer(text):
                resolved = resolve(page, match.group(1))
                if not resolved:
                    continue
                target, fragment = resolved
                if not os.path.exists(target):
                    problems.append(f"{rel}: missing {match.group(1)!r}")
                    continue
                if fragment and target.endswith(".html"):
                    if fragment not in ids_of(target):
                        problems.append(f"{rel}: missing anchor {match.group(1)!r}")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(
            f"{len(problems)} broken local reference(s) in {pages} page(s)",
            file=sys.stderr,
        )
        return 1
    print(f"links ok ({pages} pages)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
