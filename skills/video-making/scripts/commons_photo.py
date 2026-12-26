#!/usr/bin/env python3
"""Find and download freely licensed photos from Wikimedia Commons, with the credit line.

    python commons_photo.py search "<query>" [--n 8]
    python commons_photo.py get "File:Title.jpg" <out_path> [--width 2000]

Only public domain, CC0, CC BY and CC BY-SA files are listed or downloaded.
Adapted from howoneai/xiaolin-explainer-packaging (MIT); see THIRD_PARTY_NOTICES.md.
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
UA = "video-making-skill/1.0"


def fetch(url):
    """Download a URL, waiting and trying again when Commons limits the rate."""
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 3:
                raise
            time.sleep(4 * (attempt + 1))


def query(width, **params):
    params.update(action="query", format="json", formatversion="2", prop="imageinfo",
                  iiprop="url|size|extmetadata", iiurlwidth=str(width))
    # Commons sometimes answers a good request with an error or with nothing, so ask again before believing it.
    for attempt in range(3):
        if attempt:
            time.sleep(2 * attempt)
        reply = json.loads(fetch(f"{API}?{urllib.parse.urlencode(params)}"))
        pages = reply.get("query", {}).get("pages", [])
        if pages and "error" not in reply:
            return pages
    if "error" in reply:
        sys.exit(f"error: Commons answered: {reply['error'].get('info', reply['error'])}")
    return []


def is_public_domain(license_name):
    name = license_name.lower()
    return "public domain" in name or name.startswith(("pd", "cc0"))


def is_free(license_name):
    if is_public_domain(license_name):
        return True
    # Matches "CC BY 4.0" and "CC BY-SA 3.0", but not the NC and ND variants.
    return re.match(r"cc[ -]by([ -]sa)?([ -]\d|$)", license_name.lower()) is not None


def describe(page):
    info = page["imageinfo"][0]
    meta = info.get("extmetadata", {})

    def field(key):
        text = re.sub(r"<[^>]+>", "", str(meta.get(key, {}).get("value", "")))
        return re.sub(r"\s+", " ", html.unescape(text)).strip()

    license_name, author = field("LicenseShortName"), field("Artist") or "Unknown author"
    shown = "public domain" if is_public_domain(license_name) else license_name
    return {"title": page["title"], "author": author, "license": license_name, "license_url": field("LicenseUrl"),
            "credit": f"{author} / {shown} / Wikimedia Commons", "page": info["descriptionurl"],
            "width": info["width"], "height": info["height"], "url": info.get("thumburl") or info["url"]}


def search(text, count):
    pages = query(2000, generator="search", gsrsearch=f"{text} filetype:bitmap", gsrnamespace="6",
                  gsrlimit=str(min(50, count * 4)))
    if not pages:
        sys.exit("no files match; try other words")
    found = [describe(p) for p in sorted(pages, key=lambda p: p["index"]) if p.get("imageinfo")]
    found = [f for f in found if is_free(f["license"])][:count]
    if not found:
        sys.exit(f"none of the {len(pages)} matching files has a free license; try other words")
    for f in found:
        print(f"{f['title']}\n    {f['license']} | {f['width']}x{f['height']} | {f['author'][:70]}\n    {f['page']}")


def get(title, out, width):
    pages = query(width, titles=title if title.startswith("File:") else "File:" + title)
    if not pages or not pages[0].get("imageinfo"):
        sys.exit(f"error: not found: {title}")
    photo = describe(pages[0])
    if not is_free(photo["license"]):
        sys.exit(f"error: license {photo['license']!r} is not free to reuse: {photo['page']}")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(fetch(photo["url"]))
    Path(f"{out}.json").write_text(json.dumps(photo, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"saved {out}\n  credit: {photo['credit']}\n  page: {photo['page']}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--n", type=int, default=8)
    g = sub.add_parser("get")
    g.add_argument("title")
    g.add_argument("out")
    g.add_argument("--width", type=int, default=2000)
    a = ap.parse_args()
    if a.command == "search":
        search(a.query, a.n)
    else:
        get(a.title, a.out, a.width)


if __name__ == "__main__":
    main()
