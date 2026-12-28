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
from birth_flowers import MONTHS as FLOWER_MONTHS  # noqa: E402
from occasions import OCCASIONS  # noqa: E402
from year_calendar import GIFTS as CALENDAR_GIFTS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tools", "products.json")
PER_TERM = 3
CANDIDATES = 40  # matches kept per idea before the best three are picked

# Words that put a product in the wrong place unless the gift idea itself uses them:
# other occasions, other people, or things that aren't the gift (cards, wrap, vouchers).
OFF_CONTEXT = {"baby", "babies", "child", "children", "kid", "christening", "pet", "dog", "cat", "loss", "memory",
               "memorial", "remembrance", "sympathy", "teacher", "graduation", "thanksgiving", "halloween", "easter",
               "retirement", "birthday", "christma", "valentine", "card", "wrap", "voucher", "funeral", "18th", "21st",
               "bestie", "dinosaur", "unicorn", "santa", "elf"}
csv.field_size_limit(10_000_000)


def noths_terms():
    """{search term: words its page allows from OFF_CONTEXT}"""
    terms = {}
    for *_, gifts in YEARS:
        for _, shop, t in gifts:
            if shop == "noths":
                terms.setdefault(t, set())
    for *_, gifts in MONTHS + FLOWER_MONTHS:
        for _, shop, t in gifts:
            if shop == "noths":
                terms.setdefault(t, set()).update({"birthday"})
    for _, shop, t in CALENDAR_GIFTS:
        if shop == "noths":
            terms.setdefault(t, set())
    for o in OCCASIONS:
        allow = words(o["name"]) | ({"christma", "santa", "elf"} if o["key"] == "christmas-countdown" else set()) | o.get("allow", set())
        guide = [g for _, _, kinds in o.get("guides", []) for _, ideas in kinds for g in ideas]
        for _, shop, t in o["gifts"] + guide:
            if shop == "noths":
                terms.setdefault(t, set()).update(allow)
    return terms


def score(term, name):
    """Higher is better: the exact phrase beats the words in any order, shorter names beat long ones."""
    n = name.lower()
    return (2 if term in n else 0) + (1 if n.startswith(term.split()[0]) else 0) - len(n) / 1000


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
    blocked = {t: OFF_CONTEXT - need[t] - allow for t, allow in terms.items()}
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
            if len(found[t]) < CANDIDATES and ws <= have and not (have & blocked[t]) and name.lower() not in seen[t]:
                found[t].append({"name": name[:120], "url": url, "img": img})
                seen[t].add(name.lower())
    if rows == 0:
        print("Feed was empty: products left as they were")
        return 1
    found = {t: sorted(v, key=lambda x: -score(t, x["name"]))[:PER_TERM] for t, v in found.items() if v}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(found, f, indent=1, sort_keys=True)
    print(f"read {rows} products, matched {len(found)} of {len(terms)} gift ideas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
