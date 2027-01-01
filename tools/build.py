"""Builds the Paper to Pearl static site into the repository root.

Run from the repository root:  python3 tools/build.py
"""
import calendar
import collections
import datetime
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
from urllib.parse import quote, quote_plus

sys.path.insert(0, os.path.dirname(__file__))
from anniversaries import YEARS, MODERN, BETWEEN, COLOURS, SOURCES as ANN_SOURCES  # noqa: E402
from birthstones import MONTHS, WEAR, SOURCES as BS_SOURCES  # noqa: E402
import birth_flowers as bf  # noqa: E402
from occasions import OCCASIONS  # noqa: E402
import holidays  # noqa: E402
import party_games as pgm  # noqa: E402
import year_calendar as yc  # noqa: E402
import mothers_day_searches as mds  # noqa: E402
import birthday as bd  # noqa: E402
import art  # noqa: E402


def slug(name):
    return name.lower().replace(" ", "-")


def mat_img(mat):
    return f"/img/materials/{slug(mat)}.svg"


def gem_img(stone):
    return f"/img/gems/{slug(stone)}.svg"


def flower_img(flower):
    return f"/img/flowers/{slug(flower)}.svg"

SITE = "https://papertopearl.co.uk"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date.today()  # occasion pages pick the next date from the build day

# Every public page: clean path, file it is written to, share image key, date added.
# Tool pages also carry a name and blurb for the "More free gift tools" blocks and the footer.
TOOLS = [
    {"path": "/", "file": "index.html", "img": "home", "added": "2026-12-10",
     "name": "Anniversary gift finder", "blurb": "The traditional UK gift for every wedding anniversary, 1st to 70th, with gift ideas."},
    {"path": "/birthstones", "file": "birthstones.html", "img": "birthstones", "added": "2026-12-10",
     "name": "Birthstone finder", "blurb": "Every month's stone, its colour and its alternatives, with gift ideas."},
    {"path": "/birth-flowers", "file": "birth-flowers.html", "img": "birth-flowers", "added": "2026-12-22",
     "name": "Birth flower finder", "blurb": "Every month's birth flower, its second flower and what each one means, with gift ideas."},
] + [
    {"path": "/" + o["key"], "file": o["key"] + ".html", "img": o["key"], "added": o.get("added", "2026-12-10"),
     "name": (o["name"] + " countdown") if o["key"] == "christmas-countdown" else ("When is " + o["name"] + "?"),
     "blurb": {"christmas-countdown": "Days until Christmas, and which days Christmas Eve, Christmas Day and Boxing Day fall on.",
               "valentines-day": "Which day of the week 14 February falls on, a live countdown and gift ideas for him and for her."}.get(
                   o["key"], o.get("blurb") or "The UK date for the next five years, a live countdown and gift ideas.")}
    for o in OCCASIONS
] + [
    {"path": "/bank-holidays", "file": "bank-holidays.html", "img": "bank-holidays", "added": "2026-12-15",
     "name": "UK bank holidays", "blurb": "Every bank holiday this year and next for England and Wales, Scotland and Northern Ireland, with a countdown."},
    {"path": "/calendar", "file": "calendar.html", "img": "calendar", "added": "2026-12-28",
     "name": "UK calendar", "blurb": "This year and next with UK bank holidays, free PDFs to print, and room for your own birthdays and anniversaries."},
    {"path": "/mothers-day-searches", "file": "mothers-day-searches.html", "img": "mothers-day-searches", "added": "2026-12-28",
     "name": "Mother's Day search data", "blurb": "What people in the UK search for before Mother's Day, and when they start, with charts and a CSV."},
    {"path": "/widget", "file": "widget.html", "img": "widget", "added": "2026-12-28",
     "name": "Countdown widget", "blurb": "A free days until box for your own website, for Christmas, Mother's Day, Easter and more."},
    {"path": "/birthday", "file": "birthday.html", "img": "birthday", "added": "2026-12-29",
     "name": "What day was I born?", "blurb": "Enter a date of birth to see the day of the week, birthstone, birth flower and star sign, with gift ideas."},
    {"path": "/mr-and-mrs-questions", "file": "mr-and-mrs-questions.html", "img": "mr-and-mrs-questions", "added": "2026-12-27",
     "name": "Mr and Mrs questions", "blurb": "72 questions to pick from, with a list you can build and print for the party."},
    {"path": "/hen-party-games", "file": "hen-party-games.html", "img": "hen-party-games", "added": "2026-12-27",
     "name": "Hen party games", "blurb": "15 games with rules, filtered by group size, time and where you are."},
    {"path": "/hen-party-bingo", "file": "hen-party-bingo.html", "img": "hen-party-bingo", "added": "2026-12-27",
     "name": "Hen party bingo card maker", "blurb": "Free shuffled bingo cards to print, with your own ideas in the squares."},
]
OTHER_PAGES = [
    {"path": "/about", "file": "about.html", "img": "home", "added": "2026-12-10"},
    {"path": "/privacy", "file": "privacy.html", "img": "home", "added": "2026-12-10"},
]
CARDS = []  # share and pin image jobs, filled while pages build, drawn by tools/cards.mjs

# Affiliate settings. Leave empty until the IDs are confirmed.
AMAZON_TAG = "lordlibidan-21"
NOTHS_PARAMS = "awinmid=18484&awinaffid=538429"  # appended to notonthehighstreet URLs
RAKUTEN_ID, ETSY_MID = "mt7iQ2z6fN4", "54054"  # Etsy UK through Rakuten deep links (approved by Ace 11 Dec 2026)


def esc(s):
    return html.escape(s, quote=True)


def data_date(*files):
    """The last date any of these data files changed in git, so "Updated" only moves when the content does."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", *files], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout.strip()
        return datetime.date.fromisoformat(out) if out else TODAY
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return TODAY


LASTMOD_FILE = os.path.join(ROOT, "tools", "lastmod.json")


def page_lastmods(pages):
    """Sitemap dates that move only when a page's own content changes.

    Hashes the page's <main> without the shared "More free gift tools" block, so adding a new tool
    elsewhere does not bump every page. A changed hash records today's date in tools/lastmod.json.
    Pages missing from the file start from the last git commit of their HTML file."""
    try:
        with open(LASTMOD_FILE) as f:
            known = json.load(f)
    except (FileNotFoundError, ValueError):
        known = {}
    out = {}
    for p in pages:
        with open(os.path.join(ROOT, p["file"])) as f:
            text = f.read()
        main_html = text.split('<main id="main">', 1)[-1].split("</main>", 1)[0]
        main_html = re.sub(r'<section id="tools" class="wrap">.*?</section>', "", main_html, flags=re.S)
        digest = hashlib.sha256(main_html.encode()).hexdigest()
        entry = known.get(p["path"])
        if entry is None:
            entry = {"hash": digest, "date": data_date(p["file"]).isoformat()}
        elif entry["hash"] != digest:
            entry = {"hash": digest, "date": TODAY.isoformat()}
        out[p["path"]] = entry
    with open(LASTMOD_FILE, "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")
    return {k: v["date"] for k, v in out.items()}


ANSWER_YEARS = (1, 2, 3, 5, 10, 25, 30, 40, 50, 60)


def join_and(items):
    return ", ".join(items[:-1]) + " and " + items[-1]


def anniversary_answer():
    """First sentence of the home page: the answer to "anniversary gifts by year", built from the data."""
    names = {y[0]: y[1] for y in YEARS}
    return "The traditional UK anniversary gifts are " + join_and(
        [f"{names[n].lower()} for the {ordinal(n)}" for n in ANSWER_YEARS]) + "."


def birthstone_answer():
    """First sentence of the birthstones page, built from the data."""
    return "Each month has a main birthstone: " + join_and([f"{m[0]} {m[1].lower()}" for m in MONTHS]) + "."


def birth_flower_answer():
    """First sentence of the birth flowers page, built from the data."""
    return "Each month has a birth flower: " + join_and([f"{m[0]} {m[1].lower()}" for m in bf.MONTHS]) + "."


def birth_flower_example():
    """One worked example in a sentence, from the data."""
    m = next(x for x in bf.MONTHS if x[0] == "July")
    stone = next(x[1] for x in MONTHS if x[0] == m[0])
    return (f"For example, someone born in {m[0]} has {m[1].lower()} as their birth flower, which stands for {m[5]}, "
            f"and {m[2].lower()} as their second flower, which stands for {m[6]}. Their birthstone is {stone.lower()}.")


def fmt_day(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def byline(updated, sources):
    """Updated date, an honest note on how the page is made, and the sources used."""
    links = "; ".join(f'<a href="{esc(u)}" rel="noopener">{esc(n)}</a>' for n, u in sources)
    return (f'<p class="byline small muted">Updated <time datetime="{updated.isoformat()}">{fmt_day(updated)}</time>. '
            f'Researched and written with AI, checked against the published lists below. '
            f'<a href="/about">How we make this site</a>.</p>'
            f'<p class="sources small muted">Sources: {links}.</p>')


def webpage_ld(name, path, updated):
    return {"@type": "WebPage", "name": name, "url": SITE + path, "dateModified": updated.isoformat(),
            "inLanguage": "en-GB", "isPartOf": {"@type": "WebSite", "name": "Paper to Pearl", "url": SITE + "/"}}


def ordinal(n):
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


# Product photos matched from the notonthehighstreet Awin feed by tools/products.py (weekly GitHub Action).
_PRODUCTS_FILE = os.path.join(ROOT, "tools", "products.json")
PRODUCTS = json.load(open(_PRODUCTS_FILE, encoding="utf-8")) if os.path.exists(_PRODUCTS_FILE) else {}
# Shop product names can contain en or em dashes, which the site never shows.
for _items in PRODUCTS.values():
    for _p in _items:
        if isinstance(_p, dict) and isinstance(_p.get("name"), str):
            _p["name"] = re.sub(r"\s*[\u2013\u2014]\s*", ", ", _p["name"])


def examples(gifts, limit=3):
    """Up to three real products for a set of gift ideas, one per idea first. No prices."""
    lists = [PRODUCTS.get(term, []) for _, shop, term in gifts if shop == "noths"]
    out, names = [], set()
    for i in range(3):
        for lst in lists:
            if i < len(lst) and lst[i]["name"] not in names and len(out) < limit:
                out.append(lst[i])
                names.add(lst[i]["name"])
    return out


def examples_html(items, box_id):
    lis = "\n".join(
        f'<li><a href="{esc(x["url"])}" rel="sponsored nofollow noopener" target="_blank">'
        f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" width="120" height="120" loading="lazy" referrerpolicy="no-referrer" onerror="this.closest(\'li\').remove()">'
        f'<span>{esc(x["name"])}</span></a></li>' for x in items)
    hidden = "" if items else " hidden"
    return (f'<div class="examples" id="{box_id}"{hidden}><p class="result-label">Examples at notonthehighstreet</p>'
            f'<ul class="photos">{lis}</ul></div>')


EXAMPLES_JS = r"""function showExamples(box, items) {
  const ul = box.querySelector("ul");
  ul.replaceChildren(...items.map((x) => {
    const li = document.createElement("li");
    const a = document.createElement("a");
    a.href = x.url; a.rel = "sponsored nofollow noopener"; a.target = "_blank";
    const img = document.createElement("img");
    img.src = x.img; img.alt = x.name; img.width = 120; img.height = 120; img.loading = "lazy"; img.referrerPolicy = "no-referrer";
    img.onerror = () => li.remove();
    const n = document.createElement("span"); n.textContent = x.name;
    a.append(img, n); li.append(a); return li;
  }));
  box.hidden = items.length === 0;
}"""


# Free-licence photos (V9), downloaded into img/photos by the "Photos" Action from tools/photos.json.
PHOTOS = {k: v for k, v in json.load(open(os.path.join(ROOT, "tools", "photos.json"), encoding="utf-8")).items()
          if not k.startswith("_")}


def photo_html(key, cls="hero-photo", sizes="(min-width: 900px) 520px, 100vw", eager=True):
    """<img> for a downloaded photo, or "" if the Action hasn't fetched it yet."""
    p = PHOTOS.get(key)
    if not p or not os.path.exists(os.path.join(ROOT, "img", "photos", f"{key}-800.jpg")):
        return ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img class="{cls}" src="/img/photos/{key}-800.jpg" srcset="/img/photos/{key}-800.jpg 800w, /img/photos/{key}-1600.jpg 1600w" '
            f'sizes="{sizes}" width="800" height="533" alt="{esc(p["alt"])}" {load}>')


def thumb(gifts, fallback_svg, size=64, alt=""):
    """First feed product photo for a row (V2), else the drawing."""
    ex = examples(gifts, 1)
    if ex:
        x = ex[0]
        return (f'<img class="thumb" src="{esc(x["img"])}" alt="{esc(x["name"])}" width="{size}" height="{size}" loading="lazy" '
                f'referrerpolicy="no-referrer" onerror="this.onerror=null;this.src=\'{fallback_svg}\'">')
    return f'<img class="thumb thumb-art" src="{fallback_svg}" alt="{esc(alt)}" width="{size}" height="{size}" loading="lazy">'


def tint(hexv):
    return f'style="--c:{hexv}"'


def shop_all(mat):
    """Solid button to every anniversary gift for one material (V8)."""
    url, _ = shop_link("noths", f"{mat.lower()} anniversary gifts")
    return (f'<a class="button button-small" href="{esc(url)}" rel="sponsored nofollow noopener" target="_blank">'
            f'Shop {esc(mat.lower())} gifts</a>' + etsy_link(f"{mat.lower()} anniversary gift", "Browse on Etsy"))


def etsy_link(term, text, link_id=""):
    url, _ = shop_link("etsy", term)
    idattr = f' id="{link_id}"' if link_id else ""
    return (f' <a class="text-link"{idattr} href="{esc(url)}" rel="sponsored nofollow noopener" target="_blank">{esc(text)}</a>')


MILESTONES = [25, 30, 40, 50, 60]
PHOTO_CREDITS = ", ".join(f'<a href="{esc(p["page"])}" rel="noopener">{esc(p["alt"].split(",")[0].lower())}</a> by {esc(p["by"])}' for p in PHOTOS.values())


def hero_mosaic():
    """Home hero (V1, V9): the couple photo plus feed product photos for the big anniversaries."""
    main = photo_html("home", cls="mosaic-main")
    tiles = []
    for y, mat, alt, meaning, gifts in YEARS:
        if y in (25, 30, 40, 50):
            ex = examples(gifts, 1)
            if ex:
                x = ex[0]
                tiles.append(f'<li {tint(COLOURS[mat])}><a href="{esc(x["url"])}" rel="sponsored nofollow noopener" target="_blank">'
                             f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" width="160" height="160" referrerpolicy="no-referrer" '
                             f'onerror="this.closest(\'li\').remove()"><span><b>{y}</b> {esc(mat)}</span></a></li>')
    if not tiles:  # no feed yet: fall back to the drawings
        tiles = [f'<li {tint(COLOURS[m])}><a href="#year-{y}"><img src="{mat_img(m)}" alt="" width="160" height="160"><span><b>{y}</b> {m}</span></a></li>'
                 for y, m in ((25, "Silver"), (30, "Pearl"), (40, "Ruby"), (50, "Gold"))]
    return f'<div class="mosaic">{main}<ul class="mosaic-tiles" aria-label="Gifts for the big anniversaries">{"".join(tiles)}</ul></div>'


def milestone_rows():
    """The big anniversaries as wide rows, photo on one side and text on the other (V7)."""
    rows = []
    for y, mat, alt, meaning, gifts in YEARS:
        if y not in MILESTONES:
            continue
        pics = "".join(
            f'<a href="{esc(x["url"])}" rel="sponsored nofollow noopener" target="_blank"><img src="{esc(x["img"])}" alt="{esc(x["name"])}" '
            f'width="240" height="240" loading="lazy" referrerpolicy="no-referrer" onerror="this.closest(\'a\').remove()"></a>'
            for x in examples(gifts, 2))
        if not pics:
            pics = f'<img src="{mat_img(mat)}" alt="" width="240" height="240" loading="lazy">'
        modern = MODERN.get(y)
        modern_txt = f" The modern list says {modern.lower()}." if modern and modern != mat else ""
        rows.append(f"""  <div class="milestone" {tint(COLOURS[mat])}>
    <div class="milestone-pics">{pics}</div>
    <div class="milestone-text">
      <h3>{ordinal(y)} anniversary: {esc(mat.lower())}</h3>
      <p>{esc(meaning)}{esc(modern_txt)}</p>
      {shop_all(mat)} <a class="text-link" href="#year-{y}">See the {ordinal(y)} in the full list</a>
    </div>
  </div>""")
    return f"""<section class="wrap milestones" aria-labelledby="ms-title">
  <h2 id="ms-title">The big anniversaries</h2>
{chr(10).join(rows)}
</section>"""


# Year guides, once written: {year: ("/path", "link text")}. Each one is linked from its row in the full list.
GUIDES = {}


def recipient_links(year, mat):
    """Shop searches for one year's material, by who it's for (no extra pages)."""
    base = mat.lower()
    out = []
    for label, term in (("for him", f"{base} anniversary gifts for him"),
                        ("for her", f"{base} anniversary gifts for her"),
                        ("for you both", f"{ordinal(year)} anniversary gifts for couples")):
        url, _ = shop_link("noths", term)
        out.append({"label": label, "url": url})
    return out


def recipient_html(year, mat):
    return ", ".join(f'<a href="{esc(f["url"])}" rel="sponsored nofollow noopener" target="_blank">{esc(f["label"])}</a>'
                     for f in recipient_links(year, mat))


# Makes a calendar (.ics) file in the browser with a reminder a week before. Nothing is sent anywhere.
ICS_JS = r"""function downloadIcs(name, date, title, desc, yearly) {
  const p = (n) => String(n).padStart(2, "0");
  const day = (d) => d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate());
  const end = new Date(date); end.setDate(end.getDate() + 1);
  const now = new Date();
  const stamp = now.getUTCFullYear() + p(now.getUTCMonth() + 1) + p(now.getUTCDate()) + "T" + p(now.getUTCHours()) + p(now.getUTCMinutes()) + "00Z";
  const lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Paper to Pearl//Reminder//EN", "BEGIN:VEVENT",
    "UID:" + day(date) + "-" + Math.random().toString(36).slice(2) + "@papertopearl.co.uk", "DTSTAMP:" + stamp,
    "DTSTART;VALUE=DATE:" + day(date), "DTEND;VALUE=DATE:" + day(end), "SUMMARY:" + title,
    "DESCRIPTION:" + desc];
  if (yearly) lines.push("RRULE:FREQ=YEARLY");
  lines.push("BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + title + " is in a week", "TRIGGER:-P7D", "END:VALARM", "END:VEVENT", "END:VCALENDAR");
  const blob = new Blob([lines.join("\r\n")], { type: "text/calendar" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = name;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}"""


def shop_link(shop, term):
    if shop == "amazon":
        url = "https://www.amazon.co.uk/s?k=" + quote_plus(term)
        if AMAZON_TAG:
            url += "&tag=" + AMAZON_TAG
        return url, "Amazon"
    if shop == "etsy":
        target = "https://www.etsy.com/uk/search?q=" + quote_plus(term)
        return (f"https://click.linksynergy.com/deeplink?id={RAKUTEN_ID}&mid={ETSY_MID}&murl=" + quote(target, safe=""), "Etsy")
    url = "https://www.notonthehighstreet.com/search?term=" + quote_plus(term)
    if NOTHS_PARAMS:
        url += "&" + NOTHS_PARAMS
    return url, "notonthehighstreet"


HEADER_TMPL = """<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="/">
      LOGO_MARK
    </a>
    <nav aria-label="Main">
      <a href="/#finder">Anniversary gift finder</a>
      <a href="/#list">Full list by year</a>
      <a href="/birthstones">Birthstones</a>
      NEXT_OCCASION
      <a href="/#tools">More tools</a>
      <a href="/about">About</a>
    </nav>
  </div>
</header>"""

# The logo is one image (tools/wordmark.py draws img/logo.svg); the browser caches it across pages.
_vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', open(os.path.join(ROOT, "img", "logo.svg")).read())
LOGO_H = 64
LOGO_W = round(LOGO_H * int(_vb.group(1)) / int(_vb.group(2)))


def next_occasion_link():
    """The nearest main gift occasion from the build day goes in the main nav, so its page gets a link
    from every page during its peak. An occasion marked "minor" (Pancake Day) never takes that place: while
    it is the nearer date, its link sits in front. The daily offer rebuild moves the links on after each date."""
    from occasions import OCCASIONS
    when = lambda o: min(d for d in (o["date"](TODAY.year), o["date"](TODAY.year + 1)) if d >= TODAY)
    order = sorted(OCCASIONS, key=when)
    main = next(i for i, o in enumerate(order) if not o.get("minor"))
    return "\n      ".join(f'<a href="/{o["key"]}">{esc(o.get("nav", o["short"]))}</a>' for o in order[:main + 1])


HEADER_TMPL = HEADER_TMPL.replace("NEXT_OCCASION", next_occasion_link())
HEADER = HEADER_TMPL.replace("LOGO_MARK", f'<img class="logo" src="/img/logo.svg" alt="Paper to Pearl" width="{LOGO_W}" height="{LOGO_H}">')

# Offer banner (tools/offers.py fills tools/offer.json daily from the Awin Promotions API).
# The script hides it after its end date, in case the daily job stops.
_OFFER_FILE = os.path.join(ROOT, "tools", "offer.json")
OFFER = json.load(open(_OFFER_FILE, encoding="utf-8")) if os.path.exists(_OFFER_FILE) else {}


def offer_banner():
    if not OFFER.get("title") or not OFFER.get("end"):
        return ""
    url = OFFER.get("url") or "https://www.notonthehighstreet.com/"
    url += ("&" if "?" in url else "?") + NOTHS_PARAMS
    end = datetime.date.fromisoformat(OFFER["end"])
    code = f' Use code <strong>{esc(OFFER["code"])}</strong>.' if OFFER.get("code") else ""
    return (f'<aside class="offer" aria-label="Current offer" data-end="{end.isoformat()}"><div class="wrap">'
            f'<a href="{esc(url)}" rel="sponsored nofollow noopener" target="_blank">'
            f'notonthehighstreet: {esc(OFFER["title"])}.{code} Ends {end.day} {end:%B}.</a></div></aside>\n'
            '<script>(function(){var o=document.querySelector(".offer");'
            'if(o&&new Date()>new Date(o.dataset.end+"T23:59:59"))o.remove();})();</script>')


OFFER_HTML = offer_banner()

FOOTER_TOOLS = " ".join(f'<a href="{t["path"]}">{esc(t["name"])}</a>' for t in TOOLS)

FOOTER = f"""<footer class="site-footer">
  <div class="wrap footer-tools">
    <nav aria-label="All tools"><span class="footer-label">Free tools:</span> {FOOTER_TOOLS}</nav>
  </div>
  <div class="wrap footer-row">
    <p>Paper to Pearl is written and built with AI, using published traditions such as the UK anniversary list and the modern birthstone list. Lists differ a little between sources, so we show the common alternatives too. As an Amazon Associate we earn from qualifying purchases. We also earn commission on some notonthehighstreet and Etsy links. It never changes what you pay.</p>
    <nav aria-label="Footer"><a href="/about">About and how we make this site</a> <a href="/about#gift-ideas">How we choose gift ideas</a> <a href="/privacy">Privacy</a> <a href="/feed.xml">RSS</a></nav>
  </div>
</footer>"""


# Changes whenever the pearl favicon changes, so browsers fetch the new icon instead of a cached one.
# The same for the stylesheet: a design change gets a new address, so nobody sees new pages with the old styles.
CSS_V = hashlib.sha256(open(os.path.join(ROOT, "style.css"), "rb").read()).hexdigest()[:8]
ICON_V = hashlib.sha256(art.favicon().encode()).hexdigest()[:8]


def share_image(key):
    """Use the page's own share image if it has been drawn, else the home one."""
    rel = f"/img/share/{key}.png"
    if not os.path.exists(os.path.join(ROOT, rel.lstrip("/"))):
        rel = "/img/share/home.png"
    return SITE + rel


def page(title, description, path, body, extra_head="", crumb=None, img="home"):
    """crumb: the page's short name for the breadcrumb. None on the home page."""
    canonical = SITE + path
    image = share_image(img)
    crumb_html = ""
    if crumb:
        crumb_html = (f'<nav class="crumbs wrap" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">/</span> '
                      f'<span aria-current="page">{esc(crumb)}</span></nav>')
        crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": canonical}]}
        extra_head += '\n<script type="application/ld+json">' + json.dumps(crumb_ld) + "</script>"
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Paper to Pearl">
<meta property="og:locale" content="en_GB">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/fonts/public-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/source-serif-4-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?v={CSS_V}">
<link rel="icon" href="/favicon.ico?v={ICON_V}" sizes="48x48">
<link rel="icon" href="/favicon.svg?v={ICON_V}" type="image/svg+xml">
<link rel="icon" href="/img/favicon-32.png?v={ICON_V}" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v={ICON_V}">
<link rel="alternate" type="application/rss+xml" title="Paper to Pearl" href="{SITE}/feed.xml">
{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{OFFER_HTML}{HEADER}
<main id="main">
{crumb_html}
{body}
</main>
{FOOTER}
<script data-goatcounter="https://papertopearl.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>document.addEventListener("click",function(e){{var a=e.target.closest&&e.target.closest('a[rel~="sponsored"]');if(!a||!window.goatcounter||!window.goatcounter.count)return;var h=a.hostname,s=/linksynergy|etsy/.test(h)?"etsy":/amazon/.test(h)?"amazon":/notonthehighstreet|awin/.test(h)?"noths":"other";window.goatcounter.count({{path:"shop-"+s+(location.pathname=="/"?"/home":location.pathname),title:(a.innerText||a.textContent||"").replace(/\\s+/g," ").trim().slice(0,80),event:true}});}});</script>
</body>
</html>
"""


def related(current_path, heading="More free gift tools"):
    cards = "\n".join(
        f'    <a class="tool" href="{t["path"]}"><span class="tool-name">{esc(t["name"])}</span><span class="muted">{esc(t["blurb"])}</span></a>'
        for t in TOOLS if t["path"] != current_path)
    return f"""<section id="tools" class="wrap">
  <h2>{esc(heading)}</h2>
  <div class="tools">
{cards}
  </div>
</section>"""


def card(key, eyebrow, title, svg):  # eyebrow is no longer drawn on the image
    if any(c["key"] == key for c in CARDS):
        return
    CARDS.append({"key": key, "eyebrow": eyebrow, "title": title, "svg": svg})


def gift_cards(gifts):
    out = []
    for label, shop, term in gifts:
        url, shop_name = shop_link(shop, term)
        out.append(
            f'<a class="gift" href="{esc(url)}" rel="sponsored nofollow noopener" target="_blank">'
            f'<span class="gift-name">{esc(label)}</span>'
            f'<span class="gift-shop">Shop at {shop_name}</span></a>'
        )
    return "\n".join(out)


def build_index():
    years_json = []
    for y, mat, alt, meaning, gifts in YEARS:
        g = []
        for label, shop, term in gifts:
            url, shop_name = shop_link(shop, term)
            g.append({"label": label, "url": url, "shop": shop_name})
        years_json.append({"y": y, "m": mat, "alt": alt, "meaning": meaning, "img": mat_img(mat), "gifts": g,
                           "for": recipient_links(y, mat), "ex": examples(gifts), "c": COLOURS[mat],
                           "all": shop_link("noths", f"{mat.lower()} anniversary gifts")[0],
                           "etsy": shop_link("etsy", f"{mat.lower()} anniversary gift")[0]})

    first = YEARS[0]
    buttons = "\n".join(
        f'<button type="button" class="year" data-year="{y}" aria-pressed="{"true" if y == 1 else "false"}">{y}</button>'
        for y, *_ in YEARS
    )

    rows = []
    for y, mat, alt, meaning, gifts in YEARS:
        ideas = "".join(
            f'<li><a href="{esc(shop_link(shop, term)[0])}" rel="sponsored nofollow noopener" target="_blank">{esc(label)}</a></li>'
            for label, shop, term in gifts)
        alt_html = f'<br><span class="alt">{esc(alt)}</span>' if alt else ""
        guide = GUIDES.get(y)
        guide_html = f' <a href="{guide[0]}">{esc(guide[1])}</a>' if guide else ""
        rows.append(
            f'<tr id="year-{y}" {tint(COLOURS[mat])}><th scope="row"><span class="badge">{y}</span></th>'
            f'<td><div class="with-img">{thumb(gifts, mat_img(mat), alt=mat)}<span><strong>{esc(mat)}</strong>{alt_html}</span></div>'
            f'<p class="meaning">{esc(meaning)}{guide_html}</p></td>'
            f'<td data-label="Modern (US)">{esc(MODERN.get(y, "No modern gift"))}</td>'
            f'<td><ul class="row-gifts">{ideas}</ul>{shop_all(mat)}</td></tr>'
        )
    jump = " ".join(f'<a href="#year-{y}">{y}</a>' for y, *_ in YEARS)
    updated = data_date("tools/anniversaries.py")

    faq = [
        ("What is the traditional gift for each wedding anniversary?",
         "The UK list starts with paper for the first year, cotton for the second and leather for the third, then runs year by year to 15 (crystal). After that it moves in fives: china for 20, silver for 25, pearl for 30, ruby for 40, gold for 50 and diamond for 60. The UK list has no material for the years in between, such as the 16th, but the American list does, and we show those in a second table. The full table on this page goes up to the 70th."),
        ("Where does the anniversary gift list come from?",
         "Silver for 25 years and gold for 50 are the oldest parts. In Germany a wife was given a silver wreath after 25 years and a gold one after 50, a custom that is well recorded by the 1700s. By 1859 an American almanac listed paper, wood and tin as well. In the 1930s an American jewellers' trade association put together a longer list, and most modern lists are based on it."),
        ("Are the UK and US anniversary lists the same?",
         "Mostly. The clearest difference is the 6th, which is sugar in the UK and iron in the US. Some UK lists also have cotton for the 1st and paper for the 2nd, salt for the 8th and copper for the 9th. We follow the UK list Debrett's publishes, add blue sapphire for the 65th from other UK lists, and show the alternatives."),
        ("Do I have to stick to the traditional material?",
         "No. The material is a starting point. Plenty of people pick something with the colour or feel of the material, like a silver-toned frame for a 25th, rather than the material itself."),
    ]
    faq_html = "\n".join(
        f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq
    )
    between = "\n".join(
        f'<tr id="year-{y}"><th scope="row">{y}</th><td><strong>{esc(gift)}</strong>{f"<br><span class=muted>{esc(why)}</span>" if why else ""}</td>'
        f'<td><a href="{esc(shop_link(g[1], g[2])[0])}" rel="sponsored nofollow noopener" target="_blank">{esc(g[0])}</a></td></tr>'
        for y, gift, why, g in BETWEEN)
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "name": "Paper to Pearl", "alternateName": "papertopearl.co.uk", "url": SITE + "/"},
            {"@type": "Organization", "name": "Paper to Pearl", "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png"},
            webpage_ld("Anniversary gifts by year", "/", updated),
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq
            ]},
        ],
    }
    extra_head = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"

    body = f"""
<section class="band">
  <div class="hero wrap">
    <div class="hero-text">
      <h1>Anniversary gifts by year: which one is it, and what do you give?</h1>
      <p class="lede">{esc(anniversary_answer())} Pick any year to see what its material stands for and gift ideas that fit it.</p>
      <a class="button button-light" href="#finder">Find the gift</a>
    </div>
    {hero_mosaic()}
  </div>
</section>

<section id="finder" class="wrap">
  <div class="panel">
    <h2>Anniversary gift finder</h2>
    <p class="muted">Choose how many years you're celebrating.</p>
    <div class="years" role="group" aria-label="Years married">
{buttons}
    </div>
    <p class="muted small between-link">Celebrating the 16th to 19th, or the 21st to 29th? See <a href="#between">gifts for the years in between</a>.</p>
    <div class="result" aria-live="polite">
      <div class="material" id="r-panel" {tint(COLOURS[first[1]])}>
        <p class="result-label" id="r-year">Year {first[0]}</p>
        <img class="material-img" id="r-img" src="{mat_img(first[1])}" alt="Illustration of {esc(first[1].lower())}" width="140" height="140">
        <p class="material-name" id="r-material">{esc(first[1])}</p>
        <p class="alt" id="r-alt"></p>
        <p id="r-meaning">{esc(first[3])}</p>
      </div>
      <div class="ideas">
        <h3 id="r-ideas-title">Gift ideas for {esc(first[1].lower())}</h3>
        <div class="gifts" id="r-gifts">
{gift_cards(first[4])}
        </div>
        {examples_html(examples(first[4]), "r-examples")}
        <p><a class="button" id="r-all" href="{esc(shop_link("noths", first[1].lower() + " anniversary gifts")[0])}" rel="sponsored nofollow noopener" target="_blank">Shop all {esc(first[1].lower())} gifts</a>{etsy_link(first[1].lower() + " anniversary gift", "Browse " + first[1].lower() + " gifts on Etsy", "r-etsy")}</p>
        <p class="for-who">Browse {esc(first[1].lower())} anniversary gifts: <span id="r-for">{recipient_html(first[0], first[1])}</span></p>
      </div>
    </div>
    <form class="remind" id="remind">
      <h3>Get a reminder before your next anniversary</h3>
      <p class="muted small">Enter your wedding date and we'll make a calendar file with a yearly reminder a week before, plus a link back here for gift ideas. Nothing is sent to us: the file is made in your browser.</p>
      <label for="wed-date">Wedding date</label>
      <input type="date" id="wed-date" required>
      <button type="submit" class="button">Add to my calendar</button>
      <p class="small muted" id="remind-msg" role="status"></p>
      <p class="small">You can also put it on a <a href="/calendar">free printable UK calendar</a> with the family's birthdays.</p>
    </form>
  </div>
</section>

{milestone_rows()}

<section id="list" class="wrap">
  <h2>Wedding anniversary gifts by year: the full UK list</h2>
  <p class="muted">Every traditional anniversary material from the 1st to the 70th, with what it stands for. Where sources disagree, the common alternative is underneath. The modern list comes from the US and is used less in the UK, but some couples prefer it. <a href="/printables/anniversary-gifts-by-year.pdf">Download the printable chart (PDF)</a>.</p>
  {byline(updated, ANN_SOURCES)}
  <nav class="jump" aria-label="Jump to a year"><span>Jump to year:</span> {jump}</nav>
  <div class="table-wrap">
    <table>
      <thead><tr><th scope="col">Year</th><th scope="col">Traditional (UK)</th><th scope="col">Modern (US)</th><th scope="col">Gift ideas</th></tr></thead>
      <tbody>
{chr(10).join(rows)}
      </tbody>
    </table>
  </div>
</section>

<section id="between" class="wrap prose-wide">
  <h2>Gifts for the years in between</h2>
  <p>The traditional UK list names every year up to the 15th, then moves in fives. These come from American lists, for anyone who wants a theme for their 17th or 26th.</p>
  <div class="table-wrap">
    <table>
      <thead><tr><th scope="col">Year</th><th scope="col">Gift</th><th scope="col">Idea</th></tr></thead>
      <tbody>
{between}
      </tbody>
    </table>
  </div>
  <h2 id="king">A message from the King for a 60th, 65th or 70th</h2>
  <p>In the UK you can ask for a card from the King for a couple's diamond (60th), 65th or platinum (70th) anniversary, and for every year after the 70th. It's free for British nationals, but it isn't sent automatically, so someone has to apply.</p>
  <p>Apply online no more than five weeks before the day, or by post no more than three weeks before. You'll need a copy of the marriage certificate. The details are on <a href="https://www.gov.uk/get-birthday-anniversary-message-from-king" rel="noopener">GOV.UK</a>.</p>
</section>

{related("/")}

<section class="wrap faq">
  <h2>Common questions</h2>
{faq_html}
</section>

<script>
const YEARS = {json.dumps(years_json)};
const $ = (id) => document.getElementById(id);
function show(year) {{
  const d = YEARS.find((x) => x.y === year);
  if (!d) return;
  $("r-year").textContent = "Year " + d.y;
  $("r-material").textContent = d.m;
  $("r-img").src = d.img; $("r-img").alt = "Illustration of " + d.m.toLowerCase();
  $("r-alt").textContent = d.alt;
  $("r-meaning").textContent = d.meaning;
  $("r-ideas-title").textContent = "Gift ideas for " + d.m.toLowerCase();
  const box = $("r-gifts");
  box.replaceChildren(...d.gifts.map((g) => {{
    const a = document.createElement("a");
    a.className = "gift"; a.href = g.url; a.rel = "sponsored nofollow noopener"; a.target = "_blank";
    const n = document.createElement("span"); n.className = "gift-name"; n.textContent = g.label;
    const s = document.createElement("span"); s.className = "gift-shop"; s.textContent = "Shop at " + g.shop;
    a.append(n, s); return a;
  }}));
  $("r-for").replaceChildren(...d.for.flatMap((f, i) => {{
    const a = document.createElement("a");
    a.href = f.url; a.rel = "sponsored nofollow noopener"; a.target = "_blank"; a.textContent = f.label;
    return i ? [document.createTextNode(", "), a] : [a];
  }}));
  showExamples($("r-examples"), d.ex);
  $("r-panel").style.setProperty("--c", d.c);
  $("r-all").href = d.all; $("r-all").textContent = "Shop all " + d.m.toLowerCase() + " gifts";
  $("r-etsy").href = d.etsy; $("r-etsy").textContent = "Browse " + d.m.toLowerCase() + " gifts on Etsy";
  document.querySelector(".for-who").firstChild.textContent = "Browse " + d.m.toLowerCase() + " anniversary gifts: ";
  document.querySelectorAll(".year").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.year) === year)));
}}
document.querySelectorAll(".year").forEach((b) => b.addEventListener("click", () => {{
  const y = Number(b.dataset.year);
  show(y);
  history.replaceState(null, "", "#year-" + y);
}}));
const fromHash = Number((location.hash.match(/^#year-(\\d+)$/) || [])[1]);
if (fromHash) show(fromHash);
{ICS_JS}
{EXAMPLES_JS}
$("remind").addEventListener("submit", (e) => {{
  e.preventDefault();
  const v = $("wed-date").value;
  if (!v) return;
  const [y, m, d] = v.split("-").map(Number);
  const today = new Date(); today.setHours(0, 0, 0, 0);
  let next = new Date(today.getFullYear(), m - 1, d);
  if (next < today) next = new Date(today.getFullYear() + 1, m - 1, d);
  downloadIcs("our-anniversary.ics", next, "Our wedding anniversary",
    "Anniversary gift ideas by year: https://papertopearl.co.uk/", true);
  $("remind-msg").textContent = "Calendar file made. Open it to add the reminder to your calendar.";
}});
</script>
"""
    return page(
        "Anniversary Gifts by Year: Free UK Gift Finder | Paper to Pearl",
        "Find the traditional anniversary gift for every year, from paper (1st) to platinum (70th), with gift ideas for each. Free UK anniversary gift finder.",
        "/",
        body,
        extra_head,
        img="home",
    )


def build_birthstones():
    months_json = []
    for month, stone, alt, colour, hexv, note, gifts in MONTHS:
        g = []
        for label, shop, term in gifts:
            url, shop_name = shop_link(shop, term)
            g.append({"label": label, "url": url, "shop": shop_name})
        months_json.append({"month": month, "stone": stone, "alt": alt, "colour": colour, "img": gem_img(stone), "note": note, "gifts": g, "ex": examples(gifts), "c": hexv})

    first = MONTHS[0]
    buttons = "\n".join(
        f'<button type="button" class="year month" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}">{m[0][:3]}</button>'
        for i, m in enumerate(MONTHS)
    )
    rows = []
    for month, stone, alt, colour, hexv, note, gifts in MONTHS:
        url, shop_name = shop_link("noths", stone.lower() + " jewellery")
        rows.append(
            f'<tr id="{month.lower()}" {tint(hexv)}><th scope="row"><span class="badge badge-wide">{month}</span></th>'
            f'<td><div class="with-img">{thumb(gifts, gem_img(stone), alt=stone)}<strong>{esc(stone)}</strong></div></td>'
            f'<td>{esc(alt) if alt else "None"}</td><td>{esc(colour)}</td>'
            f'<td><a class="button button-small" href="{esc(url)}" rel="sponsored nofollow noopener" target="_blank">Shop {esc(stone.lower())}</a>{etsy_link(stone.lower() + " jewellery", "Browse on Etsy")}</td></tr>'
        )
    wear = "\n".join(
        f'<tr><th scope="row" class="bh-name">{m[0]}: {esc(m[1].lower())}</th><td data-label="Meaning">{esc(WEAR[m[1]][0])}</td>'
        f'<td data-label="Hardness">{WEAR[m[1]][1]}</td><td data-label="Everyday ring">{esc(WEAR[m[1]][2])}</td></tr>' for m in MONTHS)
    updated = data_date("tools/birthstones.py")
    faq = [
        ("What are the birthstones for each month?",
         "January garnet, February amethyst, March aquamarine, April diamond, May emerald, June pearl, July ruby, August peridot, September sapphire, October opal, November topaz and December tanzanite. Most months also have an alternative stone, listed in the table on this page."),
        ("Why do some months have more than one birthstone?",
         "Jewellers' trade bodies have added stones over the years. Citrine joined November in 1952, tanzanite joined December in 2002 and spinel joined August in 2016. June, August and December have the most, with three each."),
        ("Are UK and US birthstones the same?",
         "The main stone is the same for nearly every month, and the differences are in the alternatives. UK lists add rock crystal for April, chrysoprase for May, carnelian for July and lapis lazuli for September. US lists add alexandrite for June, spinel for August, tourmaline for October and zircon for December."),
        ("Is a birthstone a good gift?",
         "It's an easy way to make jewellery personal without engraving, and it works for birthdays, christenings and new-baby gifts. If the main stone is expensive, as with diamond or emerald, the alternative stone or a coloured crystal gives the same idea for less."),
    ]
    faq_html = "\n".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)
    ld = {"@context": "https://schema.org", "@graph": [
        webpage_ld("Birthstones by month", "/birthstones", updated),
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    extra_head = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"

    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>Birthstones by month: every month's stone, colour and alternatives</h1>
      <p class="lede">{esc(birthstone_answer())} Most months also have alternative stones. Pick a month to see them, the colour to look for and some gift ideas.</p>
    </div>
    {photo_html("birthstones")}
  </div>
</section>

<section id="finder" class="wrap">
  <div class="panel">
    <h2>Birthstone finder</h2>
    <p class="muted">Choose a birth month.</p>
    <div class="years" role="group" aria-label="Birth month">
{buttons}
    </div>
    <div class="result" aria-live="polite">
      <div class="material" id="b-panel" {tint(first[4])}>
        <p class="result-label" id="b-month">{first[0]}</p>
        <img class="material-img" id="b-img" src="{gem_img(first[1])}" alt="Illustration of a {esc(first[1].lower())}" width="140" height="140">
        <p class="material-name"><span id="b-stone">{esc(first[1])}</span></p>
        <p class="alt" id="b-alt"></p>
        <p id="b-colour">Colour: {esc(first[3])}</p>
        <p id="b-note">{esc(first[5])}</p>
      </div>
      <div class="ideas">
        <h3 id="b-ideas-title">{esc(first[1])} gift ideas</h3>
        <div class="gifts" id="b-gifts">
{gift_cards(first[6])}
        </div>
        {examples_html(examples(first[6]), "b-examples")}
      </div>
    </div>
  </div>
</section>

<section id="list" class="wrap">
  <h2>Birthstone chart by month</h2>
  <p class="muted">The modern birthstone list used by UK and US jewellers, with the usual alternatives. <a href="/printables/birthstones-by-month.pdf">Download the printable chart (PDF)</a>.</p>
  {byline(updated, BS_SOURCES)}
  <div class="table-wrap">
    <table>
      <thead><tr><th scope="col">Month</th><th scope="col">Birthstone</th><th scope="col">Alternatives</th><th scope="col">Colour</th><th scope="col">Shop</th></tr></thead>
      <tbody>
{chr(10).join(rows)}
      </tbody>
    </table>
  </div>
</section>

<section id="meanings" class="wrap">
  <h2>Birthstone meanings, and which stones suit a ring</h2>
  <p class="intro">Hardness is on the Mohs scale, where 10 is the hardest. A ring gets knocked more than a necklace, so a soft stone can scratch or chip with daily wear. Meanings differ from list to list, and these are ones that several share.</p>
  <div class="table-wrap">
    <table class="stack">
      <thead><tr><th scope="col">Month and stone</th><th scope="col">Said to stand for</th><th scope="col">Hardness</th><th scope="col">Good for an everyday ring?</th></tr></thead>
      <tbody>
{wear}
      </tbody>
    </table>
  </div>
  <p class="intro">For example, a September sapphire will stand up to a ring that's never taken off, but an October opal is safer as earrings or a necklace. If you want a ring for someone born in June or August, two of the alternative stones are much harder: alexandrite (8.5) and spinel (8).</p>
  <p class="intro">Perfume and make-up can damage pearls, so put them on last. Want something that isn't jewellery? Every month has a <a href="/birth-flowers">birth flower</a> too.</p>
</section>

{related("/birthstones")}

<section class="wrap faq">
  <h2>Common questions</h2>
{faq_html}
</section>

<script>
const MONTHS = {json.dumps(months_json)};
const $ = (id) => document.getElementById(id);
function show(i) {{
  const d = MONTHS[i];
  if (!d) return;
  $("b-month").textContent = d.month;
  $("b-stone").textContent = d.stone;
  $("b-img").src = d.img; $("b-img").alt = "Illustration of a " + d.stone.toLowerCase();
  $("b-alt").textContent = d.alt ? "Alternatives: " + d.alt : "";
  $("b-colour").textContent = "Colour: " + d.colour;
  $("b-note").textContent = d.note;
  $("b-ideas-title").textContent = d.stone + " gift ideas";
  $("b-gifts").replaceChildren(...d.gifts.map((g) => {{
    const a = document.createElement("a");
    a.className = "gift"; a.href = g.url; a.rel = "sponsored nofollow noopener"; a.target = "_blank";
    const n = document.createElement("span"); n.className = "gift-name"; n.textContent = g.label;
    const s = document.createElement("span"); s.className = "gift-shop"; s.textContent = "Shop at " + g.shop;
    a.append(n, s); return a;
  }}));
  showExamples($("b-examples"), d.ex);
  $("b-panel").style.setProperty("--c", d.c);
  document.querySelectorAll(".month").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.i) === i)));
}}
{EXAMPLES_JS}
document.querySelectorAll(".month").forEach((b) => b.addEventListener("click", () => {{
  const i = Number(b.dataset.i);
  show(i);
  history.replaceState(null, "", "#" + MONTHS[i].month.toLowerCase());
}}));
const h = location.hash.slice(1).toLowerCase();
const hi = MONTHS.findIndex((m) => m.month.toLowerCase() === h);
if (hi >= 0) show(hi);
</script>
"""
    return page(
        "Birthstones by Month: Chart, Colours and Gift Ideas | Paper to Pearl",
        "Find the birthstone for every month, from January garnet to December tanzanite, with colours, alternative stones and gift ideas.",
        "/birthstones",
        body,
        extra_head,
        crumb="Birthstones",
        img="birthstones",
    )


def build_birth_flowers():
    months_json = []
    for month, main, second, other, hexv, mean1, mean2, note, gifts in bf.MONTHS:
        g = []
        for label, shop, term in gifts:
            url, shop_name = shop_link(shop, term)
            g.append({"label": label, "url": url, "shop": shop_name})
        months_json.append({"month": month, "flower": main, "second": second, "other": other, "m1": mean1, "m2": mean2,
                            "img": flower_img(main), "note": note, "gifts": g, "ex": examples(gifts), "c": hexv})

    first = bf.MONTHS[0]
    buttons = "\n".join(
        f'<button type="button" class="year month" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}">{m[0][:3]}</button>'
        for i, m in enumerate(bf.MONTHS))
    rows = []
    for month, main, second, other, hexv, mean1, mean2, note, gifts in bf.MONTHS:
        url, _ = shop_link("noths", f"{month.lower()} birth flower")
        rows.append(
            f'<tr id="{month.lower()}" {tint(hexv)}><th scope="row"><span class="badge badge-wide">{month}</span></th>'
            f'<td><div class="with-img">{thumb(gifts, flower_img(main), alt=main)}<strong>{esc(main)}</strong></div></td>'
            f'<td>{esc(second) if second else "None"}</td><td>{esc(other) if other else "None"}</td><td>{esc(mean1.capitalize())}</td>'
            f'<td><a class="button button-small" href="{esc(url)}" rel="sponsored nofollow noopener" target="_blank">Shop {esc(month)} gifts</a>'
            f'{etsy_link(month.lower() + " birth flower", "Browse on Etsy")}</td></tr>')
    # Flower meanings, A to Z, for the "flower meanings" search.
    meanings = sorted({(m[1], m[5], m[0]) for m in bf.MONTHS} | {(m[2], m[6], m[0]) for m in bf.MONTHS if m[2] and m[6]})
    meaning_items = "\n".join(f"<li><strong>{esc(f)}</strong> ({esc(mo)}): {esc(me)}</li>" for f, me, mo in meanings)
    month_flowers = "\n".join(f"  <p>{esc(p)}</p>" for p in bf.MONTH_FLOWERS)

    updated = data_date("tools/birth_flowers.py")
    faq = [(q, a.format(answer=birth_flower_answer())) for q, a in bf.FAQ]
    faq_html = "\n".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)
    ld = {"@context": "https://schema.org", "@graph": [
        webpage_ld("Birth flowers by month", "/birth-flowers", updated),
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    extra_head = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"
    card("birth-flowers", "Free birth flower finder", "Birth flowers by month and what they mean",
         art.FLOWER_ART["Rose"]("card-flower"))

    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>Birth flowers by month: every month's flower and its meaning</h1>
      <p class="lede">{esc(birth_flower_answer())} {esc(bf.INTRO)}</p>
    </div>
    {photo_html("birth-flowers")}
  </div>
</section>

<section id="finder" class="wrap">
  <div class="panel">
    <h2>Birth flower finder</h2>
    <p class="muted">Choose a birth month.</p>
    <div class="years" role="group" aria-label="Birth month">
{buttons}
    </div>
    <div class="result" aria-live="polite">
      <div class="material" id="f-panel" {tint(first[4])}>
        <p class="result-label" id="f-month">{first[0]}</p>
        <img class="material-img" id="f-img" src="{flower_img(first[1])}" alt="Illustration of a {esc(first[1].lower())}" width="140" height="140">
        <p class="material-name"><span id="f-flower">{esc(first[1])}</span></p>
        <p id="f-mean">Meaning: {esc(first[5])}</p>
        <p class="alt" id="f-second">Second flower: {esc(first[2])}, meaning {esc(first[6])}</p>
        <p id="f-note">{esc(first[7])}</p>
      </div>
      <div class="ideas">
        <h3 id="f-ideas-title">{esc(first[0])} birth flower gift ideas</h3>
        <div class="gifts" id="f-gifts">
{gift_cards(first[8])}
        </div>
        {examples_html(examples(first[8]), "f-examples")}
      </div>
    </div>
  </div>
</section>

<section id="list" class="wrap">
  <h2>Birth flower chart by month</h2>
  <p class="muted">The list most UK florists and gardening sites use, with the second flower and the alternatives some lists give.</p>
  {byline(updated, bf.SOURCES)}
  <div class="table-wrap">
    <table>
      <thead><tr><th scope="col">Month</th><th scope="col">Birth flower</th><th scope="col">Second flower</th><th scope="col">Also on some lists</th><th scope="col">Meaning</th><th scope="col">Shop</th></tr></thead>
      <tbody>
{chr(10).join(rows)}
      </tbody>
    </table>
  </div>
  <p>{esc(birth_flower_example())}</p>
</section>

<section class="wrap prose-wide">
  <h2 id="meanings">Birth flower meanings</h2>
  <p>{esc(bf.MEANINGS_INTRO)}</p>
  <ul class="bh-list">
{meaning_items}
  </ul>
  <h2 id="month-flowers">What are month flowers?</h2>
{month_flowers}
  <p>Looking for a birthstone to go with the flower? The <a href="/birthstones">birthstone finder</a> has every month's stone.</p>
</section>

{related("/birth-flowers")}

<section class="wrap faq">
  <h2>Common questions</h2>
{faq_html}
</section>

<script>
const MONTHS = {json.dumps(months_json)};
const $ = (id) => document.getElementById(id);
function show(i) {{
  const d = MONTHS[i];
  if (!d) return;
  $("f-month").textContent = d.month;
  $("f-flower").textContent = d.flower;
  $("f-img").src = d.img; $("f-img").alt = "Illustration of a " + d.flower.toLowerCase();
  $("f-mean").textContent = "Meaning: " + d.m1;
  $("f-second").textContent = d.second ? "Second flower: " + d.second + (d.m2 ? ", meaning " + d.m2 : "") : "No second flower on most lists";
  $("f-note").textContent = d.note;
  $("f-ideas-title").textContent = d.month + " birth flower gift ideas";
  $("f-gifts").replaceChildren(...d.gifts.map((g) => {{
    const a = document.createElement("a");
    a.className = "gift"; a.href = g.url; a.rel = "sponsored nofollow noopener"; a.target = "_blank";
    const n = document.createElement("span"); n.className = "gift-name"; n.textContent = g.label;
    const s = document.createElement("span"); s.className = "gift-shop"; s.textContent = "Shop at " + g.shop;
    a.append(n, s); return a;
  }}));
  showExamples($("f-examples"), d.ex);
  $("f-panel").style.setProperty("--c", d.c);
  document.querySelectorAll(".month").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.i) === i)));
}}
{EXAMPLES_JS}
document.querySelectorAll(".month").forEach((b) => b.addEventListener("click", () => {{
  const i = Number(b.dataset.i);
  show(i);
  history.replaceState(null, "", "#" + MONTHS[i].month.toLowerCase());
}}));
const h = location.hash.slice(1).toLowerCase();
const hi = MONTHS.findIndex((m) => m.month.toLowerCase() === h);
if (hi >= 0) show(hi);
</script>
"""
    return page(
        "Birth Flowers by Month: Chart, Meanings and Gift Ideas | Paper to Pearl",
        "Find the birth flower for every month, from January carnation to December holly, with second flowers, meanings and gift ideas.",
        "/birth-flowers", body, extra_head, crumb="Birth flowers", img="birth-flowers")


# ---------- birthday profile: /birthday ----------

def md_text(md):
    return f"{md[1]} {calendar.month_name[md[0]]}"


def star_sign(month, day):
    for name, start, end, *_ in bd.SIGNS:
        if start <= end:
            if start <= (month, day) <= end:
                return name
        elif (month, day) >= start or (month, day) <= end:
            return name


def sign_gifts(sign):
    return [(label.format(sign=sign), shop, term.format(sign=sign.lower())) for label, shop, term in bd.SIGN_GIFTS]


def birthday_profile(y, m, d):
    """Weekday, rhyme line, birthstone, birth flower and star sign for one date, from the data files."""
    day = datetime.date(y, m, d)
    weekday = day.strftime("%A")
    return {"date": fmt_day(day), "weekday": weekday, "rhyme": dict(bd.RHYME)[weekday],
            "stone": MONTHS[m - 1][1], "flower": bf.MONTHS[m - 1][1], "sign": star_sign(m, d)}


def birthday_answer():
    """First sentence of the birthday page, built from the data and the example date."""
    p = birthday_profile(*bd.EXAMPLE)
    month = calendar.month_name[bd.EXAMPLE[1]]
    return (f"Every date of birth falls on a day of the week and has its own birthstone, birth flower and star sign. "
            f"{p['date']}, for example, was a {p['weekday']}: the stone for {month} is {p['stone'].lower()} and the flower "
            f"is {p['flower'].lower()}, and that date sits in {p['sign']}.")


def birthday_example():
    p = birthday_profile(*bd.WORKED)
    return (f"Someone born on {p['date']} was born on a {p['weekday']} (\"{p['rhyme'][0].upper() + p['rhyme'][1:]}\"), "
            f"their birthstone is {p['stone'].lower()}, their birth flower is {p['flower'].lower()} and their star sign is {p['sign']}.")


def build_birthday():
    path = "/birthday"
    months_json = []
    for i in range(12):
        st, fl = MONTHS[i], bf.MONTHS[i]
        g = lambda gifts: [dict(zip(("label", "url", "shop"), (lab, *shop_link(sh, t)))) for lab, sh, t in gifts]
        months_json.append({"month": st[0], "stone": st[1], "sc": st[4], "simg": gem_img(st[1]), "sg": g(st[6]),
                            "flower": fl[1], "fmean": fl[5], "fimg": flower_img(fl[1]), "fg": g(fl[8])})
    signs_json = [{"name": n, "s": list(a), "e": list(b), "el": el, "sym": sym,
                   "dates": f"{md_text(a)} to {md_text(b)}",
                   "g": [dict(zip(("label", "url", "shop"), (lab, *shop_link(sh, t)))) for lab, sh, t in sign_gifts(n)]}
                  for n, a, b, el, sym in bd.SIGNS]

    ex = bd.EXAMPLE
    p = birthday_profile(*ex)
    m0, f0 = MONTHS[ex[1] - 1], bf.MONTHS[ex[1] - 1]
    sign0 = next(s for s in bd.SIGNS if s[0] == p["sign"])
    day_opts = "".join(f'<option value="{d}"{" selected" if d == ex[2] else ""}>{d}</option>' for d in range(1, 32))
    month_opts = "".join(f'<option value="{i}"{" selected" if i == ex[1] else ""}>{calendar.month_name[i]}</option>' for i in range(1, 13))

    # Answers in the HTML: by month, by star sign and by day of the week.
    month_rows = []
    for i in range(12):
        mn = i + 1
        ending = next(s for s in bd.SIGNS if s[2][0] == mn)
        starting = next(s for s in bd.SIGNS if s[1][0] == mn)
        month_rows.append(
            f'<tr {tint(MONTHS[i][4])}><th scope="row"><span class="badge badge-wide">{MONTHS[i][0]}</span></th>'
            f'<td data-label="Birthstone"><a href="/birthstones#{MONTHS[i][0].lower()}">{esc(MONTHS[i][1])}</a></td>'
            f'<td data-label="Birth flower"><a href="/birth-flowers#{MONTHS[i][0].lower()}">{esc(bf.MONTHS[i][1])}</a></td>'
            f'<td data-label="Star signs">{ending[0]} to {md_text(ending[2])}, {starting[0]} from {md_text(starting[1])}</td></tr>')
    sign_rows = []
    for n, a, b, el, sym in bd.SIGNS:
        url, _ = shop_link("noths", f"{n.lower()} gifts")
        sign_rows.append(
            f'<tr id="sign-{n.lower()}"><th scope="row" class="bh-name">{n}</th><td data-label="Dates">{md_text(a)} to {md_text(b)}</td>'
            f'<td data-label="Element">{el}</td><td data-label="Symbol">{sym.capitalize()}</td>'
            f'<td><a class="button button-small" href="{esc(url)}" rel="sponsored nofollow noopener" target="_blank">Shop {n} gifts</a>'
            f'{etsy_link(n.lower() + " zodiac gift", "Browse on Etsy")}</td></tr>')
    rhyme_rows = "\n".join(f'<tr><th scope="row" class="bh-name">{d}</th><td>{esc(line[0].upper() + line[1:])}</td></tr>' for d, line in bd.RHYME)
    feb_stone, feb_flower = MONTHS[1][1].lower(), bf.MONTHS[1][1].lower()

    updated = data_date("tools/birthday.py")
    aries = next(s for s in bd.SIGNS if s[0] == "Aries")
    faq = [(q, a.format(aries="Aries", aries_start=md_text(aries[1]), aries_end=md_text(aries[2]))) for q, a in bd.FAQ]
    faq_html = "\n".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)
    ld = {"@context": "https://schema.org", "@graph": [
        webpage_ld("What day was I born? Birthday finder", path, updated),
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    extra_head = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"
    card("birthday", "Free birthday finder", "What day was I born? Weekday, birthstone, flower and star sign", art.birthday_cake())

    sources = bd.SOURCES + [BS_SOURCES[0], bf.SOURCES[0]]
    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>What day was I born? Your weekday, birthstone, birth flower and star sign</h1>
      <p class="lede">{esc(birthday_answer())} {esc(bd.INTRO)}</p>
    </div>
  </div>
</section>

<section id="finder" class="wrap">
  <div class="panel">
    <h2>Birthday finder</h2>
    <form id="d-form" class="cal-form" autocomplete="off">
      <span class="cf cf-half"><label for="d-day">Day</label><select id="d-day">{day_opts}</select></span>
      <span class="cf cf-half"><label for="d-month">Month</label><select id="d-month">{month_opts}</select></span>
      <span class="cf"><label for="d-year">Year</label><input type="text" id="d-year" inputmode="numeric" maxlength="4" value="{ex[0]}"></span>
      <button type="submit" class="button">Show my birthday</button>
    </form>
    <p id="d-msg" role="status"></p>
    <div class="result" aria-live="polite">
      <div class="material" id="d-panel" {tint(m0[4])}>
        <p class="result-label" id="d-date">{p["date"]}</p>
        <p class="material-name"><span id="d-weekday">{p["weekday"]}</span></p>
        <p id="d-rhyme">&ldquo;{esc(p["rhyme"][0].upper() + p["rhyme"][1:])}&rdquo;</p>
        <p id="d-next"></p>
      </div>
      <div class="ideas bday">
        <h3 id="d-stone-title">Birthstone: {esc(m0[1])}</h3>
        <div class="with-img"><img class="thumb thumb-art" id="d-stone-img" src="{gem_img(m0[1])}" alt="" width="64" height="64"><p id="d-stone-note"><a href="/birthstones#{m0[0].lower()}">More about {esc(m0[0])} birthstones</a></p></div>
        <div class="gifts" id="d-stone-gifts">
{gift_cards(m0[6])}
        </div>
        <h3 id="d-flower-title">Birth flower: {esc(f0[1])}</h3>
        <div class="with-img"><img class="thumb thumb-art" id="d-flower-img" src="{flower_img(f0[1])}" alt="" width="64" height="64"><p id="d-flower-note">Meaning: {esc(f0[5])}. <a href="/birth-flowers#{f0[0].lower()}">More about {esc(f0[0])} flowers</a></p></div>
        <div class="gifts" id="d-flower-gifts">
{gift_cards(f0[8])}
        </div>
        <h3 id="d-sign-title">Star sign: {esc(p["sign"])}</h3>
        <p id="d-sign-note">{md_text(sign0[1])} to {md_text(sign0[2])}. {sign0[3]} sign, symbol the {sign0[4]}.</p>
        <div class="gifts" id="d-sign-gifts">
{gift_cards(sign_gifts(p["sign"]))}
        </div>
      </div>
    </div>
  </div>
</section>

<section id="list" class="wrap">
  <h2>Birthstone, birth flower and star signs by month</h2>
  {byline(updated, sources)}
  <div class="table-wrap">
    <table class="stack">
      <thead><tr><th scope="col">Month</th><th scope="col">Birthstone</th><th scope="col">Birth flower</th><th scope="col">Star signs</th></tr></thead>
      <tbody>
{chr(10).join(month_rows)}
      </tbody>
    </table>
  </div>
  <p>{esc(birthday_example())}</p>
</section>

<section id="days" class="wrap prose-wide">
  <h2>Monday's child: the rhyme for each day of the week</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th scope="col">Born on a</th><th scope="col">The rhyme says</th></tr></thead>
      <tbody>
{rhyme_rows}
      </tbody>
    </table>
  </div>
{chr(10).join(f"  <p>{esc(t)}</p>" for t in bd.RHYME_NOTES)}
</section>

<section id="signs" class="wrap">
  <h2>Star sign dates</h2>
{chr(10).join(f'  <p class="intro">{esc(t)}</p>' for t in bd.SIGN_NOTES)}
  <div class="table-wrap">
    <table class="stack">
      <thead><tr><th scope="col">Star sign</th><th scope="col">Dates</th><th scope="col">Element</th><th scope="col">Symbol</th><th scope="col">Shop</th></tr></thead>
      <tbody>
{chr(10).join(sign_rows)}
      </tbody>
    </table>
  </div>
  <h3 id="leap-day">Born on 29 February</h3>
  <p class="intro">{esc(bd.LEAP_NOTE.format(stone=feb_stone, flower=feb_flower))}</p>
</section>

{related(path)}

<section class="wrap faq">
  <h2>Common questions</h2>
{faq_html}
</section>

<script>
const MONTHS = {json.dumps(months_json)};
const SIGNS = {json.dumps(signs_json)};
const RHYME = {json.dumps(dict(bd.RHYME))};
const FIRST = {bd.FIRST_YEAR};
const $ = (id) => document.getElementById(id);
const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const MNAMES = MONTHS.map((m) => m.month);
const cap = (s) => s[0].toUpperCase() + s.slice(1);
const fmt = (d) => d.getDate() + " " + MNAMES[d.getMonth()] + " " + d.getFullYear();
function signFor(m, d) {{
  const k = m * 100 + d;
  return SIGNS.find((s) => {{
    const a = s.s[0] * 100 + s.s[1], b = s.e[0] * 100 + s.e[1];
    return a <= b ? k >= a && k <= b : k >= a || k <= b;
  }});
}}
function gifts(box, list) {{
  $(box).replaceChildren(...list.map((g) => {{
    const a = document.createElement("a");
    a.className = "gift"; a.href = g.url; a.rel = "sponsored nofollow noopener"; a.target = "_blank";
    const n = document.createElement("span"); n.className = "gift-name"; n.textContent = g.label;
    const s = document.createElement("span"); s.className = "gift-shop"; s.textContent = "Shop at " + g.shop;
    a.append(n, s); return a;
  }}));
}}
function link(text, href) {{ const a = document.createElement("a"); a.href = href; a.textContent = text; return a; }}
function nextBirthday(m, d) {{
  const now = new Date(); now.setHours(0, 0, 0, 0);
  for (let y = now.getFullYear(); y < now.getFullYear() + 9; y++) {{
    const b = new Date(y, m - 1, d);
    if (b.getMonth() === m - 1 && b >= now) return b;
  }}
}}
function show(y, m, d) {{
  const date = new Date(y, m - 1, d);
  const thisYear = new Date().getFullYear();
  if (date.getMonth() !== m - 1) {{ $("d-msg").textContent = MNAMES[m - 1] + " " + y + " has no " + d + "."; return false; }}
  if (!(y >= FIRST && y <= thisYear)) {{ $("d-msg").textContent = "Enter a year from " + FIRST + " to " + thisYear + "."; return false; }}
  $("d-msg").textContent = "";
  const wd = DAYS[date.getDay()];
  const mo = MONTHS[m - 1], sg = signFor(m, d);
  $("d-date").textContent = fmt(date);
  $("d-weekday").textContent = wd;
  $("d-rhyme").textContent = "\u201c" + cap(RHYME[wd]) + "\u201d";
  const nb = nextBirthday(m, d);
  $("d-next").textContent = nb ? (m === 2 && d === 29 ? "The next 29 February is " : "Your next birthday is ") + DAYS[nb.getDay()] + " " + fmt(nb) + "." : "";
  $("d-panel").style.setProperty("--c", mo.sc);
  $("d-stone-title").textContent = "Birthstone: " + mo.stone;
  $("d-stone-img").src = mo.simg;
  $("d-stone-note").replaceChildren(link("More about " + mo.month + " birthstones", "/birthstones#" + mo.month.toLowerCase()));
  gifts("d-stone-gifts", mo.sg);
  $("d-flower-title").textContent = "Birth flower: " + mo.flower;
  $("d-flower-img").src = mo.fimg;
  $("d-flower-note").replaceChildren("Meaning: " + mo.fmean + ". ", link("More about " + mo.month + " flowers", "/birth-flowers#" + mo.month.toLowerCase()));
  gifts("d-flower-gifts", mo.fg);
  $("d-sign-title").textContent = "Star sign: " + sg.name;
  $("d-sign-note").textContent = sg.dates + ". " + sg.el + " sign, symbol the " + sg.sym + ".";
  gifts("d-sign-gifts", sg.g);
  return true;
}}
$("d-form").addEventListener("submit", (e) => {{
  e.preventDefault();
  const y = Number($("d-year").value.trim()), m = Number($("d-month").value), d = Number($("d-day").value);
  if (show(y, m, d)) history.replaceState(null, "", "#" + y + "-" + String(m).padStart(2, "0") + "-" + String(d).padStart(2, "0"));
}});
const hm = location.hash.match(/^#([0-9]{{4}})-([0-9]{{2}})-([0-9]{{2}})$/);
if (hm) {{
  const [y, m, d] = hm.slice(1).map(Number);
  $("d-year").value = y; $("d-month").value = m; $("d-day").value = d;
  show(y, m, d);
}} else {{
  show({ex[0]}, {ex[1]}, {ex[2]});
}}
</script>
"""
    return page("What Day Was I Born? Weekday, Birthstone and Star Sign | Paper to Pearl",
                "Find the day of the week you were born, with your birthstone, birth flower, star sign and Monday's child rhyme line, plus gift ideas for each.",
                path, body, extra_head, crumb="What day was I born?", img="birthday")


# ---------- party games: /mr-and-mrs-questions and /hen-party-games ----------

PARTY_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img">'
             '<g transform="rotate(-10 45 62)"><rect x="20" y="26" width="48" height="68" rx="5" fill="#fff" stroke="#5B2D6B" stroke-width="2.5"/>'
             '<path d="M44 74c-14-9-16-16-13-21 3-5 10-4 13 1 3-5 10-6 13-1 3 5 1 12-13 21z" fill="#B94A34"/></g>'
             '<g transform="rotate(9 78 62)"><rect x="54" y="28" width="48" height="68" rx="5" fill="#5B2D6B"/>'
             '<text x="78" y="75" text-anchor="middle" font-family="Georgia,serif" font-weight="600" font-size="38" fill="#fff">?</text></g></svg>')


def kit_box():
    """The paid printable kit. Nothing shows until its Payhip link is set in party_games.py."""
    k = pgm.KIT
    if not k["url"]:
        return ""
    return f"""<section class="wrap" id="kit">
  <div class="kit">
    <img src="/img/party-kit.jpg" alt="Four pages from the printable kit: the cover, question cards, a bingo sheet and dare cards" width="1000" height="560" loading="lazy">
    <div>
      <h2>Print the whole party for {esc(k["price"])}</h2>
      <p>The {esc(k["name"])} is a 32-page A4 PDF. It has 50 question cards that aren't on this site, a sheet to send the partner, a scoring sheet for the host, 12 bingo cards, 24 dare cards, a quiz, a two-hour plan and a certificate.</p>
      <p><a class="button" href="{esc(k["url"])}" rel="noopener">Buy the printable kit</a></p>
      <p class="small muted">Sold through Payhip as a download. Nothing is posted. Written and designed with AI.</p>
    </div>
  </div>
</section>
"""


def party_faq(faq, name, path, updated):
    ld = {"@context": "https://schema.org", "@graph": [
        webpage_ld(name, path, updated),
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    rows = "\n".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)
    return ('<script type="application/ld+json">' + json.dumps(ld) + "</script>",
            f'<section class="wrap faq">\n  <h2>Common questions</h2>\n{rows}\n</section>')


def party_byline(updated):
    return (f'<p class="byline small muted">Updated <time datetime="{updated.isoformat()}">{fmt_day(updated)}</time>. '
            'Written with AI. <a href="/about">How we make this site</a>.</p>')


def build_mr_and_mrs():
    path = "/mr-and-mrs-questions"
    updated = data_date("tools/party_games.py")
    total = sum(len(qs) for _, qs in pgm.QUESTIONS)
    extra_head, faq_html = party_faq(pgm.MM_FAQ, "Mr and Mrs questions", path, updated)
    card("mr-and-mrs-questions", "Free party questions", "Mr and Mrs questions for a hen party", PARTY_SVG)
    groups, n = [], 0
    for name, qs in pgm.QUESTIONS:
        rows = []
        for q in qs:
            n += 1
            rows.append(f'<tr><td class="tick"><input type="checkbox" id="q{n}" class="pick"></td><td><label for="q{n}">{esc(q)}</label></td></tr>')
        groups.append(f"""<div class="qgroup"><h3 id="{slug(name)}">{esc(name)}</h3>
<table class="qs"><thead><tr><th scope="col">Pick</th><th scope="col">Question</th></tr></thead><tbody>
{chr(10).join(rows)}
</tbody></table></div>""")
    jump = " ".join(f'<a href="#{slug(name)}">{esc(name)}</a>' for name, _ in pgm.QUESTIONS)
    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>Mr and Mrs questions: {total} to choose from</h1>
      <p class="lede">To play Mr and Mrs, ask the partner a set of questions before the party, then see how many of their answers the bride can guess. It works for a hen do, a stag do or an engagement party. Tick the questions you like and print your list.</p>
      <a class="button button-light" href="#questions">Pick your questions</a>
    </div>
  </div>
</section>

<section class="wrap" id="questions">
  <h2>Pick your questions</h2>
  <p class="print-title">Mr and Mrs questions</p>
  <p class="muted">The wording is for reading to the bride. When you send them to her partner, turn them round, so "What is your partner's favourite film?" becomes "What is your favourite film?"</p>
  {party_byline(updated)}
  <div class="picker" id="picker">
    <p id="count" role="status">No questions picked yet</p>
    <button type="button" class="button button-small" id="mix">Pick 20 for me</button>
    <button type="button" class="button button-small" id="print">Print my list</button>
    <button type="button" class="link-button" id="clear">Clear</button>
  </div>
  <p class="jump"><span>Jump to:</span> {jump}</p>
  <div class="qgroups">
{chr(10).join(groups)}
  </div>
</section>

{kit_box()}
<section class="wrap prose-wide">
  <h2>How to play Mr and Mrs</h2>
  <ol class="bh-list">
    <li>A week or so before the party, send the partner your questions. Ask for written answers, or a video of them answering.</li>
    <li>At the party, read each question to the bride. She says what she thinks her partner answered.</li>
    <li>Read out or play the partner's answer. A match scores a point.</li>
    <li>For a wrong answer, give her a small forfeit you agreed with her beforehand.</li>
  </ol>
  <p>For example, you ask "What is your partner's usual takeaway order?" and the bride says a chicken korma. If her partner wrote korma, she scores. If it says pad thai, she does the forfeit.</p>
  <p>Planning more than one game? See our <a href="/hen-party-games">15 hen party games</a>, or make free <a href="/hen-party-bingo">hen party bingo cards</a>.</p>
</section>

{related(path)}

{faq_html}

<script>
const picks = [...document.querySelectorAll(".pick")];
const count = document.getElementById("count");
function update() {{
  const n = picks.filter((p) => p.checked).length;
  count.textContent = n === 0 ? "No questions picked yet" : n + (n === 1 ? " question picked" : " questions picked");
  document.body.classList.toggle("has-picks", n > 0);
}}
picks.forEach((p) => p.addEventListener("change", update));
document.getElementById("clear").addEventListener("click", () => {{ picks.forEach((p) => {{ p.checked = false; }}); update(); }});
document.getElementById("mix").addEventListener("click", () => {{
  const pool = picks.slice();
  for (let i = pool.length - 1; i > 0; i--) {{ const j = Math.floor(Math.random() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }}
  picks.forEach((p) => {{ p.checked = false; }});
  pool.slice(0, 20).forEach((p) => {{ p.checked = true; }});
  update();
}});
document.getElementById("print").addEventListener("click", () => {{
  const none = !picks.some((p) => p.checked);
  document.querySelectorAll(".qs tr, .qgroup").forEach((el) => {{ if (el.closest("tbody") || el.className === "qgroup") el.classList.toggle("unpicked", !none && !el.querySelector(".pick:checked")); }});
  window.print();
}});
update();
</script>
"""
    return page(f"{total} Mr and Mrs Questions for a Hen Party | Paper to Pearl",
                f"{total} Mr and Mrs questions for a hen do: funny, sweet, cheeky and easy ones. Tick your favourites, print the list and learn how to play.",
                path, body, extra_head, crumb="Mr and Mrs questions", img="mr-and-mrs-questions")


HEN_GIFTS = [("Hen party games to buy", "noths", "hen party games"), ("Hen party decorations", "noths", "hen party decorations"),
             ("Hen party sashes", "amazon", "hen party sash"), ("A present for the bride", "noths", "bride to be gift")]


def build_hen_games():
    path = "/hen-party-games"
    updated = data_date("tools/party_games.py")
    extra_head, faq_html = party_faq(pgm.HEN_FAQ, "Hen party games", path, updated)
    card("hen-party-games", "Free party games", "15 hen party games and how to play them", PARTY_SVG)
    where = {("home",): "At home", ("out",): "Out and about", ("home", "out"): "Anywhere"}
    rows, n = [], len(pgm.GAMES)
    quiz = "\n".join(f"    <li>{esc(q)}</li>" for q in pgm.BRIDE_QUIZ)
    dares = "\n".join(f"    <li>{esc(d)}</li>" for d in pgm.FREE_DARES)
    for name, lo, hi, mins, places, mood, needs, how in pgm.GAMES:
        link = ' <a href="/mr-and-mrs-questions">Get the questions</a>.' if name == "Mr and Mrs" else (
            ' <a href="/#list">See the full list</a>.' if name == "The anniversary match" else
            ' <a href="/hen-party-bingo">Make free cards</a>.' if name == "Hen party bingo" else
            ' <a href="#dares">Get some dares</a>.' if name == "Dare cards" else
            ' <a href="#bride-quiz">Get the questions</a>.' if name == "Who knows the bride best?" else "")
        rows.append(f'<tr data-lo="{lo}" data-hi="{hi}" data-mins="{mins}" data-place="{" ".join(places)}"><th scope="row">{esc(name)}</th>'
                    f'<td>{esc(how)}{link}</td><td data-label="Players">{lo} to {hi}</td><td data-label="Time">{mins} min</td>'
                    f'<td data-label="Where">{where[places]}</td><td data-label="You need">{esc(needs)}</td></tr>')
    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>{n} hen party games and how to play them</h1>
      <p class="lede">Good hen party games include Mr and Mrs, hen party bingo, the toilet roll wedding dress, two truths and a lie, and a photo scavenger hunt. Two or three is enough for most hen dos.</p>
      <a class="button button-light" href="#games">Find a game</a>
    </div>
  </div>
</section>

<section class="wrap" id="games">
  <h2>Find a game for your group</h2>
  {party_byline(updated)}
  <form class="picker" id="filter">
    <span class="field"><label for="f-n">Players</label><input type="number" id="f-n" min="3" max="40" inputmode="numeric" placeholder="Any"></span>
    <span class="field"><label for="f-p">Where</label><select id="f-p"><option value="">Anywhere</option><option value="home">At home</option><option value="out">Out and about</option></select></span>
    <span class="field"><label for="f-t">Time</label><select id="f-t"><option value="">Any length</option><option value="15">15 minutes or less</option><option value="30">30 minutes or less</option></select></span>
    <p id="f-count" role="status">{n} games</p>
  </form>
  <div class="table-wrap" id="list">
    <table class="games">
      <thead><tr><th scope="col">Game</th><th scope="col">How to play</th><th scope="col">Players</th><th scope="col">Time</th><th scope="col">Where</th><th scope="col">You need</th></tr></thead>
      <tbody>
{chr(10).join(rows)}
      </tbody>
    </table>
  </div>
  <p>For example, ten people in a restaurant with half an hour to fill could play Mr and Mrs, or start with Who knows the bride best? and finish with The anniversary match.</p>
</section>

<section class="wrap prose-wide">
  <h2 id="bride-quiz">How well do you know the bride? 12 questions</h2>
  <p>The bride writes down her answers in secret. Everyone else guesses, and the most matches wins.</p>
  <ol class="bh-list">
{quiz}
  </ol>
  <h2 id="dares">12 hen do dares</h2>
  <p>These are small enough for a restaurant. Let anyone swap one they don't fancy.</p>
  <ul class="bh-list">
{dares}
  </ul>
</section>

{kit_box()}
<section class="wrap prose-wide">
  <h2>Choosing games people will enjoy</h2>
  <p>Ask the bride first. Some love being the centre of attention and some would hate it, so find out what she wants to leave out.</p>
  <p>Let anyone sit out a dare or a drinking game without having to explain. Games go better in teams when guests have come from different parts of the bride's life.</p>
  <p>Give the first game an early slot, before food and drinks slow everyone down.</p>
</section>

<section class="wrap">
  <h2>Bits and pieces for the party</h2>
  <div class="gifts">
{gift_cards(HEN_GIFTS)}
  </div>
</section>

{related(path)}

{faq_html}

<script>
const rows = [...document.querySelectorAll(".games tbody tr")];
const el = (id) => document.getElementById(id);
function apply() {{
  const n = Number(el("f-n").value) || 0, p = el("f-p").value, t = Number(el("f-t").value) || 999;
  let shown = 0;
  rows.forEach((r) => {{
    const d = r.dataset;
    const ok = (!n || (n >= +d.lo && n <= +d.hi)) && (!p || d.place.split(" ").includes(p)) && +d.mins <= t;
    r.hidden = !ok; if (ok) shown++;
  }});
  el("f-count").textContent = shown === 0 ? "No games fit. Try a different size or time." : shown + (shown === 1 ? " game" : " games");
}}
el("filter").addEventListener("input", apply);
el("filter").addEventListener("submit", (e) => e.preventDefault());
</script>
"""
    return page(f"{n} Hen Party Games: Rules, Players and Timings | Paper to Pearl",
                f"{n} hen party games with simple rules. Filter by group size, time and place, from Mr and Mrs and bingo to a photo scavenger hunt.",
                path, body, extra_head, crumb="Hen party games", img="hen-party-games")


def build_about():
    body = """
<section class="wrap prose">
  <h1>About Paper to Pearl</h1>
  <p>Paper to Pearl is a small site of free gift tools. It started with one question people search for all the time: which anniversary is this, and what are you supposed to give?</p>
  <h2>How we make this site</h2>
  <p>The tools and the writing on this site are made with AI. We check the anniversary materials against the traditional UK list, and where sources disagree we show the alternatives instead of choosing one without saying so. If you spot a mistake, tell us and we'll fix it.</p>
  <p>There are no made-up reviews, fake experts or invented testimonials here. The gift ideas are suggestions of the kind of thing that fits each year, linked to searches on the shops so you can compare products and prices yourself.</p>
  <h2 id="gift-ideas">How we choose gift ideas</h2>
  <p>Each gift idea is picked because it fits the anniversary material, birthstone or occasion, not because a shop paid for it. Nobody pays to be listed here. The links open a search on notonthehighstreet, Etsy or Amazon rather than one product, so you see everything that matches and can compare prices yourself.</p>
  <h2 id="photos">Photos</h2>
  <p>Product photos come from notonthehighstreet's own product listings, through its affiliate programme. The other photos are free to use under the Unsplash licence: {PHOTO_CREDITS}. The drawings of gems and anniversary materials are our own.</p>
  <h2>How the site earns money</h2>
  <p>Some links go to Amazon, notonthehighstreet and Etsy (through Rakuten Advertising). If you buy something after clicking one, we may earn a small commission. You pay the same price either way. As an Amazon Associate we earn from qualifying purchases.</p>{KIT_ABOUT}
  <h2>Contact</h2>
  <p>Email <a href="mailto:hello@papertopearl.co.uk">hello@papertopearl.co.uk</a>.</p>
</section>
"""
    body = body.replace("{PHOTO_CREDITS}", PHOTO_CREDITS)
    body = body.replace("{KIT_ABOUT}", "\n  <p>We also sell a printable party games kit, which we make ourselves with AI.</p>" if pgm.KIT["url"] else "")
    return page("About Paper to Pearl", "Who makes Paper to Pearl, how the site is made with AI, and how it earns money.", "/about", body, crumb="About")


def build_hen_bingo():
    path = "/hen-party-bingo"
    updated = data_date("tools/party_games.py")
    extra_head, faq_html = party_faq(pgm.BINGO_FAQ, "Hen party bingo card maker", path, updated)
    card("hen-party-bingo", "Free bingo cards", "Hen party bingo: free cards to print", PARTY_SVG)
    w = pgm.BINGO_WORDS
    sample = "\n".join("<tr>" + "".join(f"<td>{esc(x)}</td>" for x in w[i:i + 4]) + "</tr>" for i in range(0, 16, 4))
    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>Hen party bingo: free cards to print</h1>
      <p class="lede">Give each guest a card of things likely to happen at the hen do, then tick them off as they do. Choose how many cards you need, change the squares if you like, and print.</p>
      <a class="button button-light" href="#maker">Make my cards</a>
    </div>
  </div>
</section>

<section class="wrap" id="maker">
  <h2>Make your bingo cards</h2>
  {party_byline(updated)}
  <div class="picker">
    <span class="field"><label for="b-n">Cards</label><input type="number" id="b-n" min="1" max="40" value="8" inputmode="numeric"></span>
    <span class="field"><label for="b-t">Title</label><input type="text" id="b-t" value="Hen party bingo" maxlength="40"></span>
    <button type="button" class="button button-small" id="b-make">Shuffle new cards</button>
    <button type="button" class="button button-small" id="b-print">Print cards</button>
    <p id="b-msg" role="status">8 cards ready</p>
  </div>
  <details class="edit"><summary>Change what goes in the squares</summary>
    <label for="b-w">One idea on each line, at least 16</label>
    <textarea id="b-w" rows="14">{esc(chr(10).join(w))}</textarea>
  </details>
  <p class="muted screen-note">Here are your first two cards. All of them print, two to a page.</p>
  <div id="b-cards" class="b-cards"></div>
</section>

{kit_box()}
<section class="wrap prose-wide">
  <h2>How to play hen party bingo</h2>
  <ol class="bh-list">
    <li>Hand out a card and a pen to each guest as they arrive.</li>
    <li>Tick a square when it happens. Somebody else has to have seen it too.</li>
    <li>The first line of four across wins a small prize.</li>
    <li>The first full card wins the main prize. If nobody fills one, the most ticks wins.</li>
  </ol>
  <h2>An example card</h2>
  <div class="table-wrap"><table class="b-sample"><tbody>
{sample}
  </tbody></table></div>
  <p>For example, if the groom is mentioned over lunch, everyone with that square ticks it. Want something to play alongside it? Try our <a href="/mr-and-mrs-questions">Mr and Mrs questions</a> or pick from <a href="/hen-party-games">15 hen party games</a>.</p>
</section>

{related(path)}

{faq_html}

<script>
const $ = (id) => document.getElementById(id);
function shuffle(a) {{ const b = a.slice(); for (let i = b.length - 1; i > 0; i--) {{ const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; }} return b; }}
function make() {{
  const words = [...new Set($("b-w").value.split("\\n").map((s) => s.trim()).filter(Boolean))];
  if (words.length < 16) {{ $("b-msg").textContent = "Add " + (16 - words.length) + " more to the list"; return false; }}
  const n = Math.min(40, Math.max(1, Math.round(Number($("b-n").value)) || 1));
  $("b-n").value = n;
  $("b-cards").replaceChildren(...Array.from({{ length: n }}, () => {{
    const c = document.createElement("div"); c.className = "b-card";
    const h = document.createElement("h3"); h.textContent = $("b-t").value.trim() || "Bingo";
    const g = document.createElement("div"); g.className = "b-grid";
    g.append(...shuffle(words).slice(0, 16).map((w) => {{ const d = document.createElement("div"); d.textContent = w; return d; }}));
    const f = document.createElement("p"); f.textContent = "Tick a square when it happens. Free cards from papertopearl.co.uk";
    c.append(h, g, f); return c;
  }}));
  $("b-msg").textContent = n + (n === 1 ? " card ready" : " cards ready");
  return true;
}}
$("b-make").addEventListener("click", make);
["b-n", "b-t", "b-w"].forEach((id) => $(id).addEventListener("change", make));
$("b-print").addEventListener("click", () => {{ if ($("b-cards").children.length) window.print(); }});
make();
</script>
"""
    return page("Hen Party Bingo: Free Printable Card Maker | Paper to Pearl",
                "Make free hen party bingo cards to print. Choose how many you need, add your own ideas to the squares and shuffle a different card for each guest.",
                path, body, extra_head, crumb="Hen party bingo", img="hen-party-bingo")


KIT_PRIVACY = """  <h3>Buying the printable kit</h3>
  <p>The printable party kit is sold through Payhip, which takes the payment and sends the download on its own website. Payhip handles your payment details, and we never see your card number. We can see your email address and what you bought, so we can help if something goes wrong. Our lawful basis is contract. See the <a href="https://payhip.com/privacy" rel="noopener">Payhip privacy policy</a>.</p>
""" if pgm.KIT["url"] else ""


def build_privacy():
    email = "hello@papertopearl.co.uk"
    body = f"""
<section class="wrap prose">
  <h1>Privacy</h1>
  <p>Last updated 28 December 2026.</p>
  <p>Paper to Pearl runs this website and is the data controller for it under UK data protection law (the UK GDPR and the Data Protection Act 2018). You can reach us at <a href="mailto:{email}">{email}</a>.</p>
  <p>You don't need to give us any personal information to use the site. There are no accounts or forms, and the gift finder, birthstone finder and countdowns all run in your browser. Names and dates you add to the <a href="/calendar">calendar</a> stay in your browser too. They are never sent to us, and they disappear when you close the page.</p>

  <h2 id="data">What is collected and why</h2>
  <h3>Hosting</h3>
  <p>The site is hosted on GitHub Pages. When your browser asks for a page, GitHub receives your IP address and browser details, as any web server does, and may log them to keep the service running and secure. We can't see these logs. Our lawful basis is legitimate interests: the site can't be delivered without them. GitHub decides how long it keeps them; see the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub privacy statement</a>.</p>
  <h3>Visitor counts</h3>
  <p>We count visits with GoatCounter, so we know which pages people use. GoatCounter sets no cookies and stores nothing on your device. It works out the page, the referring site, your browser, screen size, language and rough country, then keeps only totals. When you click a link to a shop, it also counts which shop and which of our pages the click came from, in the same way, so we can see which gift ideas are useful. It doesn't store your IP address or a tracking ID; it uses them for a few hours in memory to avoid counting the same visit twice. GoatCounter's servers are in Finland and Germany. Our lawful basis is legitimate interests: knowing which tools are useful, at no real cost to your privacy. See the <a href="https://www.goatcounter.com/privacy" rel="noopener">GoatCounter privacy policy</a>.</p>
  <p id="opt-out">You can switch counting off for this browser: <button type="button" class="button button-small" id="gc-toggle">Stop counting my visits</button> <span id="gc-state" class="muted" aria-live="polite"></span></p>
  <h3>Product photos</h3>
  <p>Photos of notonthehighstreet products load from Awin's image server (images2.productserve.com). Awin receives your IP address when your browser fetches an image, in the same way GitHub does. Awin is based in Germany; see the <a href="https://www.awin.com/gb/privacy" rel="noopener">Awin privacy policy</a>.</p>
  <h3>Shop links</h3>
  <p>Links to Amazon, notonthehighstreet (through Awin) and Etsy (through Rakuten Advertising) are affiliate links. When you click one, the shop or affiliate network may set cookies on its own website to record that you came from us, so we can earn a commission. That happens on their sites, under their privacy policies and cookie settings, not on ours. We see only totals of clicks and sales, never who you are.</p>
{KIT_PRIVACY}  <h3>Emails</h3>
  <p>If you email us, we use your address and message only to reply. Our lawful basis is legitimate interests. We delete emails within 12 months of the conversation ending.</p>

  <h2 id="cookies">Cookies</h2>
  <p>This site sets no cookies and stores nothing on your device, so there is no cookie banner. The one exception is the opt-out button above: if you use it, your browser keeps a small note (skipgc) so GoatCounter knows not to count you. Press the button again to remove it.</p>

  <h2 id="sharing">Who receives data</h2>
  <p>Only the services named above: GitHub (hosting), GoatCounter (visitor totals) and Awin (product photos). GitHub is in the United States, so data it handles can leave the UK; GitHub is certified under the UK Extension to the EU-US Data Privacy Framework, which UK law accepts for these transfers. We don't sell data or share it with anyone else.</p>

  <h2 id="rights">Your rights</h2>
  <p>Under UK data protection law you can ask to see the personal data we hold about you, have it corrected or deleted, restrict or object to how we use it, and ask for a copy to take elsewhere. In practice we hold almost nothing that identifies you, but email us and we'll answer within one month. If you're unhappy with how we handle your data, you can complain to the Information Commissioner's Office at <a href="https://ico.org.uk/make-a-complaint/" rel="noopener">ico.org.uk/make-a-complaint</a>.</p>

  <h2 id="changes">Changes</h2>
  <p>If we change how the site handles data, we'll update this page and the date at the top.</p>
</section>
<script>
(function () {{
  var b = document.getElementById("gc-toggle"), st = document.getElementById("gc-state");
  function show() {{
    var off = localStorage.getItem("skipgc") === "t";
    b.textContent = off ? "Count my visits again" : "Stop counting my visits";
    st.textContent = off ? "Your visits are not being counted." : "";
  }}
  b.addEventListener("click", function () {{
    if (localStorage.getItem("skipgc") === "t") localStorage.removeItem("skipgc"); else localStorage.setItem("skipgc", "t");
    show();
  }});
  show();
}})();
</script>
"""
    return page("Privacy | Paper to Pearl", "How Paper to Pearl handles your data: no cookies, cookie-free visitor counts, your rights and how to contact us.", "/privacy", body, crumb="Privacy")


def build_404():
    body = """
<section class="wrap prose">
  <h1>That page doesn't exist</h1>
  <p>Try the <a href="/#finder">anniversary gift finder</a>, the <a href="/#list">full list by year</a> or the <a href="/birthstones">birthstone finder</a>.</p>
</section>
"""
    return page("Page not found | Paper to Pearl", "Page not found.", "/404.html", body).replace(
        '<link rel="canonical" href="https://papertopearl.co.uk/404.html">\n', ""
    ).replace('<meta name="robots" content="max-image-preview:large">', '<meta name="robots" content="noindex">'
    ).replace('<meta property="og:url" content="https://papertopearl.co.uk/404.html">\n', "")


def fmt_long(d):
    return f"{d.strftime('%A')} {d.day} {d.strftime('%B %Y')}"


def fmt_short(d):
    return f"{d.strftime('%a')} {d.day} {d.strftime('%b')}"


def build_occasion(o):
    upcoming = [o["date"](y) for y in range(TODAY.year, TODAY.year + 12)]
    upcoming = [d for d in upcoming if d >= TODAY]
    past = [o["date"](y) for y in range(TODAY.year - 3, TODAY.year + 1)]
    past = [d for d in past if d < TODAY][-2:]
    nxt = upcoming[0]
    fill = {"year": nxt.year, "date_long": fmt_long(nxt)}
    fill.update({k: fmt_long(rule(nxt.year)).rsplit(" ", 1)[0] for k, rule in o.get("dates", {}).items()})
    path = "/" + o["key"]

    if o.get("christmas_table"):
        head = '<th scope="col">Year</th><th scope="col">Christmas Eve</th><th scope="col">Christmas Day</th><th scope="col">Boxing Day</th>'
        rows = []
        for d in past + upcoming[:5]:
            eve, box = d - datetime.timedelta(days=1), d + datetime.timedelta(days=1)
            rows.append(f'<tr><th scope="row">{d.year}</th><td>{eve.strftime("%A")}</td><td>{d.strftime("%A")}</td><td>{box.strftime("%A")}</td></tr>')
        table_title = "Christmas Eve, Christmas Day and Boxing Day: which day of the week?"
        table_note = "The last two years are included for reference."
    elif o.get("columns"):
        head = '<th scope="col">Year</th>' + "".join(f'<th scope="col">{esc(h)}</th>' for h, _ in o["columns"])
        rows = []
        for d in past + upcoming[:5]:
            tds = "".join(f'<td data-label="{esc(h)}">{fmt_short(rule(d.year))}</td>' for h, rule in o["columns"])
            rows.append(f'<tr><th scope="row">{d.year}</th>{tds}</tr>')
        table_title = o["table_title"]
        table_note = "The last two years are at the top for reference."
    else:
        us_head = '<th scope="col">US and most other countries</th>' if o.get("show_us") else ""
        head = f'<th scope="col">Year</th><th scope="col">UK date</th>{us_head}'
        rows = []
        for d in past + upcoming[:5]:
            us = f"<td>{fmt_long(__import__('occasions').us_mothers_day(d.year))}</td>" if o.get("show_us") else ""
            rows.append(f'<tr><th scope="row">{d.year}</th><td>{fmt_long(d)}</td>{us}</tr>')
        table_title = f"{o['name']} dates for the next five years"
        table_note = "The last two years are at the top for reference."

    extra = "\n".join(f"<h2>{esc(h)}</h2>\n<p>{esc(t.format(**fill))}</p>" for h, t in o["extra"])
    if o.get("links_html"):
        extra += f'\n<p>{o["links_html"]}</p>'
    worked = f'\n  <p>{esc(o["worked"].format(**fill))}</p>' if o.get("worked") else ""
    if o.get("clocks_change") and o["clocks_change"](nxt.year):
        worked += f'\n  <p>{esc(o["clocks"])}</p>'
    sources_html = extra_head = ""
    if o.get("sources"):
        updated = data_date(o["data_file"])
        sources_html = "\n  " + byline(updated, o["sources"])
        extra_head = ('<script type="application/ld+json">' + json.dumps(
            {"@context": "https://schema.org", **webpage_ld(o["h1"].format(**fill), path, updated)}) + "</script>")
    note = ""
    if o.get("related_note"):
        target = "/birthstones" if o["key"] == "mothers-day" else "/#finder"
        note = f'<p class="small"><a href="{target}">{esc(o["related_note"])}</a></p>'
    guides = ""
    for i, (who, heading, kinds) in enumerate(o.get("guides", [])):
        parts = "\n".join(f'  <h3>{esc(kind)}</h3>\n  <div class="gifts">\n{gift_cards(ideas)}\n  </div>' for kind, ideas in kinds)
        intro = f'  <p>{esc(o["guide_intro"])}</p>\n' if i == 0 and o.get("guide_intro") else ""
        if o.get("guide_notes"):
            intro += f'  <p>{esc(o["guide_notes"][who])}</p>\n'
        every = [g for _, ideas in kinds for g in ideas]
        guides += f"""
<section class="wrap prose-wide guide" id="gifts-for-{who}">
  <h2>{esc(heading)}</h2>
{intro}{parts}
  {examples_html(examples(every), "g-examples-" + who)}
</section>
"""
    if guides:
        links = " and ".join(f'<a href="#gifts-for-{who}">{"gift ideas for " + who if j == 0 else "for " + who}</a>'
                             for j, (who, _, _) in enumerate(o["guides"]))
        more = (f'<a href="#gifts-for-{o["guides"][0][0]}">More {esc(o["guide_link"])}</a>.' if o.get("guide_link")
                else f"More {links}, by kind of gift.")
        note = f'<p class="small">{more}</p>\n      ' + note
    messages = ""
    if o.get("messages"):
        groups = "\n".join(f"  <h3>{esc(h)}</h3>\n  <ul class=\"bh-list\">\n" + "\n".join(f"    <li>{esc(m)}</li>" for m in lines) + "\n  </ul>"
                           for h, lines in o["messages"])
        messages = f"""
<section class="wrap prose-wide guide" id="card-messages">
  <h2>{esc(o["messages_title"])}</h2>
  <p>{esc(o["messages_intro"])}</p>
{groups}
</section>
"""
        note = f'<p class="small"><a href="#card-messages">{esc(o["messages_title"])}</a></p>\n      ' + note
    dates_json = json.dumps([d.isoformat() for d in upcoming])
    cal = art.calendar(nxt.strftime("%b"), str(nxt.day), o["accent"])
    write(f"img/occasions/{o['key']}.svg", cal)
    card(o["key"], "Free UK date and countdown", o["h1"].format(**fill), cal)

    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>{esc(o["h1"].format(**fill))}</h1>
      <p class="lede">{o["answer"].format(**fill)}</p>
    </div>
    {photo_html(o["key"])}
  </div>
</section>

<section class="wrap">
  <div class="panel countdown-panel">
    <div class="material countdown" {tint(o["accent"])}>
      <img class="material-img" src="/img/occasions/{o['key']}.svg" alt="Calendar showing {nxt.day} {nxt.strftime('%B')}" width="140" height="140">
      <p class="material-name" id="c-days">{fmt_short(nxt)}</p>
      <p id="c-label">{esc(fmt_long(nxt))}</p>
      <button type="button" class="button" id="c-cal">Add a reminder to my calendar</button>
      <p class="small muted" id="c-msg" role="status"></p>
    </div>
    <div class="ideas">
      <h2 class="h3">{esc(o["short"])} gift ideas</h2>
      <div class="gifts">
{gift_cards(o["gifts"])}
      </div>
      {examples_html(examples(o["gifts"]), "o-examples")}
      {note}
      <p class="small"><a href="/widget">Put this countdown on your own website</a></p>
    </div>
  </div>
</section>

<section class="wrap prose-wide">
  <h2>How the date is worked out</h2>
  <p>{esc(o["rule"])}</p>{worked}
  <h2>{esc(table_title)}</h2>
  <p class="muted">{table_note}</p>
  <div class="table-wrap{" dates" if o.get("columns") else ""}">
    <table>
      <thead><tr>{head}</tr></thead>
      <tbody>
{chr(10).join(rows)}
      </tbody>
    </table>
  </div>{sources_html}
  {extra}
</section>
{guides}{messages}
{related(path)}

<script>
const DATES = {dates_json};
const today = new Date(); today.setHours(0, 0, 0, 0);
const next = DATES.map((s) => {{ const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); }}).find((d) => d >= today);
if (next) {{
  const days = Math.round((next - today) / 86400000);
  document.getElementById("c-days").textContent = days === 0 ? "Today" : days + (days === 1 ? " day" : " days");
  document.getElementById("c-label").textContent = days === 0 ? "It's {esc(o['short'])} today." : "to go until " + next.toLocaleDateString("en-GB", {{ weekday: "long", day: "numeric", month: "long", year: "numeric" }});
}}
{ICS_JS}
document.getElementById("c-cal").addEventListener("click", () => {{
  if (!next) return;
  downloadIcs("{o['key']}.ics", next, {json.dumps(o['name'])}, "Gift ideas and the date for next year: {SITE}{path}", false);
  document.getElementById("c-msg").textContent = "Calendar file made. Open it to add a reminder a week before.";
}});
</script>
"""
    return page(o["title"].format(**fill) + " | Paper to Pearl", o["description"].format(**fill), path, body, extra_head,
                crumb=o["name"] if o["key"] != "christmas-countdown" else "Christmas countdown", img=o["key"])


def bh_day(d):
    return f"{d.strftime('%a')} {d.day} {d.strftime('%b')}"


def bh_where(where):
    """Where a date applies, in plain words."""
    if len(where) == 3:
        return "everywhere in the UK"
    if where == ["England and Wales", "Northern Ireland"]:
        return "England, Wales and Northern Ireland"
    return join_and(where) if len(where) > 1 else where[0]


def bh_name(title, notes, one_off):
    extra = [n.lower() for n in (notes,) if n] + (["one-off"] if one_off else [])
    return title + (f" ({', '.join(extra)})" if extra else "")


def build_bank_holidays():
    """UK bank holidays for this year and next, from the saved GOV.UK feed (tools/bank-holidays.json)."""
    data = holidays.load()
    regions = holidays.REGIONS
    names = dict(regions)
    years = [TODAY.year, TODAY.year + 1]
    # The year most people are searching for: next year from October, this year before that.
    ay = TODAY.year + 1 if TODAY.month >= 10 else TODAY.year
    ew = data["england-and-wales"]

    def in_year(key, y):
        return [e for e in data[key] if e[0].year == y]

    def upcoming(key):
        return [e for e in data[key] if e[0] >= TODAY]

    ew_ay = in_year("england-and-wales", ay)
    answer = (f"The {ay} bank holidays in England and Wales are "
              + join_and([f"{t}{' (substitute day)' if n else ''} on {fmt_long(d).rsplit(' ', 1)[0]}" for d, t, n, _ in ew_ay]) + ".")
    nxt = {k: upcoming(k)[0] for k, _ in regions}
    next_ew = f"{nxt['england-and-wales'][1]} on {fmt_long(nxt['england-and-wales'][0])}"

    # One table per year: a row per holiday name, a column per part of the UK.
    tables = []
    for y in years:
        order, cells = [], {}
        for key, _ in regions:
            for d, t, n, one in in_year(key, y):
                if t not in cells:
                    order.append((d, t))
                    cells[t] = {}
                cells[t][key] = (d, n, one)
        rows = []
        for _, t in sorted(order):
            one = any(v[2] for v in cells[t].values())
            tds = "".join(
                f'<td data-label="{n}">{bh_day(cells[t][k][0])}{" (substitute day)" if cells[t][k][1] else ""}</td>' if k in cells[t]
                else f'<td class="muted" data-label="{n}">Not a bank holiday</td>' for k, n in regions)
            rows.append(f'<tr><th scope="row" class="bh-name">{esc(bh_name(t, "", one))}</th>{tds}</tr>')
        counts = ", ".join(f"{names[k]} {len(in_year(k, y))}" for k, _ in regions)
        tables.append(f"""  <h2 id="bank-holidays-{y}">UK bank holidays {y}</h2>
  <p class="muted">Number of bank holidays in {y}: {counts}.</p>
  <div class="table-wrap">
    <table>
      <thead><tr><th scope="col">Bank holiday</th>{"".join(f'<th scope="col">{n}</th>' for _, n in regions)}</tr></thead>
      <tbody>
{chr(10).join(rows)}
      </tbody>
    </table>
  </div>""")

    # Worked example from the data: the Easter weekend in the answer year.
    gf = next(d for d, t, _, _ in ew_ay if t == "Good Friday")
    em = next(d for d, t, _, _ in ew_ay if t == "Easter Monday")
    example = (f"For example, in {ay} Good Friday is on {fmt_long(gf).rsplit(' ', 1)[0]} and Easter Monday on "
               f"{fmt_long(em).rsplit(' ', 1)[0]}, so England and Wales get a four-day weekend from {gf.day} {gf:%B} to "
               f"{em.day} {em:%B}. Scotland has Good Friday but not Easter Monday, so it gets three days.")

    subs = [(d, t) for y in years for d, t, n, _ in in_year("england-and-wales", y) if n and d >= TODAY]
    if subs:
        d, t = subs[0]
        orig = {"Christmas Day": (12, 25), "Boxing Day": (12, 26), "New Year's Day": (1, 1)}.get(t)
        orig = datetime.date(d.year, *orig) if orig else None
        sub_example = (f"{t} {d.year} falls on a {orig:%A}, so the bank holiday is on {fmt_long(d).rsplit(' ', 1)[0]}."
                       if orig else f"In {d.year} the {t} bank holiday is a substitute day, on {fmt_long(d).rsplit(' ', 1)[0]}.")
    else:
        sub_example = ""
    how = "\n".join(f"  <p>{esc(p.format(sub_example=sub_example)).strip()}</p>" for p in holidays.HOW)

    # Long weekends in the answer year, merged where the parts of the UK share them.
    lw = collections.OrderedDict()
    for key, _ in regions:
        for a, b, hols in holidays.long_weekends(data[key], ay):
            lw.setdefault((a, b, tuple(hols)), []).append(names[key])
    lw_items = []
    for (a, b, hols), where in sorted(lw.items()):
        n = (b - a).days + 1
        where_txt = bh_where(where)
        lw_items.append(f"<li><strong>{a:%A} {a.day} {a:%B} to {b:%A} {b.day} {b:%B}</strong>: {n} days, "
                        f"{esc(join_and(list(dict.fromkeys(hols))) if len(set(hols)) > 1 else hols[0])} ({where_txt})</li>")

    one_offs = collections.OrderedDict()
    for key, _ in regions:
        for d, t, _, one in data[key]:
            if one:
                one_offs.setdefault((d, t), []).append(names[key])
    oo_items = "\n".join(
        f"<li>{esc(t)}: {fmt_long(d)} ({bh_where(w)})</li>"
        for (d, t), w in one_offs.items())

    fill = {"ay": ay, "next_ew": next_ew,
            "n_ew": len(in_year("england-and-wales", ay)), "n_sc": len(in_year("scotland", ay)),
            "n_ni": len(in_year("northern-ireland", ay))}
    faq = [(q.format(**fill), a.format(**fill)) for q, a in holidays.FAQ]
    faq_html = "\n".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)
    updated = data_date("tools/bank-holidays.json", "tools/holidays.py")
    ld = {"@context": "https://schema.org", "@graph": [
        webpage_ld(f"UK bank holidays {years[0]} and {years[1]}", "/bank-holidays", updated),
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    extra_head = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"

    for key, _ in regions:
        d = nxt[key][0]
        write(f"img/occasions/bank-holidays-{key}.svg", art.calendar(d.strftime("%b"), str(d.day), holidays.ACCENT))
    card("bank-holidays", "Free UK dates", f"UK bank holidays {years[0]} and {years[1]}", art.bunting())

    js_data = {k: [{"d": d.isoformat(), "t": t, "n": n} for d, t, n, _ in upcoming(k)] for k, _ in regions}
    buttons = "\n".join(
        f'<button type="button" class="year region" data-r="{k}" aria-pressed="{"true" if i == 0 else "false"}">{n}</button>'
        for i, (k, n) in enumerate(regions))
    first = nxt["england-and-wales"]
    soon = "\n".join(f"<li><strong>{esc(t)}</strong>{' (substitute day)' if n else ''}: {fmt_long(d)}</li>"
                     for d, t, n, _ in upcoming("england-and-wales")[:6])

    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>UK bank holidays {years[0]} and {years[1]}</h1>
      <p class="lede">{esc(answer)} Scotland and Northern Ireland have their own lists, shown below. The next bank holiday in England and Wales is {esc(next_ew)}.</p>
    </div>
    {photo_html("bank-holidays")}
  </div>
</section>

<section class="wrap">
  <div class="panel">
    <h2>Countdown to the next bank holiday</h2>
    <p class="muted">Choose where you are.</p>
    <div class="years" role="group" aria-label="Part of the UK">
{buttons}
    </div>
    <div class="countdown-panel">
      <div class="material countdown" {tint(holidays.ACCENT)}>
        <img class="material-img" id="c-img" src="/img/occasions/bank-holidays-england-and-wales.svg" alt="Calendar showing {first[0].day} {first[0]:%B}" width="140" height="140">
        <p class="material-name" id="c-days">{bh_day(first[0])}</p>
        <p id="c-label">{esc(first[1])}, {esc(fmt_long(first[0]))}</p>
        <button type="button" class="button" id="c-cal">Add it to my calendar</button>
        <p class="small muted" id="c-msg" role="status"></p>
      </div>
      <div class="ideas">
        <h3 id="c-soon-title">Coming up in England and Wales</h3>
        <ul class="bh-list" id="c-soon">
{soon}
        </ul>
      </div>
    </div>
  </div>
</section>

<section id="list" class="wrap prose-wide">
{chr(10).join(tables)}
  <p>{esc(example)}</p>
  <p>To see these dates month by month, or print them, use our <a href="/calendar">UK calendar</a>.</p>
  {byline(updated, holidays.SOURCES)}
</section>

<section class="wrap prose-wide">
  <h2>How bank holidays differ across the UK</h2>
{how}
  <h2>Long weekends in {ay}</h2>
  <ul class="bh-list">
{chr(10).join(lw_items)}
  </ul>
  <h2>One-off bank holidays</h2>
  <p>{esc(holidays.ONE_OFF_INTRO)}</p>
  <ul class="bh-list">
{oo_items}
  </ul>
</section>

<section class="wrap">
  <div class="ideas">
    <h2>Easter and long weekend gift ideas</h2>
    <p class="muted">{esc(holidays.GIFTS_INTRO)}</p>
    <div class="gifts">
{gift_cards(holidays.GIFTS)}
    </div>
    {examples_html(examples(holidays.GIFTS), "o-examples")}
  </div>
</section>

{related("/bank-holidays")}

<section class="wrap faq">
  <h2>Common questions</h2>
{faq_html}
</section>

<script>
const BH = {json.dumps(js_data)};
const NAMES = {json.dumps(names)};
const $ = (id) => document.getElementById(id);
const today = new Date(); today.setHours(0, 0, 0, 0);
const toDate = (s) => {{ const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); }};
const long = (d) => d.toLocaleDateString("en-GB", {{ weekday: "long", day: "numeric", month: "long", year: "numeric" }}).replace(",", "");
let current = null;
function show(r) {{
  const list = (BH[r] || []).map((e) => ({{ ...e, date: toDate(e.d) }})).filter((e) => e.date >= today);
  if (!list.length) return;
  current = list[0];
  const days = Math.round((current.date - today) / 86400000);
  $("c-days").textContent = days === 0 ? "Today" : days + (days === 1 ? " day" : " days");
  $("c-label").textContent = (days === 0 ? "It's " + current.t + " today" : "until " + current.t + ", " + long(current.date)) + (current.n ? " (substitute day)" : "") + ".";
  $("c-img").src = "/img/occasions/bank-holidays-" + r + ".svg";
  $("c-img").alt = "Calendar showing the next bank holiday";
  $("c-soon-title").textContent = "Coming up in " + NAMES[r];
  $("c-soon").replaceChildren(...list.slice(0, 6).map((e) => {{
    const li = document.createElement("li");
    const b = document.createElement("strong"); b.textContent = e.t;
    li.append(b, document.createTextNode((e.n ? " (substitute day)" : "") + ": " + long(e.date)));
    return li;
  }}));
  document.querySelectorAll(".region").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.r === r)));
  $("c-msg").textContent = "";
}}
document.querySelectorAll(".region").forEach((b) => b.addEventListener("click", () => {{
  show(b.dataset.r);
  history.replaceState(null, "", "#" + b.dataset.r);
}}));
const fromHash = location.hash.slice(1);
show(BH[fromHash] ? fromHash : "england-and-wales");
{ICS_JS}
$("c-cal").addEventListener("click", () => {{
  if (!current) return;
  downloadIcs("bank-holiday.ics", current.date, current.t + " (bank holiday)", "UK bank holidays: {SITE}/bank-holidays", false);
  $("c-msg").textContent = "Calendar file made. Open it to add the day with a reminder a week before.";
}});
</script>
"""
    return page(f"Bank Holidays {years[0]} and {years[1]} UK: Every Date | Paper to Pearl",
                f"Every UK bank holiday for {years[0]} and {years[1]} in England and Wales, Scotland and Northern Ireland, "
                f"from the GOV.UK list, with a countdown to the next one and long weekends.",
                "/bank-holidays", body, extra_head, crumb="Bank holidays", img="bank-holidays")


def calendar_years():
    """The year most people want first (next year from October, this year before that), then the other one."""
    this, nxt = TODAY.year, TODAY.year + 1
    return [nxt, this] if TODAY.month >= 10 else [this, nxt]


def calendar_month(year, month, dates):
    """One month as a small table with its marked days listed underneath."""
    mine = [x for x in dates if x[0].month == month]
    kinds = {}
    for d, kind, _ in mine:
        kinds.setdefault(d.day, kind)  # dates are sorted with bank holidays first
    rows = "".join(
        "<tr>" + "".join("<td></td>" if n == 0 else f'<td class="{kinds[n]}">{n}</td>' if n in kinds else f"<td>{n}</td>" for n in week) + "</tr>"
        for week in calendar.Calendar().monthdayscalendar(year, month))
    head = "".join(f'<th scope="col"><abbr title="{w}">{w[0]}</abbr></th>' for w in yc.WEEKDAYS)
    items = "".join(f'<li data-n="{d.day}"><b>{d:%a} {d.day}</b> {esc(label)}</li>' for d, _, label in mine)
    return (f'<div class="cal-m"><table class="cal" data-ym="{year}-{month}"><caption>{yc.MONTH_NAMES[month - 1]} {year}</caption>'
            f'<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table><ul class="cal-key">{items}</ul></div>')


def text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()


def pdf_hashes():
    """What each calendar PDF was last drawn from (tools/calendar-pdfs.json)."""
    try:
        with open(os.path.join(ROOT, "tools", "calendar-pdfs.json")) as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return {}


def calendar_printables():
    """Two landscape A4 PDFs a year: the whole year on one page, and a page a month with room to write.

    A third year is drawn ahead, because the daily GitHub job that turns the year over cannot draw PDFs."""
    fonts = """@font-face{font-family:"Source Serif 4";src:url(FONTS/source-serif-4-latin-600-normal.woff2)}
@font-face{font-family:"Public Sans";src:url(FONTS/public-sans-latin-400-normal.woff2)}
@font-face{font-family:"Public Sans";font-weight:600;src:url(FONTS/public-sans-latin-600-normal.woff2)}
*{box-sizing:border-box;-webkit-print-color-adjust:exact}body{font-family:"Public Sans",sans-serif;color:#1F2A44;margin:0}
h1{font:600 20pt/1 "Source Serif 4",serif;margin:0}table{width:100%;border-collapse:collapse;table-layout:fixed}abbr{text-decoration:none}
.foot{font-size:7.5pt;color:#4A5468;margin:0}ul{list-style:none;margin:0;padding:0}"""
    small = """.top{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:9pt}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:11pt 20pt}caption{font:600 12pt "Source Serif 4",serif;text-align:left;padding-bottom:2pt}
th,td{font-size:8.5pt;text-align:center;padding:2.2pt 0}th{color:#4A5468}.bh{background:#5B2D6B;color:#fff;font-weight:600}
.part{box-shadow:inset 0 0 0 1.2pt #5B2D6B;font-weight:600}.day{background:#E9DDEE;font-weight:600}.cal-key{margin-top:3pt;font-size:6.8pt;line-height:1.3}"""
    big = """section{height:188mm;break-after:page;display:flex;flex-direction:column}section:last-child{break-after:auto}h1{font-size:26pt;margin-bottom:8pt}
table{width:calc(100% - 2pt)}th{font-size:9pt;text-align:left;padding:3pt 5pt;height:18pt}td{border:.75pt solid #8d8498;vertical-align:top;padding:4pt 5pt;font-size:12pt}
td.off{border-color:#E6E1D8}td span{display:block;font-size:7.5pt;line-height:1.25;margin-top:2pt}.bh{background:#E9DDEE}.part,.day{background:#F6F1F8}.foot{margin-top:5pt}"""
    out = {}
    for y in range(TODAY.year, TODAY.year + 3):
        dates = yc.key_dates(y, bh_where)
        months = "".join(calendar_month(y, m, dates) for m in range(1, 13))
        out[f"{y}-calendar-uk"] = (
            f"<!doctype html><html><head><meta charset=utf-8><title>{y} UK calendar</title><style>{fonts}{small}</style></head><body>"
            f'<div class="top"><h1>{y} UK calendar</h1><p class="foot">Solid: UK bank holiday. Outlined: bank holiday in part of the UK. Tinted: other dates. papertopearl.co.uk/calendar</p></div>'
            f'<div class="grid">{months}</div></body></html>')
        pages = []
        for m in range(1, 13):
            by_day = collections.defaultdict(list)
            for d, kind, label in dates:
                if d.month == m:
                    by_day[d.day].append((kind, label))
            weeks = calendar.Calendar().monthdayscalendar(y, m)
            rows = "".join(f'<tr style="height:{164 / len(weeks):.1f}mm">' + "".join(
                '<td class="off"></td>' if n == 0 else
                f'<td class="{by_day[n][0][0] if n in by_day else ""}">{n}{"".join(f"<span>{esc(t)}</span>" for _, t in by_day.get(n, []))}</td>'
                for n in week) + "</tr>" for week in weeks)
            head = "".join(f"<th>{w}</th>" for w in yc.WEEKDAYS)
            pages.append(f"<section><h1>{yc.MONTH_NAMES[m - 1]} {y}</h1><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>"
                         f'<p class="foot">papertopearl.co.uk/calendar</p></section>')
        out[f"{y}-calendar-uk-monthly"] = (
            f"<!doctype html><html><head><meta charset=utf-8><title>{y} UK calendar, month by month</title><style>{fonts}{big}</style></head>"
            f'<body>{"".join(pages)}</body></html>')
    return out


def build_calendar():
    """UK calendar for this year and next, with a tool that adds the visitor's own dates in the browser."""
    path = "/calendar"
    years = calendar_years()
    lead = years[0]
    dates = {y: yc.key_dates(y, bh_where) for y in years}
    regions = holidays.REGIONS
    bh_count = sum(1 for d, *_ in holidays.load()["england-and-wales"] if d.year == lead)
    occ = {o["key"]: o["date"](lead) for o in OCCASIONS}
    leap = calendar.isleap(lead)
    next_leap = next(y for y in range(lead + 1, lead + 9) if calendar.isleap(y))

    def dm(d):
        return f"{d.day} {d:%B}"

    sections = []
    for y in years:
        work = yc.working_days(y)
        rows = "\n".join(
            f'<tr><th scope="row" class="bh-name">{yc.MONTH_NAMES[m - 1]}</th><td>{datetime.date(y, m, 1):%a}</td>'
            + "".join(f"<td>{work[k][m - 1]}</td>" for k, _ in regions) + "</tr>" for m in range(1, 13))
        rows += ('\n<tr><th scope="row" class="bh-name">Whole year</th><td>' + f"{datetime.date(y, 1, 1):%a}" + "</td>"
                 + "".join(f"<td><strong>{sum(work[k])}</strong></td>" for k, _ in regions) + "</tr>")
        pdfs = [(n, t) for n, t in ((f"{y}-calendar-uk", f"{y} on one page (PDF)"), (f"{y}-calendar-uk-monthly", f"{y}, a page a month (PDF)"))
                if os.path.exists(os.path.join(ROOT, "printables", n + ".pdf"))]
        pdf_links = " ".join(f'<a href="/printables/{n}.pdf">{t}</a>' for n, t in pdfs)
        months = "\n".join(calendar_month(y, m, dates[y]) for m in range(1, 13))
        sections.append(f"""  <div class="cal-year" id="y{y}">
    <h2>{y} calendar</h2>
    <p class="cal-pdf">{pdf_links}</p>
    <div class="cal-grid">
{months}
    </div>
    <div class="cal-work">
      <h3>Working days in {y}</h3>
      <p class="muted">Monday to Friday, without bank holidays.</p>
      <div class="table-wrap dates"><table>
        <thead><tr><th scope="col">Month</th><th scope="col">Starts on</th>{"".join(f'<th scope="col">{n}</th>' for _, n in regions)}</tr></thead>
        <tbody>
{rows}
        </tbody>
      </table></div>
    </div>
  </div>""")
    buttons = "\n".join(f'<button type="button" class="year cal-pick" data-y="{y}" aria-pressed="{"true" if y == lead else "false"}">{y}</button>'
                        for y in sorted(years))

    materials = {y[0]: y[1] for y in YEARS}
    bday, wed = datetime.date(lead, 3, 14), datetime.date(lead, 6, 12)
    example = (f"For example, add Sam, born on 14 March {lead - 40}, and the {lead} calendar shows Sam's 40th birthday on {bday:%A} 14 March. "
               f"Add a couple who married on 12 June {lead - 25} and it shows their 25th anniversary, {materials[25].lower()}, on {wed:%A} 12 June.")
    fill = {"year": lead, "bst_start": fmt_long(yc.last_sunday_in_march(lead)).rsplit(" ", 1)[0],
            "bst_end": fmt_long(yc.last_sunday_in_october(lead)).rsplit(" ", 1)[0],
            "leap": (f"Yes. {lead} has 366 days, and 29 February is a {datetime.date(lead, 2, 29):%A}." if leap else
                     f"No. {lead} has 365 days, so February has 28. The next leap year is {next_leap}.")}
    updated = data_date("tools/year_calendar.py", "tools/bank-holidays.json")
    extra_head, faq_html = party_faq([(q.format(**fill), a.format(**fill)) for q, a in yc.FAQ], f"{lead} UK calendar", path, updated)
    extra_head += "\n<style>@page { size: A4 landscape; margin: 9mm; }</style>"
    card("calendar", "Free UK calendar", f"{lead} UK calendar with bank holidays", art.year_planner())

    month_opts = "".join(f'<option value="{i}">{m}</option>' for i, m in enumerate(yc.MONTH_NAMES, 1))
    day_opts = "".join(f"<option>{i}</option>" for i in range(1, 32))
    js_uk = [{"d": d.isoformat(), "t": t} for y in sorted(years) for d, _, t in dates[y]]
    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>{lead} calendar for the UK</h1>
      <p class="lede">1 January {lead} is a {datetime.date(lead, 1, 1):%A} and the year has {366 if leap else 365} days. Mother's Day is {dm(occ["mothers-day"])}, Easter Sunday is {dm(occ["easter"])} and Christmas Day is a {occ["christmas-countdown"]:%A}. England and Wales have {bh_count} bank holidays.</p>
      <a class="button button-light" href="#add">Add your own dates</a>
    </div>
  </div>
</section>

<section class="wrap" id="calendar">
  <div class="cal-bar">
    <div class="years" role="group" aria-label="Year">
{buttons}
    </div>
    <ul class="cal-legend">
      <li><span class="bh">1</span> UK bank holiday</li>
      <li><span class="part">1</span> Bank holiday in part of the UK</li>
      <li><span class="day">1</span> Other UK date</li>
      <li id="my-legend" hidden><span class="mine">1</span> Your dates</li>
    </ul>
  </div>
{chr(10).join(sections)}
  {byline(updated, yc.SOURCES)}
</section>

<section class="wrap" id="add">
  <div class="panel">
    <h2>Add your birthdays and anniversaries</h2>
    <p class="muted">They appear on the calendar above. You can print it, or download one file that puts every date in your phone or computer calendar with a reminder. Nothing you type leaves your browser.</p>
    <form id="a-form" class="cal-form" autocomplete="off">
      <span class="cf"><label for="a-kind">Type</label><select id="a-kind"><option value="b">Birthday</option><option value="a">Wedding anniversary</option><option value="o">Something else</option></select></span>
      <span class="cf cf-wide"><label for="a-name" id="a-name-l">Whose birthday?</label><input type="text" id="a-name" maxlength="60" required></span>
      <span class="cf cf-half"><label for="a-day">Day</label><select id="a-day">{day_opts}</select></span>
      <span class="cf cf-half"><label for="a-month">Month</label><select id="a-month">{month_opts}</select></span>
      <span class="cf"><label for="a-year" id="a-year-l">Year of birth (optional)</label><input type="text" id="a-year" inputmode="numeric" maxlength="4"></span>
      <button type="submit" class="button">Add date</button>
    </form>
    <p id="a-msg" role="status"></p>
    <div id="mine" hidden>
      <h3>Your dates</h3>
      <ul id="a-list" class="cal-mine"></ul>
      <div class="cal-out">
        <span class="cf"><label for="a-when">Remind me</label><select id="a-when"><option value="PT9H">On the day</option><option value="-PT15H">The day before</option><option value="-P6DT15H" selected>A week before</option><option value="-P13DT15H">Two weeks before</option></select></span>
        <label class="cal-check"><input type="checkbox" id="a-uk"> Include bank holidays and other UK dates</label>
        <button type="button" class="button" id="a-ics">Download calendar file</button>
        <button type="button" class="button" id="a-print">Print my calendar</button>
      </div>
    </div>
  </div>
</section>

<section class="wrap prose-wide">
  <h2>How to use the calendar file</h2>
  <p>The file ends in .ics, a format that most calendar apps can read. Apple Calendar and Outlook open it directly. For Google Calendar, use a computer: open Settings, choose Import and export, then pick the file.</p>
  <p>Once it's in, open one of the dates and check the reminder. Some apps use their own reminder settings for imported dates.</p>
  <p>{esc(example)} Leave the year out if you don't know it.</p>
  <p>If you only need the days off, the <a href="/bank-holidays">bank holidays page</a> lists them for each part of the UK, with long weekends. For gifts, see the <a href="/">anniversary gift finder</a>, <a href="/birthstones">birthstones</a> and <a href="/birth-flowers">birth flowers</a>.</p>
</section>

<section class="wrap">
  <div class="ideas">
    <h2>Calendars, planners and cards to buy</h2>
    <div class="gifts">
{gift_cards(yc.GIFTS)}
    </div>
    {examples_html(examples(yc.GIFTS), "o-examples")}
  </div>
</section>

{related(path)}

{faq_html}

<script>
const UK = {json.dumps(js_uk)};
const MATERIALS = {json.dumps(materials)};
{CALENDAR_JS}
</script>
"""
    return page(f"{lead} Calendar UK: Bank Holidays and Free PDF | Paper to Pearl",
                f"{lead} UK calendar with bank holidays, Easter, Mother's Day and clock changes. Print a free PDF, or add your birthdays and anniversaries with reminders.",
                path, body, extra_head, crumb="UK calendar", img="calendar")


# Everything here runs in the browser. Typed names only ever go into text nodes and the visitor's own file,
# and never into a shop link, because shop link text is counted by GoatCounter.
CALENDAR_JS = r"""const $ = (id) => document.getElementById(id);
const MONTHS = [...$("a-month").options].map((o) => o.text);
const pad = (n) => String(n).padStart(2, "0");
const isLeap = (y) => new Date(y, 1, 29).getMonth() === 1;
const today = new Date(); today.setHours(0, 0, 0, 0);
let mine = [];

function ordinal(n) {
  const r = n % 100;
  return n + (r > 10 && r < 14 ? "th" : { 1: "st", 2: "nd", 3: "rd" }[n % 10] || "th");
}
// "Sam" and "Sam's birthday" both become "Sam's".
function owner(name) {
  const n = name.replace(/\s*(birthday|(wedding )?anniversary)$/i, "").trim() || name;
  if (/^(my|our)$/i.test(n) || /['\u2019]s?$/.test(n)) return n;
  return n + "'s";
}
// The date in a given year. A 29 February date falls on the 28th when there is no 29th.
function dateIn(e, y) { return new Date(y, e.m - 1, e.m === 2 && e.d === 29 && !isLeap(y) ? 28 : e.d); }
function nextDate(e) { const d = dateIn(e, today.getFullYear()); return d >= today ? d : dateIn(e, today.getFullYear() + 1); }
function plainTitle(e) { return e.k === "o" ? e.name : owner(e.name) + (e.k === "b" ? " birthday" : " anniversary"); }
function titleIn(e, y) {
  const n = e.y ? y - e.y : 0;
  if (e.k === "o" || n < 1) return plainTitle(e);
  const gift = e.k === "a" && MATERIALS[n] ? " (" + MATERIALS[n].toLowerCase() + ")" : "";
  return owner(e.name) + " " + ordinal(n) + (e.k === "b" ? " birthday" : " anniversary") + gift;
}
const shortDay = (d) => d.toLocaleDateString("en-GB", { weekday: "short" }).slice(0, 3) + " " + d.getDate();

function link(href, text) { const a = document.createElement("a"); a.href = href; a.textContent = text; return a; }

function draw() {
  document.querySelectorAll(".cal-key .mine").forEach((li) => li.remove());
  document.querySelectorAll(".cal td.mine").forEach((td) => td.classList.remove("mine"));
  document.querySelectorAll(".cal").forEach((table) => {
    const [y, m] = table.dataset.ym.split("-").map(Number);
    const days = [...table.querySelectorAll("td")].filter((td) => td.textContent);
    const key = table.nextElementSibling;
    mine.filter((e) => e.m === m && !(e.y && e.y > y)).forEach((e) => {
      const d = dateIn(e, y);
      days[d.getDate() - 1].classList.add("mine");
      const li = document.createElement("li"); li.className = "mine"; li.dataset.n = d.getDate();
      const b = document.createElement("b"); b.textContent = shortDay(d);
      li.append(b, " " + titleIn(e, y));
      key.insertBefore(li, [...key.children].find((x) => Number(x.dataset.n) > d.getDate()) || null);
    });
  });
  $("a-list").replaceChildren(...mine.slice().sort((a, b) => nextDate(a) - nextDate(b)).map((e) => {
    const li = document.createElement("li"), text = document.createElement("span"), b = document.createElement("strong");
    const d = nextDate(e), n = e.y ? d.getFullYear() - e.y : 0;
    b.textContent = titleIn(e, d.getFullYear());
    text.append(b, ": " + d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" }).replace(",", "") + ". ");
    if (e.k === "b") text.append(link("/birthstones#" + MONTHS[e.m - 1].toLowerCase(), MONTHS[e.m - 1] + " birthstone and gifts"));
    if (e.k === "a") text.append(MATERIALS[n] ? link("/#year-" + n, MATERIALS[n] + " gift ideas") : link("/", "Anniversary gifts by year"));
    const x = document.createElement("button"); x.type = "button"; x.className = "link-button"; x.textContent = "Remove";
    x.setAttribute("aria-label", "Remove " + plainTitle(e));
    x.addEventListener("click", () => {
      mine = mine.filter((o) => o !== e); draw();
      $("a-msg").textContent = plainTitle(e) + " removed."; $("a-name").focus();
    });
    li.append(text, x); return li;
  }));
  $("mine").hidden = $("my-legend").hidden = mine.length === 0;
}

$("a-kind").addEventListener("change", () => {
  const k = $("a-kind").value;
  $("a-name-l").textContent = { b: "Whose birthday?", a: "Whose anniversary?", o: "What is it?" }[k];
  $("a-year-l").textContent = { b: "Year of birth (optional)", a: "Year married (optional)", o: "Year it began (optional)" }[k];
});

$("a-form").addEventListener("submit", (ev) => {
  ev.preventDefault();
  const e = { k: $("a-kind").value, name: $("a-name").value.replace(/\s+/g, " ").trim(), d: Number($("a-day").value), m: Number($("a-month").value), y: 0 };
  const say = (t, id) => { $("a-msg").textContent = t; if (id) $(id).focus(); };
  if (!e.name) return say("Add a name first.", "a-name");
  if (e.d > new Date(2024, e.m, 0).getDate()) return say(MONTHS[e.m - 1] + " doesn't have " + e.d + " days.", "a-day");
  const ys = $("a-year").value.trim();
  if (ys) {
    e.y = Number(ys);
    if (!/^\d{4}$/.test(ys) || e.y < 1850 || new Date(e.y, e.m - 1, e.d) > today) return say("Check the year. It needs four digits, and the date can't be in the future.", "a-year");
    if (e.m === 2 && e.d === 29 && !isLeap(e.y)) return say(e.y + " wasn't a leap year, so it had no 29 February.", "a-year");
  }
  if (mine.some((o) => o.k === e.k && o.d === e.d && o.m === e.m && o.name.toLowerCase() === e.name.toLowerCase())) return say("That date is already on your calendar.", "a-name");
  mine.push(e); draw();
  $("a-name").value = ""; $("a-year").value = "";
  say(plainTitle(e) + " added." + (e.m === 2 && e.d === 29 ? " It shows on 28 February in years without a 29th." : "") + " Add another, or use the buttons below.", "a-name");
});

function showYear(y) {
  document.querySelectorAll(".cal-year").forEach((s) => { s.hidden = s.id !== "y" + y; });
  document.querySelectorAll(".cal-pick").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.y === String(y))));
}
document.querySelectorAll(".cal-pick").forEach((b) => b.addEventListener("click", () => {
  showYear(b.dataset.y); history.replaceState(null, "", "#y" + b.dataset.y);
}));
const asked = location.hash.match(/^#y(\d{4})$/);
showYear(asked && $("y" + asked[1]) ? asked[1] : document.querySelector(".cal-year").id.slice(1));

// Calendar files need commas and similar characters escaped, and lines of 75 bytes or fewer.
const icsText = (s) => s.replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\n/g, "\\n");
function fold(line) {
  const size = (s) => new TextEncoder().encode(s).length;
  let out = "", cur = "";
  for (const ch of line) {
    if (size(cur + ch) > 74) { out += cur + "\r\n "; cur = ""; }
    cur += ch;
  }
  return out + cur;
}
// The same date always gets the same id, so importing the file twice shouldn't add it twice.
function uid(s) { let h = 5381; for (const ch of s) h = (h * 33 ^ ch.codePointAt(0)) >>> 0; return h.toString(36); }
function makeIcs() {
  const day = (d) => d.getFullYear() + pad(d.getMonth() + 1) + pad(d.getDate());
  const stamp = new Date().toISOString().replace(/[-:]|\.\d+/g, "");
  const lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Paper to Pearl//UK calendar//EN", "CALSCALE:GREGORIAN"];
  const add = (id, d, title, desc, rule, alarm) => {
    const end = new Date(d); end.setDate(end.getDate() + 1);
    lines.push("BEGIN:VEVENT", "UID:" + id + "@papertopearl.co.uk", "DTSTAMP:" + stamp, "DTSTART;VALUE=DATE:" + day(d),
      "DTEND;VALUE=DATE:" + day(end), "SUMMARY:" + icsText(title), "TRANSP:TRANSPARENT");
    if (desc) lines.push("DESCRIPTION:" + icsText(desc));
    if (rule) lines.push("RRULE:" + rule);
    if (alarm) lines.push("BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + icsText(title), "TRIGGER:" + alarm, "END:VALARM");
    lines.push("END:VEVENT");
  };
  mine.forEach((e) => {
    const desc = [e.y ? { b: "Born in ", a: "Married in ", o: "Since " }[e.k] + e.y + "." : "",
      e.k === "a" ? "Gifts by year: https://papertopearl.co.uk/" : e.k === "b" ? "Birthstone and gifts: https://papertopearl.co.uk/birthstones" : ""].filter(Boolean).join(" ");
    const rule = e.m === 2 && e.d === 29 ? "FREQ=YEARLY;BYMONTH=2;BYMONTHDAY=-1" : "FREQ=YEARLY";
    add("my-" + uid([e.k, e.name.toLowerCase(), e.d, e.m].join("|")), nextDate(e), plainTitle(e), desc, rule, $("a-when").value);
  });
  if ($("a-uk").checked) UK.forEach((x) => {
    const [y, m, d] = x.d.split("-").map(Number), date = new Date(y, m - 1, d);
    if (date >= today) add("uk-" + uid(x.d + x.t), date, x.t, "", "", "");
  });
  lines.push("END:VCALENDAR");
  return lines.map(fold).join("\r\n") + "\r\n";
}
$("a-ics").addEventListener("click", () => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([makeIcs()], { type: "text/calendar" })); a.download = "my-dates.ics";
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  $("a-msg").textContent = "Calendar file made. Open it, or import it into your calendar app.";
});
$("a-print").addEventListener("click", () => window.print());"""


def bar_chart(rows, unit, label, top=None):
    """Horizontal bars as an SVG narrow enough to stay readable on a phone. rows: [(name, value, tooltip)]."""
    top = top or max(v for _, v, _ in rows)
    step, w = 38, 350
    h = step * len(rows)
    bars = []
    for i, (name, v, tip) in enumerate(rows):
        y, length = i * step, round((w - 2) * v / top, 1)
        bar = f'<path d="M0 {y + 21} h{length - 4:.1f} q4 0 4 4 v2 q0 4 -4 4 h-{length - 4:.1f} z" fill="#5B2D6B"/>' if length > 4 else ""
        bars.append(f'<g><title>{esc(tip)}</title><rect x="0" y="{y}" width="{w}" height="{step}" fill="transparent"/>'
                    f'<text x="0" y="{y + 15}">{esc(name)}</text><text class="v" x="{w}" y="{y + 15}" text-anchor="end">{v:,}{unit}</text>'
                    f'<rect x="0" y="{y + 21}" width="{w}" height="10" rx="4" fill="#EFEAF2"/>{bar}</g>')
    return (f'<svg class="bars" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'
            + "".join(bars) + "</svg>")


def build_mothers_day_searches():
    """Semrush estimates of UK Mother's Day searches, from tools/mothers_day_searches.csv."""
    path = "/mothers-day-searches"
    rows = mds.load()
    by = {r["term"]: r for r in rows}
    updated = data_date("tools/mothers_day_searches.py", "tools/mothers_day_searches.csv")
    taken = fmt_day(mds.TAKEN)
    mday = next(o for o in OCCASIONS if o["key"] == "mothers-day")["date"]
    then, following = mday(mds.YEAR), mday(mds.YEAR + 1)
    vol = lambda t: f'{by[t]["volume"]:,}'
    card("mothers-day-searches", "UK search data", "What the UK searches for before Mother's Day", art.search_bars())

    kinds = sorted(((n, by[t]["volume"]) for t, n in mds.KINDS.items()), key=lambda x: (-x[1], x[0]))
    early = sorted(((n, by[t]["before"]) for t, n in mds.EARLY.items()), key=lambda x: (-x[1], x[0]))
    chart1 = bar_chart([(n, v, f"{n}: {v:,} searches in an average month") for n, v in kinds], "",
                       "Average monthly UK searches by kind of present: " + ", ".join(f"{n} {v:,}" for n, v in kinds))
    chart2 = bar_chart([(n, v, f"{n}: {v}% of the year's searches came before March") for n, v in early], "%",
                       "Share of the year's searches made before March: " + ", ".join(f"{n} {v}%" for n, v in early), top=100)
    trs = "\n".join(f'<tr><th scope="row" class="bh-name">{esc(r["term"])}</th><td>{r["volume"]:,}</td><td>{r["before"]}%</td>'
                    f'<td>{r["march"]}%</td><td>{r["after"]}%</td></tr>' for r in rows)

    csv_rows = ["search,average_monthly_searches_uk," + ",".join("interest_" + m.lower().replace(" ", "_") for m in mds.MONTHS)
                + ",share_nov_to_feb_percent,share_march_percent,share_apr_to_oct_percent"]
    csv_rows += [",".join([r["term"], str(r["volume"]), *(f"{m:.2f}" for m in r["months"]), str(r["before"]), str(r["march"]), str(r["after"])])
                 for r in rows]
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    write("data/mothers-day-searches.csv", "\n".join(csv_rows) + "\n")

    ld = {"@context": "https://schema.org", "@graph": [
        webpage_ld("What the UK searches for before Mother's Day", path, updated),
        {"@type": "Dataset", "name": f"UK Mother's Day searches, {mds.MONTHS[0]} to {mds.MONTHS[-1]}",
         "description": f"Semrush estimates of average monthly UK Google searches for {len(rows)} Mother's Day terms, with the share made before, during and after March {mds.YEAR}.",
         "url": SITE + path, "creator": {"@type": "Organization", "name": "Paper to Pearl", "url": SITE + "/"},
         "isBasedOn": "https://www.semrush.com/", "spatialCoverage": "United Kingdom",
         "temporalCoverage": "2025-11/2026-10", "dateModified": mds.TAKEN.isoformat(),
         "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + "/data/mothers-day-searches.csv"}]}]}
    extra_head = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"

    tea, first, flowers, msgs = (by[t] for t in ("mothers day afternoon tea", "first mothers day gifts", "mothers day flowers", "mothers day messages"))
    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>What the UK searches for before Mother's Day</h1>
      <p class="lede">People look up the date far more than the presents. "When is Mother's Day" gets about {vol("when is mothers day")} UK searches in an average month, and "Mother's Day gifts" gets {vol("mothers day gifts")}. Among presents, flowers lead with {vol("mothers day flowers")}.</p>
    </div>
  </div>
</section>

<section class="wrap prose-wide">
  <p>These figures are Semrush estimates for Google searches in the UK, taken on {taken}. They cover {mds.MONTHS[0].replace("Nov", "November")} to {mds.MONTHS[-1].replace("Oct", "October")}, so they include Mother's Day on {fmt_day(then)}.</p>
  <p><a class="button button-small" href="/data/mothers-day-searches.csv" download>Download the figures (CSV)</a></p>
  <h2>Flowers, cards and afternoon tea lead the presents</h2>
  <p>Average UK searches a month for each kind of present or treat with "Mother's Day" in the search.</p>
  <figure>
    {chart1}
    <figcaption class="small muted">Semrush estimates, UK, taken {taken}.</figcaption>
  </figure>
  <p>Simnel cake gets {vol("simnel cake")} searches a month, but it isn't in the chart because people look for it at Easter too: {by["simnel cake"]["after"]}% of its searches came after March.</p>
  <h2>Who starts early, and who leaves it late</h2>
  <p>Share of the year's searches that had already happened when March began, two weeks before Mother's Day {mds.YEAR}.</p>
  <figure>
    {chart2}
    <figcaption class="small muted">Our calculation from Semrush monthly trend estimates, UK, taken {taken}.</figcaption>
  </figure>
  <p>Presents for a mum's first Mother's Day are looked up earliest, with {first["before"]}% of searches before March. Afternoon tea is next at {tea["before"]}%, and its February searches matched its March ones. Flowers are left later ({flowers["march"]}% in March), and Mother's Day messages later still ({msgs["march"]}%).</p>
  <p>For example, about half of all searches for first Mother's Day gifts were in February, against about an eighth of searches for flowers.</p>
  <h2>What may change in {following.year}</h2>
  <p>Mother's Day {following.year} is on {fmt_day(following)}, {(datetime.date(following.year, then.month, then.day) - following).days} days earlier in the month than in {mds.YEAR}. More of the searching is likely to fall in February as a result. Our <a href="/mothers-day">Mother's Day page</a> has the date for the next five years, gift ideas and card messages.</p>
  <h2>A second, smaller peak in May</h2>
  <p>A quarter of UK searches for "when is Mother's Day" were in May, two months after the British one. The American Mother's Day is on the second Sunday in May.</p>
</section>

<section class="wrap">
  <h2>All {len(rows)} searches</h2>
  <p class="muted">Terms are shown the way people type them, which is mostly without the apostrophe.</p>
  <div class="table-wrap data-table">
    <table>
      <thead><tr><th scope="col">Search</th><th scope="col">Average a month</th><th scope="col">Nov to Feb</th><th scope="col">March</th><th scope="col">Apr to Oct</th></tr></thead>
      <tbody>
{trs}
      </tbody>
    </table>
  </div>
</section>

<section class="wrap prose-wide">
  <h2>How to read these figures</h2>
  <ul class="bh-list">
    <li>"Average a month" is a year of searches divided by 12. Most Mother's Day searches happen in a few weeks, so the number in March is much higher than the average.</li>
    <li>The percentages are worked out from Semrush's monthly trend figures, which are rounded to two decimal places. Treat them as approximate, especially for terms with fewer than 1,000 searches a month.</li>
    <li>Don't add the rows together, because one person may search for several of them.</li>
    <li>We picked the {len(rows)} terms ourselves. They aren't a complete list of what people search for.</li>
  </ul>
  <h2>Using the figures</h2>
  <p>You're welcome to quote the figures or share the charts in an article. Please describe them as Semrush estimates and link to this page. For questions, email <a href="mailto:hello@papertopearl.co.uk">hello@papertopearl.co.uk</a>.</p>
  <p class="byline small muted">Updated <time datetime="{updated.isoformat()}">{fmt_day(updated)}</time>. Written with AI from the Semrush figures. <a href="/about">How we make this site</a>.</p>
  <p class="sources small muted">Source: <a href="{mds.SOURCES[0][1]}" rel="noopener">{esc(mds.SOURCES[0][0])}</a>.</p>
</section>

{related(path)}
"""
    return page("What the UK Searches for Before Mother's Day: Data | Paper to Pearl",
                f"UK Mother's Day search figures for {len(rows)} terms: flowers, cards, afternoon tea and more, with when people start looking. Charts, table and CSV.",
                path, body, extra_head, crumb="Mother's Day search data", img="mothers-day-searches")


EMBED_W, EMBED_H = 300, 190


def embed_code(o):
    """The iframe code people paste into their own site."""
    return (f'<iframe src="{SITE}/embed/{o["key"]}" title="Days until {esc(o["name"]).replace("&#x27;", "'")}" width="{EMBED_W}" height="{EMBED_H}" '
            f'style="border:0;max-width:100%" loading="lazy"></iframe>')


def next_date(o):
    return next(d for d in (o["date"](TODAY.year), o["date"](TODAY.year + 1)) if d >= TODAY)


def build_embed(o):
    """One countdown box, shown inside an iframe on other people's sites (/embed/<key>).

    No outside scripts, no visitor counting and no shop links, so schools can use it. Not indexed."""
    dates = [d for d in (o["date"](y) for y in range(TODAY.year, TODAY.year + 12)) if d >= TODAY]
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Days until {esc(o["name"])}</title>
<meta name="robots" content="noindex">
<style>
@font-face {{ font-family: "Source Serif 4"; font-weight: 600; font-display: swap; src: url(/fonts/source-serif-4-latin-600-normal.woff2) format("woff2"); }}
@font-face {{ font-family: "Public Sans"; font-weight: 400; font-display: swap; src: url(/fonts/public-sans-latin-400-normal.woff2) format("woff2"); }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font: 15px/1.35 "Public Sans", system-ui, sans-serif; color: #1F2A44; }}
main {{ height: {EMBED_H}px; padding: 14px 16px; display: flex; flex-direction: column; justify-content: center; text-align: center; border-radius: 10px; border: 1px solid {o["accent"]}; background: #fff; background: color-mix(in srgb, {o["accent"]} 13%, white); }}
p {{ margin: 0; }}
#n {{ font: 600 46px/1.15 "Source Serif 4", Georgia, serif; }}
.by {{ margin-top: 12px; font-size: 13px; }}
a {{ color: #1F2A44; }}
</style>
</head>
<body>
<main>
<p id="n">{esc(o["name"])}</p>
<p id="t">{fmt_long(dates[0])}</p>
<p class="by"><a href="{SITE}/{o["key"]}?ref=widget" target="_blank" rel="nofollow noopener">Paper to Pearl</a></p>
</main>
<script>
const NAME = {json.dumps(o["name"])}, DATES = {json.dumps([d.isoformat() for d in dates])};
function show() {{
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const next = DATES.map((s) => {{ const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); }}).find((d) => d >= today);
  if (!next) return;
  const days = Math.round((next - today) / 86400000);
  document.getElementById("n").textContent = days === 0 ? "Today" : days + (days === 1 ? " day" : " days");
  document.getElementById("t").textContent = days === 0 ? "It's " + NAME : "until " + NAME + " on " + next.toLocaleDateString("en-GB", {{ weekday: "long", day: "numeric", month: "long", year: "numeric" }}).replace(",", "");
}}
show();
setInterval(show, 600000); // keeps a page left open on a display screen right after midnight
</script>
</body>
</html>
"""


def build_widget():
    path = "/widget"
    updated = data_date("tools/occasions.py")
    order = sorted(OCCASIONS, key=next_date)
    first = order[0]
    names = join_and([o["name"] for o in order])
    card("widget", "Free for your website", "A free countdown box for your website", art.widget_window())
    os.makedirs(os.path.join(ROOT, "embed"), exist_ok=True)
    for o in OCCASIONS:
        write(f"embed/{o['key']}.html", build_embed(o))
    options = "".join(f'<option value="{o["key"]}">{esc(o["name"])}</option>' for o in order)
    codes = {o["key"]: embed_code(o) for o in order}
    trs = "\n".join(f'<tr><th scope="row" class="bh-name">{esc(o["name"])}</th><td>{fmt_long(next_date(o))}</td><td><code>{esc(codes[o["key"]])}</code></td></tr>' for o in order)
    extra_head = '<script type="application/ld+json">' + json.dumps(
        {"@context": "https://schema.org", **webpage_ld("Free countdown widget for your website", path, updated)}) + "</script>"
    body = f"""
<section class="band">
  <div class="wrap hero-small">
    <div class="hero-text">
      <h1>A free countdown box for your website</h1>
      <p class="lede">Show how many days are left until {esc(names)}. Copy one line of code into your site and the box keeps itself up to date every year, using UK dates.</p>
    </div>
  </div>
</section>

<section class="wrap">
  <h2>Get your code</h2>
  <div class="panel widget">
    <div class="widget-form">
      <label for="w-o">Occasion</label>
      <select id="w-o">{options}</select>
      <label for="w-c">Code to copy</label>
      <textarea id="w-c" rows="6" readonly>{esc(codes[first["key"]])}</textarea>
      <button type="button" class="button" id="w-b">Copy the code</button>
      <p class="small muted" id="w-m" role="status"></p>
    </div>
    <div class="widget-view">
      <p class="result-label">How it will look</p>
      <iframe id="w-f" src="/embed/{first["key"]}" title="Days until {esc(first["name"])}" width="{EMBED_W}" height="{EMBED_H}"></iframe>
    </div>
  </div>
</section>

<section class="wrap prose-wide">
  <h2>How to add it</h2>
  <ol class="bh-list">
    <li>Choose an occasion above and copy the code.</li>
    <li>In your website editor, add a block for HTML or embed code. In WordPress it's called Custom HTML.</li>
    <li>Paste the code in, then save and check the page.</li>
  </ol>
  <p>If your editor removes the code when you save, it probably blocks iframes. You could link to one of our countdown pages instead.</p>
  <p>For example, a primary school could put the Mother's Day box on its news page in February. The day after Mother's Day, the box starts counting down to the next one by itself.</p>
  <h2>What the box does and doesn't do</h2>
  <ul class="bh-list">
    <li>It's free for any website, including schools, nurseries, churches and blogs. You don't need to ask or sign up.</li>
    <li>It has no adverts, shop links or cookies, and it doesn't count your visitors.</li>
    <li>It loads from our web host, GitHub Pages, which receives each visitor's IP address, as any embedded content would.</li>
    <li>The small "Paper to Pearl" link opens our page for that occasion, which has dates and gift ideas. Some links on that page earn us commission.</li>
    <li>The code runs in its own frame, so it can't read or change anything else on your page.</li>
  </ul>
  <p>If something looks wrong on your site, email <a href="mailto:hello@papertopearl.co.uk">hello@papertopearl.co.uk</a>.</p>
</section>

<section class="wrap">
  <h2>Every date and code</h2>
  <p class="muted">Each box counts down to the UK date, soonest first.</p>
  <div class="table-wrap" id="list">
    <table class="codes">
      <thead><tr><th scope="col">Occasion</th><th scope="col">Next date</th><th scope="col">Code</th></tr></thead>
      <tbody>
{trs}
      </tbody>
    </table>
  </div>
</section>

{related(path)}

<script>
const CODES = {json.dumps(codes).replace("</", "<\\/")};
const $ = (id) => document.getElementById(id);
function pick() {{
  const k = $("w-o").value;
  $("w-c").value = CODES[k];
  $("w-f").title = "Days until " + $("w-o").selectedOptions[0].text;
  if (!$("w-f").src.endsWith("/embed/" + k)) $("w-f").src = "/embed/" + k;
  $("w-m").textContent = "";
}}
$("w-o").addEventListener("change", pick);
pick();
$("w-b").addEventListener("click", async () => {{
  let ok = false;
  try {{ await navigator.clipboard.writeText($("w-c").value); ok = true; }} catch (e) {{ $("w-c").focus(); $("w-c").select(); }}
  $("w-m").textContent = ok ? "Copied. Paste it into your site." : "The code is selected. Copy it with your keyboard or the copy option on your phone.";
}});
</script>
"""
    return page("Free Countdown Widget for Your Website: UK Dates | Paper to Pearl",
                f"Free days until countdown boxes for school, church and blog websites: {names}. Copy one line of code. No adverts, cookies or sign-up.",
                path, body, extra_head, crumb="Countdown widget", img="widget")


def build_printables():
    """Print-ready chart pages. tools/cards.mjs turns them into PDFs in /printables."""
    style = """<style>@font-face{font-family:"Source Serif 4";src:url(FONTS/source-serif-4-latin-600-normal.woff2)}
@font-face{font-family:"Public Sans";src:url(FONTS/public-sans-latin-400-normal.woff2)}
body{font:11pt/1.35 "Public Sans",sans-serif;color:#1F2A44;margin:0}h1{font:600 26pt "Source Serif 4",serif;margin:0 0 4pt}
p{margin:0 0 10pt;color:#4A5468}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:3.5pt 6pt;border-bottom:1px solid #E6E1D8}
thead th{background:#F3EFE7}.foot{margin-top:10pt;font-size:9pt}</style>"""
    rows = "".join(f"<tr><td>{y}</td><td>{esc(m)}</td><td>{esc(a) if a else ''}</td></tr>" for y, m, a, *_ in YEARS)
    ann = (f"<!doctype html><html><head><meta charset=utf-8>{style}</head><body><h1>Anniversary gifts by year</h1>"
           "<p>The traditional UK list, with common alternatives.</p>"
           f"<table><thead><tr><th>Year</th><th>Material</th><th>Alternative</th></tr></thead><tbody>{rows}</tbody></table>"
           "<p class=foot>Free gift finder at papertopearl.co.uk</p></body></html>")
    rows = "".join(f"<tr><td>{m}</td><td>{esc(st)}</td><td>{esc(a) if a else 'None'}</td><td>{esc(c)}</td></tr>" for m, st, a, c, *_ in MONTHS)
    bs = (f"<!doctype html><html><head><meta charset=utf-8>{style}</head><body><h1>Birthstones by month</h1>"
          "<p>The modern birthstone list used by UK and US jewellers, with the usual alternatives.</p>"
          f"<table><thead><tr><th>Month</th><th>Birthstone</th><th>Alternatives</th><th>Colour</th></tr></thead><tbody>{rows}</tbody></table>"
          "<p class=foot>Free birthstone finder at papertopearl.co.uk/birthstones</p></body></html>")
    return {"anniversary-gifts-by-year": ann, "birthstones-by-month": bs}


def build_feed():
    """RSS feed of every tool page, newest first, with its tall pin image. Pinterest can auto-pin from this."""
    items = []
    for t in sorted(TOOLS, key=lambda t: t["added"], reverse=True):
        added = datetime.datetime.strptime(t["added"], "%Y-%m-%d").replace(hour=9, tzinfo=datetime.timezone.utc)
        pin = f"{SITE}/img/pins/{t['img']}.png"
        url = SITE + t["path"]
        items.append(f"""  <item>
    <title>{esc(t["name"])}</title>
    <link>{url}</link>
    <guid isPermaLink="true">{url}</guid>
    <description>{esc(t["blurb"])}</description>
    <pubDate>{added.strftime("%a, %d %b %Y %H:%M:%S +0000")}</pubDate>
    <enclosure url="{pin}" type="image/png" length="0"/>
    <media:content url="{pin}" medium="image" type="image/png"/>
  </item>""")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Paper to Pearl</title>
  <link>{SITE}/</link>
  <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>
  <description>Free UK gift tools: anniversary gifts by year, birthstones, occasion dates and more.</description>
  <language>en-gb</language>
{chr(10).join(items)}
</channel>
</rss>
"""


def build_llms_txt():
    """llms.txt (llmstxt.org format): a short plain summary of the site for AI tools. Also written as llm.txt."""
    tools = "\n".join(f"- [{t['name']}]({SITE}{t['path']}): {t['blurb']}" for t in TOOLS)
    calendars = "\n".join(f"- [{y} UK calendar (PDF)]({SITE}/printables/{y}-calendar-uk.pdf)" for y in (TODAY.year, TODAY.year + 1)
                          if os.path.exists(os.path.join(ROOT, "printables", f"{y}-calendar-uk.pdf")))
    return f"""# Paper to Pearl

> Free UK gift tools: the traditional wedding anniversary gift for every year, birthstones by month, and UK dates and countdowns for gift-giving occasions. Each tool links to matching gift searches on Amazon UK, notonthehighstreet and Etsy.

The site is written and built with AI from published traditions, such as the UK anniversary list and the modern birthstone list. Where sources disagree, pages show the common alternatives. Occasion dates are calculated from fixed rules (for example, Mothering Sunday is three weeks before Easter Sunday), not typed in. Some links are affiliate links.

## Tools

{tools}

## Downloads

- [Anniversary gifts by year chart (PDF)]({SITE}/printables/anniversary-gifts-by-year.pdf)
- [Birthstones by month chart (PDF)]({SITE}/printables/birthstones-by-month.pdf)
{calendars}

## About

- [About and how we make this site]({SITE}/about)
- [Privacy]({SITE}/privacy)
- [Sitemap]({SITE}/sitemap.xml)
"""


def draw_cards(printables):
    """Write the card manifest and run tools/cards.mjs (needs Node and Playwright) to draw share images, pins and PDFs."""
    os.makedirs(os.path.join(ROOT, "tools", "_out"), exist_ok=True)
    for name, html_doc in printables.items():
        write(f"tools/_out/{name}.html", html_doc.replace("FONTS", "file://" + os.path.join(ROOT, "fonts")))
    # Calendar PDFs only change when their dates do, so they are redrawn only then.
    calendars = {n: h for n, h in calendar_printables().items()
                 if pdf_hashes().get(n) != text_hash(h) or not os.path.exists(os.path.join(ROOT, "printables", n + ".pdf"))}
    for name, html_doc in calendars.items():
        write(f"tools/_out/{name}.html", html_doc.replace("FONTS", "file://" + os.path.join(ROOT, "fonts")))
    write("tools/_out/cards.json", json.dumps({"cards": CARDS, "printables": list(printables), "landscape": list(calendars)}, indent=1))
    if not shutil.which("node"):
        print("Node not found: share images, pins and PDFs were not redrawn")
        return
    r = subprocess.run(["node", os.path.join(ROOT, "tools", "cards.mjs")], cwd=ROOT)
    if r.returncode != 0:
        print("cards.mjs failed: share images, pins and PDFs were not redrawn")
        return
    if calendars:
        known = pdf_hashes() | {n: text_hash(h) for n, h in calendars.items()}
        write("tools/calendar-pdfs.json", json.dumps(known, indent=1, sort_keys=True) + "\n")


def write_art():
    for folder in ("img/gems", "img/materials", "img/occasions"):
        os.makedirs(os.path.join(ROOT, folder), exist_ok=True)
    for stone, fn in art.GEM_ART.items():
        write(gem_img(stone).lstrip("/"), fn(slug(stone)))
    for mat, fn in art.MATERIAL_ART.items():
        write(mat_img(mat).lstrip("/"), fn(slug(mat)))
    os.makedirs(os.path.join(ROOT, "img", "flowers"), exist_ok=True)
    for flower, fn in art.FLOWER_ART.items():
        write(flower_img(flower).lstrip("/"), fn(slug(flower)))
    write("favicon.svg", art.favicon())


def write(name, content):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
        f.write(content)


def main():
    write_art()
    card("home", "Free UK gift finder", "Anniversary gifts by year, from paper to platinum",
         art.MATERIAL_ART["Pearl"]("card-pearl"))
    card("birthstones", "Free birthstone finder", "Birthstones by month: stones, colours and alternatives",
         art.GEM_ART[MONTHS[0][1]]("card-gem"))
    write("index.html", build_index())
    write("birthstones.html", build_birthstones())
    write("birth-flowers.html", build_birth_flowers())
    for o in OCCASIONS:
        write(o["key"] + ".html", build_occasion(o))
    write("bank-holidays.html", build_bank_holidays())
    write("calendar.html", build_calendar())
    write("mothers-day-searches.html", build_mothers_day_searches())
    write("widget.html", build_widget())
    write("birthday.html", build_birthday())
    write("mr-and-mrs-questions.html", build_mr_and_mrs())
    write("hen-party-games.html", build_hen_games())
    write("hen-party-bingo.html", build_hen_bingo())
    write("about.html", build_about())
    write("privacy.html", build_privacy())
    write("404.html", build_404())
    draw_cards(build_printables())
    # Second pass so pages pick up share images drawn for the first time in this run.
    write("index.html", build_index())
    write("birthstones.html", build_birthstones())
    write("birth-flowers.html", build_birth_flowers())
    for o in OCCASIONS:
        write(o["key"] + ".html", build_occasion(o))
    write("bank-holidays.html", build_bank_holidays())
    write("calendar.html", build_calendar())
    write("mothers-day-searches.html", build_mothers_day_searches())
    write("widget.html", build_widget())
    write("birthday.html", build_birthday())
    write("mr-and-mrs-questions.html", build_mr_and_mrs())
    write("hen-party-games.html", build_hen_games())
    write("hen-party-bingo.html", build_hen_bingo())
    write("about.html", build_about())
    write("privacy.html", build_privacy())
    pages = TOOLS + OTHER_PAGES
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    lastmods = page_lastmods(pages)
    sitemap += "".join(f"  <url><loc>{SITE}{p['path']}</loc><lastmod>{lastmods[p['path']]}</lastmod></url>\n" for p in pages)
    sitemap += "</urlset>\n"
    write("sitemap.xml", sitemap)
    write("feed.xml", build_feed())
    write("llms.txt", build_llms_txt())
    write("llm.txt", build_llms_txt())
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("CNAME", "papertopearl.co.uk\n")
    print("built", len(YEARS), "years,", len(OCCASIONS), "occasions,", len(CARDS), "cards")


if __name__ == "__main__":
    main()
