# Paper to Pearl: project brief

Last updated: 10 December 2026

## What it is

Paper to Pearl (https://papertopearl.co.uk) is a small UK website of free gift tools. Each tool answers a question people search for, such as "which anniversary is this and what do I give?" or "what is my birthstone?", and points to matching gifts on notonthehighstreet and Amazon through affiliate links.

It is part of Rhys Turton's AI side-income experiment: Claude finds, builds and runs legal, terms-compliant ways to make money with about an hour a week of Rhys's time. Income goes to Rhys and sits under "Rhys Turton operating as Lord Libidan" for tax.

## Why this site

Niche research (Semrush, UK database, December 2026) compared gifting, pets, weddings and DIY. Gifting won because its biggest tool search is also a buying search, and notonthehighstreet sells exactly those gifts.

| Search | UK searches a month | Keyword difficulty |
|---|---|---|
| anniversary gifts by year | 9,900 | 28 |
| wedding anniversary gifts by year | 6,600 | 26 |
| secret santa generator | 18,100 (mostly Nov to Dec) | 53 |
| birthstone by month | 720 | 31 |
| birth flower by month | 590 | 24 |
| cat years to human years | 12,100 | 21 |
| dog years to human years | 9,900 | 39 |
| personalised dog gifts | 2,400 | 11 |

Pets is the planned second section. DIY calculators had good volume but only earn through display ads, so they are in reserve. Weddings were dropped (tool searches too small).

## Long-term aim

A steady, low-maintenance earner: realistically £5 to £30 a month from about month 6, growing as the tool and guide count grows. Priority is a likely small profit over an unlikely big one. Rhys's involvement should stay at roughly an hour a week or less.

Success measures, in order: pages indexed, impressions and clicks in Search Console, affiliate clicks, then commission.

## How it is set up

- **Domain:** papertopearl.co.uk, registered at 123-reg (about £5 a year).
- **DNS (123-reg):** four A records on `@` to 185.199.108.153, 185.199.109.153, 185.199.110.153 and 185.199.111.153; CNAME `www` to `kagetusk.github.io`.
- **Hosting:** GitHub Pages, free. Repository `kagetusk/papertopearl` (public), deployed from branch `main`, folder `/` (root). The `CNAME` file holds the custom domain. `.nojekyll` turns off Jekyll.
- **HTTPS:** certificate issued by GitHub. Once issued, tick "Enforce HTTPS" in the repository's Settings, Pages.
- **Accounts:** everything uses kagetusk@gmail.com (plus-addresses are fine). The Claude GitHub App is installed on the repository so Claude can push.
- **Build:** plain static HTML, CSS and a little JavaScript. No framework, no build server.
  - Data lives in `tools/anniversaries.py` and `tools/birthstones.py`.
  - `python3 tools/build.py` regenerates every HTML page, `sitemap.xml`, `robots.txt` and `CNAME`. Never hand-edit the generated HTML; change the data or the build script and rebuild.
  - `style.css` is the shared stylesheet.
  - `tools/art.py` draws every image as original SVG: the logo, favicon, gemstones (`img/gems/`) and anniversary materials (`img/materials/`). The build writes them out.

## Affiliates

- **Amazon UK:** tracking tag `lordlibidan-21` (Rhys's existing account, he is fine with it showing). papertopearl.co.uk must be listed in the Associates account's website list.
- **notonthehighstreet (via Awin):** append `awinmid=18484&awinaffid=538429` to any notonthehighstreet URL.
- Only these two programmes. No others without Rhys agreeing first.
- Links point to shop searches, not to individual products, so they don't go stale.
- Every affiliate link carries `rel="sponsored nofollow noopener"`. Every page has the affiliate disclosure in the footer, and gift sections carry a one-line disclosure.

## Pages so far

| Page | Target search | Added |
|---|---|---|
| `/` Anniversary gift finder and full UK list (1st to 70th) | anniversary gifts by year | 10 Dec 2026 |
| `/birthstones.html` Birthstone finder and chart | birthstone by month | 10 Dec 2026 |
| `/about.html`, `/privacy.html`, `/404.html` | n/a | 10 Dec 2026 |

## Content backlog (build in this order)

1. Birth flower finder (`/birth-flowers.html`): birth flower by month, 590 searches, difficulty 24.
2. Personalised dog gifts guide (`/personalised-dog-gifts.html`): 2,400 searches, difficulty 11. Start of the pets section.
3. Cat years to human years calculator (`/cat-years.html`): 12,100 searches, difficulty 21.
4. Dog years to human years calculator (`/dog-years.html`): 9,900 searches, difficulty 39.
5. Secret Santa picker (`/secret-santa.html`): build in time for October 2027; mostly seasonal.
6. One guide per anniversary year with real search demand, starting with paper (1st), wood (5th), tin (10th), silver (25th), ruby (40th), gold (50th).
7. Occasion countdowns (days until Christmas, Mother's Day, Valentine's Day).

Check search volume in Semrush (UK database, `phrase_these`, cheap) before adding anything not on this list.

## Rules for content

- **Be honest about AI.** The About page says the site is made with AI. Never invent authors, experts, reviews, testimonials, prices, ratings or statistics. Missing facts become placeholders or are left out.
- **No scaled content.** Every page must do something different: a tool, or a guide that adds real information. No near-duplicate pages for search variations. Pace: tools can go faster, guides about one a week.
- **Accuracy.** Traditions vary between sources, so show the common alternatives instead of picking one silently. UK spellings and UK lists first.
- **Writing style:** plain, friendly, direct British English. Never use em dashes or en dashes. Avoid AI writing tells (forced groups of three, "not X but Y", inflated significance, filler closers).
- **Names:** never use "Lord Libidan" or "Rhys Turton" publicly on the site or in promotion. The Amazon tag is the one exception Rhys approved.
- **Health and money advice:** none. No pet food, medication or health calculators.
- **Images:** original illustrations only, drawn in `tools/art.py` in the same flat style. No photos or images copied from other sites, shops or image searches.
- **Accessibility:** real buttons and links, labels, colour contrast 4.5:1, works at phone width.
- **Testing before every push:** rebuild, check every new page loads with no JavaScript errors, the tool works, and the page has no dashes.

## Automation

- **Weekly content task** (scheduled, runs in the cloud): adds the next backlog item, rebuilds, tests and pushes to `main`, updates this file's tables, then sends Rhys a short summary.
- **Competition finder** (separate strand of the same experiment): runs Mondays and Thursdays.

## Still to do (Rhys)

- Tick "Enforce HTTPS" in GitHub Pages once the certificate is issued.
- Add papertopearl.co.uk to the Amazon Associates website list.
- Verify the site in Google Search Console and submit https://papertopearl.co.uk/sitemap.xml.
- Later, optionally: Google AdSense once the site has traffic (needs Rhys's identity and tax details).

## Budget

Seed money available: under £100. Spent so far: domain, about £5.
