#!/usr/bin/env python3
"""Validate the search metadata of every public page and the sitemap.

Checks required head tags, unique titles/descriptions per language, canonical
and hreflang alternates, Open Graph and Twitter fields, JSON-LD shape, the
language menu, og:image files (PNG 1200x630) and docs/sitemap.xml.
"""
import html
import json
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "docs"))
BASE = "https://noelbennettz.github.io"
SITE_NAME = "noelbennettz"
LANGUAGES = ["en", "ru", "zh-Hant"]
PREFIX = {"en": "", "ru": "/ru", "zh-Hant": "/zh-hant"}
PROJECT_BASES = {
    "/Hy2droid/",
    "/hy2desk/",
    "/amneziawg-ui/",
    "/imail/",
    "/flownotes/",
}
REQUIRED_APP_FIELDS = {
    "name",
    "description",
    "applicationCategory",
    "operatingSystem",
    "url",
    "license",
    "codeRepository",
}
DISALLOWED_APP_FIELDS = {"offers", "aggregateRating", "review", "downloadUrl"}
OG_REQUIRED = [
    "og:type",
    "og:site_name",
    "og:title",
    "og:description",
    "og:url",
    "og:image",
]
TW_REQUIRED = ["twitter:card", "twitter:title", "twitter:description", "twitter:image"]
ATTR = re.compile(r'([\w:-]+)="([^"]*)"')


def attrs(tag):
    return {k: html.unescape(v) for k, v in ATTR.findall(tag)}


def clean(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def page_info(rel):
    lang = "en"
    inner = rel
    for code in LANGUAGES[1:]:
        prefix = PREFIX[code].lstrip("/") + "/"
        if rel.startswith(prefix):
            lang = code
            inner = rel[len(prefix) :]
            break
    if inner == "index.html":
        base_path = "/"
    elif inner.endswith("/index.html"):
        base_path = "/" + inner[: -len("index.html")]
    else:
        base_path = "/" + inner
    if base_path == "/":
        url_path = PREFIX[lang] + "/" if lang != "en" else "/"
    else:
        url_path = PREFIX[lang] + base_path
    return lang, base_path, BASE + url_path


def png_size(path):
    try:
        with open(path, "rb") as handle:
            head = handle.read(24)
    except OSError:
        return None
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def local_path_for_url(url):
    if not url.startswith(BASE + "/") and url != BASE:
        return None
    path = url[len(BASE) :] or "/"
    target = os.path.normpath(os.path.join(ROOT, path.lstrip("/")))
    if os.path.isdir(target):
        target = os.path.join(target, "index.html")
    return target


def collect_pages():
    pages = {}
    for base, _, files in os.walk(ROOT):
        for name in files:
            if not name.endswith(".html"):
                continue
            full = os.path.join(base, name)
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            pages[rel] = open(full, encoding="utf-8").read()
    return pages


def check_page(rel, text, all_urls, problems, titles, descriptions, canonicals):
    if rel == "404.html":
        metas = {
            m.get("name"): m.get("content")
            for m in (attrs(t) for t in re.findall(r"<meta\b[^>]*>", text))
        }
        if metas.get("robots") != "noindex":
            problems.append(f"{rel}: missing robots noindex")
        return
    lang, base_path, canonical = page_info(rel)
    canonicals.add(canonical)

    if not re.search(r'<html\b[^>]*\blang="' + re.escape(lang) + r'"', text):
        problems.append(f"{rel}: html lang is not {lang}")
    if not re.search(r'<meta\s+charset="utf-8"', text, re.I):
        problems.append(f"{rel}: missing charset")
    viewport = re.search(r'<meta\s+name="viewport"\s+content="([^"]+)"', text)
    if not viewport or "width=device-width" not in viewport.group(1):
        problems.append(f"{rel}: missing viewport")

    title_match = re.search(r"<title>(.*?)</title>", text, re.S)
    title = clean(title_match.group(1)) if title_match else ""
    if not title:
        problems.append(f"{rel}: missing title")
    titles.setdefault(lang, {}).setdefault(title, []).append(rel)

    metas = [attrs(t) for t in re.findall(r"<meta\b[^>]*>", text, re.I)]
    names = {m.get("name"): m.get("content", "") for m in metas if "name" in m}
    props = {m.get("property"): m.get("content", "") for m in metas if "property" in m}
    description = names.get("description", "")
    if not description:
        problems.append(f"{rel}: missing meta description")
    descriptions.setdefault(lang, {}).setdefault(description, []).append(rel)
    if names.get("robots") == "noindex":
        problems.append(f"{rel}: public page is noindex")

    links = [attrs(t) for t in re.findall(r"<link\b[^>]*>", text, re.I)]
    canonical_links = [l.get("href") for l in links if l.get("rel") == "canonical"]
    if canonical_links != [canonical]:
        problems.append(f"{rel}: canonical {canonical_links} != {canonical!r}")

    expected_paths = {
        "en": base_path,
        "ru": "/ru" + base_path,
        "zh-Hant": "/zh-hant" + base_path,
    }
    expected_alt = {code: BASE + path for code, path in expected_paths.items()}
    expected_alt["x-default"] = expected_alt["en"]
    actual_alt = {}
    for l in links:
        if l.get("rel") == "alternate" and l.get("hreflang"):
            if l["hreflang"] in actual_alt:
                problems.append(f"{rel}: duplicate hreflang {l['hreflang']}")
            actual_alt[l["hreflang"]] = l.get("href")
    if actual_alt != expected_alt:
        problems.append(f"{rel}: hreflang {actual_alt} != {expected_alt}")

    if len(re.findall(r"<h1\b", text)) != 1:
        problems.append(f"{rel}: expected exactly one h1")

    for key in OG_REQUIRED:
        if not props.get(key):
            problems.append(f"{rel}: missing {key}")
    if props.get("og:type") != "website":
        problems.append(f"{rel}: og:type is not website")
    if props.get("og:site_name") != SITE_NAME:
        problems.append(f"{rel}: og:site_name is not {SITE_NAME}")
    if props.get("og:url") != canonical:
        problems.append(f"{rel}: og:url does not match canonical")
    og_image = props.get("og:image", "")
    image_path = local_path_for_url(og_image) if og_image else None
    if not image_path or not os.path.exists(image_path):
        problems.append(f"{rel}: og:image missing file {og_image!r}")
    elif png_size(image_path) != (1200, 630):
        problems.append(f"{rel}: og:image is not 1200x630 PNG: {og_image}")

    for key in TW_REQUIRED:
        if not names.get(key):
            problems.append(f"{rel}: missing {key}")
    if names.get("twitter:card") != "summary_large_image":
        problems.append(f"{rel}: twitter:card is not summary_large_image")
    if names.get("twitter:image") != og_image:
        problems.append(f"{rel}: twitter:image does not match og:image")

    # JSON-LD
    blocks = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', text, re.S
    )
    for block in blocks:
        try:
            json.loads(block)
        except json.JSONDecodeError as exc:
            problems.append(f"{rel}: invalid JSON-LD: {exc}")
            continue
    if base_path == "/":
        if len(blocks) != 1:
            problems.append(f"{rel}: expected one JSON-LD block")
        else:
            data = json.loads(blocks[0])
            graph = data.get("@graph", [])
            types = {item.get("@type"): item for item in graph}
            site = types.get("WebSite")
            if (
                not site
                or site.get("url") != canonical
                or site.get("inLanguage") != lang
            ):
                problems.append(f"{rel}: WebSite JSON-LD invalid")
            item_list = types.get("ItemList")
            items = (item_list or {}).get("itemListElement", [])
            if len(items) != 5:
                problems.append(f"{rel}: ItemList does not list five projects")
            for item in items:
                if item.get("url") not in all_urls:
                    problems.append(
                        f"{rel}: ItemList URL missing page {item.get('url')!r}"
                    )
    elif base_path in PROJECT_BASES:
        if len(blocks) != 1:
            problems.append(f"{rel}: expected one JSON-LD block")
        else:
            data = json.loads(blocks[0])
            if data.get("@type") != "SoftwareApplication":
                problems.append(f"{rel}: JSON-LD is not SoftwareApplication")
            keys = set(data) - {"@context", "@type"}
            missing = REQUIRED_APP_FIELDS - keys
            extra = keys - REQUIRED_APP_FIELDS
            if missing:
                problems.append(f"{rel}: JSON-LD missing fields {sorted(missing)}")
            if extra & DISALLOWED_APP_FIELDS:
                problems.append(
                    f"{rel}: JSON-LD has disallowed fields "
                    f"{sorted(extra & DISALLOWED_APP_FIELDS)}"
                )
            if data.get("url") != canonical:
                problems.append(f"{rel}: JSON-LD url does not match canonical")
            if not data.get("description"):
                problems.append(f"{rel}: JSON-LD description empty")

    # Language menu: one header copy linking to the three counterparts.
    menus = re.findall(r'<details class="lang-menu[^"]*">(.*?)</details>', text, re.S)
    if len(menus) != 1:
        problems.append(f"{rel}: expected one language menu")
    menu_alt = expected_paths
    for menu in menus:
        anchors = []
        for tag, body in re.findall(r"<a\b([^>]*)>(.*?)</a>", menu, re.S):
            a = attrs(tag)
            if "hreflang" in a:
                anchors.append(a)
        found = {a["hreflang"]: a.get("href") for a in anchors}
        if found != menu_alt:
            problems.append(f"{rel}: language menu links mismatch: {found}")
        current = [a for a in anchors if a.get("aria-current") == "page"]
        if len(current) != 1 or current[0].get("hreflang") != lang:
            problems.append(f"{rel}: language menu current marker wrong")


def check_sitemap(expected_urls, problems):
    path = os.path.join(ROOT, "sitemap.xml")
    try:
        tree = ET.parse(path)
    except (OSError, ET.ParseError) as exc:
        problems.append(f"sitemap.xml: {exc}")
        return
    ns = {
        "s": "http://www.sitemaps.org/schemas/sitemap/0.9",
        "x": "http://www.w3.org/1999/xhtml",
    }
    seen = set()
    for url in tree.getroot().findall("s:url", ns):
        loc = url.findtext("s:loc", namespaces=ns)
        seen.add(loc)
        lastmod = url.findtext("s:lastmod", namespaces=ns)
        if lastmod is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", lastmod):
            problems.append(f"sitemap.xml: bad lastmod {lastmod!r} for {loc}")
        alts = {
            link.get("hreflang"): link.get("href")
            for link in url.findall("x:link", ns)
            if link.get("rel") == "alternate"
        }
        if "x-default" not in alts:
            problems.append(f"sitemap.xml: missing x-default alternate for {loc}")
        for code in LANGUAGES:
            if code not in alts:
                problems.append(f"sitemap.xml: missing {code} alternate for {loc}")
    if seen != expected_urls:
        problems.append(
            f"sitemap.xml: URL set differs; missing {sorted(expected_urls - seen)}, "
            f"extra {sorted(seen - expected_urls)}"
        )


def main():
    problems = []
    pages = collect_pages()
    titles = {}
    descriptions = {}
    canonicals = set()
    all_canonicals = {page_info(rel)[2] for rel in pages if rel != "404.html"}
    for rel in sorted(pages):
        check_page(
            rel,
            pages[rel],
            all_canonicals,
            problems,
            titles,
            descriptions,
            canonicals,
        )
    for lang, by_title in titles.items():
        for title, rels in by_title.items():
            if len(rels) > 1:
                problems.append(f"duplicate title [{lang}]: {rels}")
    for lang, by_desc in descriptions.items():
        for desc, rels in by_desc.items():
            if len(rels) > 1:
                problems.append(f"duplicate description [{lang}]: {rels}")
    check_sitemap(canonicals, problems)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"{len(problems)} SEO problem(s)", file=sys.stderr)
        return 1
    print(f"seo ok ({len(canonicals)} public pages)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
