"""Builds the Paper to Pearl static site into the repository root.

Run from the repository root:  python3 tools/build.py
"""
import html
import json
import os
import sys
from urllib.parse import quote_plus

sys.path.insert(0, os.path.dirname(__file__))
from anniversaries import YEARS  # noqa: E402

SITE = "https://papertopearl.co.uk"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPDATED = "2026-12-10"

# Affiliate settings. Leave empty until the IDs are confirmed.
AMAZON_TAG = ""          # e.g. "papertopearl-21"
NOTHS_WRAPPER = ""       # affiliate deep-link prefix; the shop URL is appended URL-encoded


def esc(s):
    return html.escape(s, quote=True)


def shop_link(shop, term):
    if shop == "amazon":
        url = "https://www.amazon.co.uk/s?k=" + quote_plus(term)
        if AMAZON_TAG:
            url += "&tag=" + AMAZON_TAG
        return url, "Amazon"
    url = "https://www.notonthehighstreet.com/search?term=" + quote_plus(term)
    if NOTHS_WRAPPER:
        url = NOTHS_WRAPPER + quote_plus(url)
    return url, "notonthehighstreet"


HEADER = """<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="/">
      <svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><rect x="3" y="5" width="15" height="19" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="20" cy="17" r="6" fill="#EDE8F3" stroke="currentColor" stroke-width="1.8"/></svg>
      <span>Paper to Pearl</span>
    </a>
    <nav aria-label="Main">
      <a href="/#finder">Anniversary gift finder</a>
      <a href="/#list">Full list by year</a>
      <a href="/about.html">About</a>
    </nav>
  </div>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="wrap footer-row">
    <p>Paper to Pearl is written and built with AI, using the traditional UK anniversary list. Lists differ a little between sources, so we show the common alternatives too. As an Amazon Associate we earn from qualifying purchases. We also earn commission on some notonthehighstreet links. It never changes what you pay.</p>
    <nav aria-label="Footer"><a href="/about.html">About and how we make this site</a> <a href="/privacy.html">Privacy</a></nav>
  </div>
</footer>"""


def page(title, description, path, body, extra_head=""):
    canonical = SITE + path
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Paper to Pearl">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{HEADER}
<main id="main">
{body}
</main>
{FOOTER}
</body>
</html>
"""


def gift_cards(gifts):
    out = []
    for label, shop, term in gifts:
        url, shop_name = shop_link(shop, term)
        out.append(
            f'<a class="gift" href="{esc(url)}" rel="sponsored nofollow noopener" target="_blank">'
            f'<span class="gift-name">{esc(label)}</span>'
            f'<span class="gift-shop">See options at {shop_name}</span></a>'
        )
    return "\n".join(out)


def build_index():
    years_json = []
    for y, mat, alt, meaning, gifts in YEARS:
        g = []
        for label, shop, term in gifts:
            url, shop_name = shop_link(shop, term)
            g.append({"label": label, "url": url, "shop": shop_name})
        years_json.append({"y": y, "m": mat, "alt": alt, "meaning": meaning, "gifts": g})

    first = YEARS[0]
    buttons = "\n".join(
        f'<button type="button" class="year" data-year="{y}" aria-pressed="{"true" if y == 1 else "false"}">{y}</button>'
        for y, *_ in YEARS
    )

    rows = []
    for y, mat, alt, meaning, gifts in YEARS:
        ideas = ", ".join(esc(g[0]) for g in gifts)
        alt_html = f'<br><span class="alt">{esc(alt)}</span>' if alt else ""
        rows.append(
            f'<tr id="year-{y}"><th scope="row">{y}</th><td><strong>{esc(mat)}</strong>{alt_html}</td><td>{ideas}</td></tr>'
        )

    faq = [
        ("What is the traditional gift for each wedding anniversary?",
         "The UK list starts with paper for the first year, cotton for the second and leather for the third, then runs year by year to 15 (crystal). After that it moves in fives: china for 20, silver for 25, pearl for 30, ruby for 40, gold for 50 and diamond for 60. The full table on this page lists every year."),
        ("Are the UK and US anniversary lists the same?",
         "Mostly. They differ on a few years, such as the 4th (fruit and flowers in the UK, linen in the US) and the 6th (sugar in the UK, iron in the US). We follow the UK list and show the alternatives."),
        ("Do I have to stick to the traditional material?",
         "No. The material is a starting point. Plenty of people pick something with the colour or feel of the material, like a silver-toned frame for a 25th, rather than the material itself."),
    ]
    faq_html = "\n".join(
        f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq
    )
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "name": "Paper to Pearl", "url": SITE + "/"},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq
            ]},
        ],
    }
    extra_head = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"

    body = f"""
<section class="hero wrap">
  <div class="hero-text">
    <p class="eyebrow">Free anniversary gift finder</p>
    <h1>Anniversary gifts by year: which one is it, and what do you give?</h1>
    <p class="lede">Pick the year and you'll get the traditional UK material, what it's meant to stand for, and gift ideas that fit it.</p>
    <a class="button" href="#finder">Find the gift</a>
  </div>
  <div class="hero-grid" aria-hidden="true">
    <div><b>1</b><span>Paper</span></div><div class="tint"><b>5</b><span>Wood</span></div><div><b>10</b><span>Tin</span></div>
    <div class="tint"><b>25</b><span>Silver</span></div><div class="pearl"><b>30</b><span>Pearl</span></div><div class="tint"><b>50</b><span>Gold</span></div>
  </div>
</section>

<section id="finder" class="wrap">
  <div class="panel">
    <h2>Anniversary gift finder</h2>
    <p class="muted">Choose how many years you're celebrating.</p>
    <div class="years" role="group" aria-label="Years married">
{buttons}
    </div>
    <div class="result" aria-live="polite">
      <div class="material">
        <p class="eyebrow" id="r-year">Year {first[0]}</p>
        <p class="material-name" id="r-material">{esc(first[1])}</p>
        <p class="alt" id="r-alt"></p>
        <p id="r-meaning">{esc(first[3])}</p>
      </div>
      <div class="ideas">
        <h3 id="r-ideas-title">Gift ideas for {esc(first[1].lower())}</h3>
        <div class="gifts" id="r-gifts">
{gift_cards(first[4])}
        </div>
        <p class="small muted">We may earn a commission if you buy through these links. It never changes the price you pay.</p>
      </div>
    </div>
  </div>
</section>

<section id="list" class="wrap">
  <h2>Wedding anniversary gifts by year: the full UK list</h2>
  <p class="muted">Every traditional anniversary material from the 1st to the 70th. Where sources disagree, the common alternative is underneath.</p>
  <div class="table-wrap">
    <table>
      <thead><tr><th scope="col">Year</th><th scope="col">Material</th><th scope="col">Gift ideas</th></tr></thead>
      <tbody>
{chr(10).join(rows)}
      </tbody>
    </table>
  </div>
</section>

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
  $("r-alt").textContent = d.alt;
  $("r-meaning").textContent = d.meaning;
  $("r-ideas-title").textContent = "Gift ideas for " + d.m.toLowerCase();
  const box = $("r-gifts");
  box.replaceChildren(...d.gifts.map((g) => {{
    const a = document.createElement("a");
    a.className = "gift"; a.href = g.url; a.rel = "sponsored nofollow noopener"; a.target = "_blank";
    const n = document.createElement("span"); n.className = "gift-name"; n.textContent = g.label;
    const s = document.createElement("span"); s.className = "gift-shop"; s.textContent = "See options at " + g.shop;
    a.append(n, s); return a;
  }}));
  document.querySelectorAll(".year").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.year) === year)));
}}
document.querySelectorAll(".year").forEach((b) => b.addEventListener("click", () => show(Number(b.dataset.year))));
const fromHash = Number((location.hash.match(/^#year-(\\d+)$/) || [])[1]);
if (fromHash) show(fromHash);
</script>
"""
    return page(
        "Anniversary Gifts by Year: Free UK Gift Finder | Paper to Pearl",
        "Find the traditional anniversary gift for every year, from paper (1st) to platinum (70th), with gift ideas for each. Free UK anniversary gift finder.",
        "/",
        body,
        extra_head,
    )


def build_about():
    body = """
<section class="wrap prose">
  <h1>About Paper to Pearl</h1>
  <p>Paper to Pearl is a small site of free gift tools. It started with one question people search for all the time: which anniversary is this, and what are you supposed to give?</p>
  <h2>How we make this site</h2>
  <p>The tools and the writing on this site are made with AI. We check the anniversary materials against the traditional UK list, and where sources disagree we show the alternatives instead of picking one quietly. If you spot a mistake, tell us and we'll fix it.</p>
  <p>There are no made-up reviews, fake experts or invented testimonials here. The gift ideas are suggestions of the kind of thing that fits each year, linked to searches on the shops so you can compare real products and prices yourself.</p>
  <h2>How the site earns money</h2>
  <p>Some links go to Amazon and notonthehighstreet. If you buy something after clicking one, we may earn a small commission. You pay the same price either way. As an Amazon Associate we earn from qualifying purchases.</p>
  <h2>Contact</h2>
  <p>Email <a href="mailto:kagetusk+papertopearl@gmail.com">kagetusk+papertopearl@gmail.com</a>.</p>
</section>
"""
    return page("About Paper to Pearl", "Who makes Paper to Pearl, how the site is made with AI, and how it earns money.", "/about.html", body)


def build_privacy():
    body = f"""
<section class="wrap prose">
  <h1>Privacy</h1>
  <p>Last updated {UPDATED}.</p>
  <p>This site doesn't ask you for any personal information, has no accounts and sets no cookies of its own. The gift finder runs entirely in your browser.</p>
  <p>The site is hosted on GitHub Pages, which may log technical information such as IP addresses for security. Fonts load from Google Fonts. When you click a link to Amazon or notonthehighstreet, those shops (and their affiliate partners) may set their own cookies to track the referral. Their own privacy policies apply once you're on their sites.</p>
  <p>Questions: <a href="mailto:kagetusk+papertopearl@gmail.com">kagetusk+papertopearl@gmail.com</a>.</p>
</section>
"""
    return page("Privacy | Paper to Pearl", "Privacy information for Paper to Pearl.", "/privacy.html", body)


def build_404():
    body = """
<section class="wrap prose">
  <h1>That page doesn't exist</h1>
  <p>Try the <a href="/#finder">anniversary gift finder</a> or the <a href="/#list">full list by year</a>.</p>
</section>
"""
    return page("Page not found | Paper to Pearl", "Page not found.", "/404.html", body).replace(
        '<link rel="canonical" href="https://papertopearl.co.uk/404.html">', '<meta name="robots" content="noindex">'
    )


def write(name, content):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
        f.write(content)


def main():
    write("index.html", build_index())
    write("about.html", build_about())
    write("privacy.html", build_privacy())
    write("404.html", build_404())
    urls = ["/", "/about.html", "/privacy.html"]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{UPDATED}</lastmod></url>\n" for u in urls)
    sitemap += "</urlset>\n"
    write("sitemap.xml", sitemap)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("CNAME", "papertopearl.co.uk\n")
    print("built", len(YEARS), "years")


if __name__ == "__main__":
    main()
