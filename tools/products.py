"""Matches notonthehighstreet products from the Awin product feed to each gift idea.

Writes tools/products.json: {search term: [{"name", "url", "img"}, ...]}. The build shows these as
product photos next to the gift ideas. No prices are kept, so nothing on the site goes out of date.

Run:  NOTHS_FEED_URL=... python3 tools/products.py      (the GitHub Action does this weekly)
      python3 tools/products.py path/to/feed.csv.gz     (for testing with a saved feed)

The feed link comes from Awin: Toolbox, Create-a-Feed, notonthehighstreet, CSV, gzip. It holds the
Awin API key, so it lives in the repository secret NOTHS_FEED_URL and never in the code.
"""
import csv
import gzip
import io
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from anniversaries import YEARS  # noqa: E402
from birthstones import MONTHS  # noqa: E402
from occasions import OCCASIONS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tools", "products.json")
PER_TERM = 3
csv.field_size_limit(10_000_000)


def noths_terms():
    terms = set()
    for *_, gifts in YEARS:
        terms.update(t for _, shop, t in gifts if shop == "noths")
    for *_, gifts in MONTHS:
        terms.update(t for _, shop, t in gifts if shop == "noths")
    for o in OCCASIONS:
        terms.update(t for _, shop, t in o["gifts"] if shop == "noths")
    return sorted(terms)


def words(text):
    """Lower-case words with a simple plural trim, so "earrings" and "earring" match."""
    out = set()
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.add(w)
    return out


def open_feed(src):
    if re.match(r"https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": "papertopearl-feed/1.0"})
        raw = urllib.request.urlopen(req, timeout=600).read()
    else:
        with open(src, "rb") as f:
            raw = f.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return io.StringIO(raw.decode("utf-8", errors="replace"))


def pick(row, *names):
    for n in names:
        v = (row.get(n) or "").strip()
        if v:
            return v
    return ""


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("NOTHS_FEED_URL", "")
    if not src:
        print("NOTHS_FEED_URL is not set: products left as they were")
        return 0
    terms = noths_terms()
    need = {t: words(t) for t in terms}
    found = {t: [] for t in terms}
    seen = {t: set() for t in terms}
    rows = 0
    for row in csv.DictReader(open_feed(src)):
        rows += 1
        name = pick(row, "product_name")
        url = pick(row, "aw_deep_link")
        img = pick(row, "aw_image_url", "large_image", "merchant_image_url")
        if not (name and url.startswith("https://") and img.startswith("https://")):
            continue
        if pick(row, "in_stock", "is_for_sale").lower() in ("0", "no", "false"):
            continue
        have = words(name)
        for t, ws in need.items():
            if len(found[t]) < PER_TERM and ws <= have and name.lower() not in seen[t]:
                found[t].append({"name": name[:120], "url": url, "img": img})
                seen[t].add(name.lower())
    if rows == 0:
        print("Feed was empty: products left as they were")
        return 1
    found = {t: v for t, v in found.items() if v}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(found, f, indent=1, sort_keys=True)
    print(f"read {rows} products, matched {len(found)} of {len(terms)} gift ideas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
