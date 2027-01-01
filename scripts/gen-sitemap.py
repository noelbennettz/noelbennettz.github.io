#!/usr/bin/env python3
"""Generate docs/sitemap.xml from the HTML files under docs/.

Every public HTML page is listed in each language it exists in, with its
hreflang alternates and the date of its last git commit as <lastmod>. The
result is deterministic, so CI can regenerate it and fail on a diff; --check
ignores <lastmod> because a commit changes a page's date after the sitemap in
that same commit was written.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.join(REPO, "docs")
BASE = "https://noelbennettz.github.io"
LANGUAGES = [("en", ""), ("ru", "/ru"), ("zh-Hant", "/zh-hant")]
LASTMOD = re.compile(r"^  <lastmod>[0-9]{4}-[0-9]{2}-[0-9]{2}</lastmod>\n$", re.M)


def pages():
    """Return {base_path: {lang: (url_path, file_rel_to_repo)}} for every page."""
    groups = {}
    for base, _, files in os.walk(ROOT):
        for name in files:
            if not name.endswith(".html") or name == "404.html":
                continue
            full = os.path.join(base, name)
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            lang = "en"
            inner = rel
            for code, prefix in LANGUAGES[1:]:
                if rel.startswith(prefix.lstrip("/") + "/"):
                    lang = code
                    inner = rel[len(prefix) :].lstrip("/")
                    break
            if inner == "index.html":
                base_path = "/"
            elif inner.endswith("/index.html"):
                base_path = "/" + inner[: -len("index.html")]
            else:
                base_path = "/" + inner
            lang_prefix = dict(LANGUAGES)[lang]
            if base_path == "/":
                url_path = lang_prefix + "/" if lang_prefix else "/"
            else:
                url_path = lang_prefix + base_path
            groups.setdefault(base_path, {})[lang] = (
                url_path,
                os.path.relpath(full, REPO).replace(os.sep, "/"),
            )
    return groups


def last_commit_date(rel_path):
    """The last git commit date (YYYY-MM-DD) for a file, or None if untracked."""
    try:
        result = subprocess.run(
            ["git", "-C", REPO, "log", "-1", "--format=%cs", "--", rel_path],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    value = result.stdout.strip()
    return value or None


def base_sort_key(path):
    if path == "/":
        return (0, "")
    if path == "/about.html":
        return (1, "")
    return (2, path)


def entries():
    groups = pages()
    for base_path in sorted(groups, key=base_sort_key):
        for code, _ in LANGUAGES:
            if code in groups[base_path]:
                url_path, rel_path = groups[base_path][code]
                yield base_path, code, url_path, rel_path


def render():
    alternates_by_base = {}
    for base_path, group in pages().items():
        alternates_by_base[base_path] = [
            (code, BASE + group[code][0]) for code, _ in LANGUAGES if code in group
        ]

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>\n',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n',
    ]
    for base_path, code, url_path, rel_path in entries():
        lines.append("  <url>\n")
        lines.append(f"    <loc>{BASE}{url_path}</loc>\n")
        when = last_commit_date(rel_path)
        if when:
            lines.append(f"    <lastmod>{when}</lastmod>\n")
        for alt_code, alt_url in alternates_by_base[base_path]:
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="{alt_code}"'
                f' href="{alt_url}"/>\n'
            )
        # x-default points at the English page, the existing URL.
        default = dict(alternates_by_base[base_path]).get("en")
        if default:
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="x-default"'
                f' href="{default}"/>\n'
            )
        lines.append("  </url>\n")
    lines.append("</urlset>\n")
    return "".join(lines)


def main():
    check = "--check" in sys.argv
    path = os.path.join(ROOT, "sitemap.xml")
    text = render()

    if check:
        try:
            current = open(path, encoding="utf-8").read()
        except OSError:
            current = ""
        # A commit moves lastmod forward, so compare everything except dates.
        if LASTMOD.sub("", current) != LASTMOD.sub("", text):
            print(
                "docs/sitemap.xml is stale; run scripts/gen-sitemap.py",
                file=sys.stderr,
            )
            return 1
        print("sitemap ok", file=sys.stderr)
        return 0

    open(path, "w", encoding="utf-8").write(text)
    count = sum(1 for _ in entries())
    print(f"wrote {path} ({count} URLs)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
