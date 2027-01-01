# Paper to Pearl: project brief

Last updated: 1 January 2027 (Pancake Day page `/pancake-day`; earlier: birthday profile tool, UK calendar tool, fact-check of live pages, Mother's Day upgrade, search data page, countdown widget, home and birthstones reviews)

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

- **Domain:** papertopearl.co.uk, registered at 123-reg (£20).
- **DNS (123-reg):** four A records on `@` to 185.199.108.153, 185.199.109.153, 185.199.110.153 and 185.199.111.153; CNAME `www` to `kagetusk.github.io`.
- **Hosting:** GitHub Pages, free. Repository `kagetusk/papertopearl` (public), deployed from branch `main`, folder `/` (root). The `CNAME` file holds the custom domain. `.nojekyll` turns off Jekyll.
- **HTTPS:** certificate issued by GitHub. Once issued, tick "Enforce HTTPS" in the repository's Settings, Pages.
- **Accounts:** everything uses kagetusk@gmail.com (plus-addresses are fine). The Claude GitHub App is installed on the repository so Claude can push.
- **Build:** plain static HTML, CSS and a little JavaScript. No framework, no build server.
  - Data lives in `tools/anniversaries.py`, `tools/birthstones.py`, `tools/birth_flowers.py`, `tools/easter_page.py` and `tools/holidays.py` (bank holidays page copy; dates read from `tools/bank-holidays.json`).
  - `python3 tools/build.py` regenerates every HTML page, `sitemap.xml`, `robots.txt` and `CNAME`. Never hand-edit the generated HTML; change the data or the build script and rebuild.
  - `style.css` is the shared stylesheet.
  - `tools/art.py` draws every image as original SVG: the logo, favicon, gemstones (`img/gems/`), birth flowers (`img/flowers/`), anniversary materials (`img/materials/`) and occasion calendars (`img/occasions/`). The build writes them out.
  - `tools/occasions.py` holds the occasion pages. An occasion's optional `"guides"` (and `"guide_intro"`) key adds gift guide sections by recipient and kind of gift; `products.py` matches feed photos for those ideas too. Dates are calculated (Easter rule, nth Sunday), never typed in, and each page shows the next date from the build day, so the weekly rebuild keeps titles and dates current. Optional keys for pages with more dates: `"columns"` (extra table columns), `"dates"` (extra placeholders for the copy), `"sources"` with `"data_file"` (byline), `"added"` and `"blurb"`. The Easter, Mother's Day and Pancake Day pages use them, with their copy in `tools/easter_page.py`, `tools/mothers_day.py` and `tools/pancake_day.py`. Mother's Day also uses `"guide_notes"` (a paragraph per guide), `"guide_link"` (the link text under the main ideas) and `"messages"` (what to write in a card).
  - `tools/cards.mjs` (Node and Playwright, run by the build) draws the share images (`img/share/`, 1200x630), Pinterest pins (`img/pins/`, 1000x1500) and printable PDFs (`printables/`). If Node is missing the build still works and keeps the old images.
  - **Adding a page:** add it to `TOOLS` in `build.py` (path, file, image key, date added, name, blurb). That alone puts it in the sitemap, RSS feed, footer and every "More free gift tools" block. Call `card()` for its share and pin image, and pass `crumb=` and `img=` to `page()`.
  - **Anniversary year guides:** when a year guide is built, add it to `GUIDES` in `build.py` (`{25: ("/silver-anniversary-gifts", "Silver anniversary gift guide")}`) so its row in the full list links to it.
  - **Updated dates and sources:** tool pages show "Updated" from the last git commit of their data file (`data_date()`), never the build date, plus a sources line (`SOURCES` in each data file). Give every new tool page the same `byline()`.
  - **Shop links:** every gift idea in a list or table is a link (`shop_link()`), and link text starts with the action ("Shop at notonthehighstreet"). The disclosure lives in the footer only (Ace, 11 Dec 2026); no extra line under gift links.
  - **Calendar reminders:** `ICS_JS` makes an .ics file in the browser (anniversary finder and occasion pages). Reuse it rather than adding email sign-ups.
  - **UK calendar (`/calendar`):** dates, working days and copy in `tools/year_calendar.py`, page and browser script in `build_calendar()` and `CALENDAR_JS`. New entries in `OCCASIONS` appear on it by themselves. From October the page leads with next year. The PDFs (`printables/<year>-calendar-uk.pdf` and `-monthly.pdf`) are drawn for three years, so the files exist before the page needs them, and redrawn only when their dates change (`tools/calendar-pdfs.json` records that; commit it with the PDFs). Names people type must never go into a shop link, because GoatCounter counts shop link text, and nothing typed is stored (the privacy page says so).
  - **Mother's Day search data (`/mothers-day-searches`):** the raw Semrush export is `tools/mothers_day_searches.csv`, with its date and months in `tools/mothers_day_searches.py`. The build works out every share, draws the charts (`bar_chart()`) and writes the public CSV to `data/`. Refresh it by replacing the export (27 terms cost 270 Semrush units), best done in the spring after Mother's Day, and reread the copy, because its comparisons describe these figures.
  - **Countdown widget (`/widget`):** `build_embed()` writes one small page per entry in `OCCASIONS` to `/embed/`, so a new occasion gets a box by itself. People paste these addresses into their own sites, so never rename or remove an `/embed/` page, and keep the boxes free of outside scripts, shop links and visitor counting, because `/widget` promises that. The credit link carries `?ref=widget`, so GoatCounter shows visits from it. `check.mjs` tests every box at 300 by 190.
  - **URLs are clean:** link to `/birthstones`, not `/birthstones.html`. GitHub Pages serves the `.html` file at the clean path. Canonicals, sitemap and internal links all use the clean form.
  - Logo (Ace, 11 Dec 2026): one image, `img/logo.svg`, "Paper to Pearl" in Great Vibes script with a pearl after it, drawn as outlines by `tools/wordmark.py` (font in `tools/logo-fonts`). The build only reads the SVG. Favicon is a pearl (`art.favicon()`, written to favicon.svg). `favicon.ico`, `img/favicon-32.png` and `apple-touch-icon.png` are rendered once from it (Safari and Google use these); redraw them if the favicon changes. Icon links carry `?v=` from a hash of the SVG to beat browser caches.
  - Fonts (Source Serif 4 and Public Sans) are self-hosted in `/fonts` (OFL licences included). Do not add Google Fonts back.
  - `.github/workflows/indexnow.yml` pings IndexNow (Bing and others) after each push to `main` that changes a page. The key file is the 32 character `.txt` file in the root; do not delete it.
  - Offer banner (approved by Ace 11 Dec 2026): `tools/offers.py`, run daily by `.github/workflows/offers.yml` with the repository secret `AWIN_API_TOKEN`, asks the Awin Promotions API for a live notonthehighstreet offer for the UK and writes `tools/offer.json`. The build shows one dark plum strip above the header only when an offer exists; a small script hides it after its end date. Never write an offer by hand or invent one.
  - `feed.xml` is an RSS feed of every tool page. Pinterest is permanently off (Ace, 11 Dec 2026): never propose it. The pin images in `img/pins/` are unused leftovers.
  - Main nav: the build adds a link to the nearest upcoming occasion page (`next_occasion_link()`; an occasion's optional `"nav"` key sets the label). The daily offer rebuild moves it on after each date passes. An occasion marked `"minor": True` (Pancake Day) never takes that place from a bigger gift occasion: while its date is nearer, its link sits in front of the main one (1 Jan 2027, so Valentine's Day stays in the menu before 14 February).
  - Shop click counts: a small script after the GoatCounter tag records each click on a `rel="sponsored"` link as a GoatCounter event named `shop-<amazon|noths|etsy>/<page>`. These events are how we see which pages and ideas earn clicks (success measure 3). Keep it; it sets no cookies and the privacy page describes it.
  - Network: Claude's scheduled cloud runs cannot reach papertopearl.co.uk, gov.uk or the Awin image host (images2.productserve.com). Do not try to fetch them; GitHub Actions fetch outside data into `tools/` instead. Missing product photos and console errors from that host during `check.mjs` are expected in the cloud.

## Affiliates

- **Amazon UK:** tracking tag `lordlibidan-21` (Rhys's existing account, he is fine with it showing). papertopearl.co.uk must be listed in the Associates account's website list.
- **notonthehighstreet (via Awin):** append `awinmid=18484&awinaffid=538429` to any notonthehighstreet URL.
- **Etsy UK (via Rakuten Advertising, approved by Ace 11 Dec 2026):** `shop_link("etsy", term)` builds `https://click.linksynergy.com/deeplink?id=mt7iQ2z6fN4&mid=54054&murl=` plus the encoded Etsy UK search URL. Never use the Rakuten Automate script: it rewrites every click handler and loads remote code. Etsy shows as a "Browse on Etsy" link beside each NOTHS shop button and for ideas NOTHS does not stock.
- Only these three programmes. No others without Rhys agreeing first.
- Links point to shop searches, not to individual products, so they don't go stale.
- Every affiliate link carries `rel="sponsored nofollow noopener"`. Every page has the affiliate disclosure in the footer, and only there.

## Paid product

- **Mr and Mrs and Hen Party Games Kit** (approved by Ace, 27 Dec 2026): 32-page PDF, £7 including VAT, sold through Payhip at https://payhip.com/b/S4YGn. Payhip takes the payment, handles VAT and sends the download.
- The three party pages show a buy box (`kit_box()` in `build.py`, settings in `KIT` in `tools/party_games.py`). An empty `url` hides it, along with the kit lines on the About and Privacy pages.
- **Never put the kit's PDF or its own questions, dares or bingo squares in this repository.** It is public. The free pages use different content, so keep them different.
- Test for the kit: 5 sales by 27 March 2027. No made-up reviews or sales claims on the buy box.

## Pages so far

| Page | Target search | Added |
|---|---|---|
| `/` Anniversary gift finder and full UK list (1st to 70th), with American gifts for the years in between | anniversary gifts by year | 10 Dec 2026 |
| `/birthstones` Birthstone finder and chart | birthstone by month | 10 Dec 2026 |
| `/birth-flowers` Birth flower finder and chart, with second flowers, meanings A to Z and a "what are month flowers" section | birth flower by month (590), flower meanings (1,900), month flowers (1,000) | 22 Dec 2026 |
| `/mothers-day` UK Mother's Day date and countdown, gifts by who they are from and for, card messages and posting days (upgraded 28 Dec 2026) | when is mothers day (110,000), mothers day gifts (27,100), mothers day 2027 (9,900), what to write in a mothers day card (390) | 10 Dec 2026 |
| `/mothers-day-searches` What the UK searches for before Mother's Day: 27 terms, two charts, table and CSV | For journalists and links, not a search target | 28 Dec 2026 |
| `/easter` Easter Sunday, Good Friday, Easter Monday and Orthodox Easter dates, countdown, and gifts for children and grown-ups | when is easter 2027 (33,100) | 25 Dec 2026 |
| `/pancake-day` Pancake Day (Shrove Tuesday) and Ash Wednesday dates, countdown, why the date moves, batter quantities and kitchen gifts. Data in `tools/pancake_day.py` | when is pancake day (40,500) | 1 Jan 2027 |
| `/fathers-day` UK Father's Day date and countdown | when is fathers day (60,500) | 10 Dec 2026 |
| `/valentines-day` Valentine's Day day of week and countdown, plus gifts for him and for her by kind (small token, experience, keepsake; added 18 Dec 2026) | when is valentines day (22,200), valentines gifts for him (5,400) | 10 Dec 2026 |
| `/christmas-countdown` Christmas countdown | days until christmas (14,800) | 10 Dec 2026 |
| `/bank-holidays` UK bank holidays this year and next, by nation, with countdown and long weekends | bank holidays 2027 (40,500) | 15 Dec 2026 |
| `/calendar` UK calendar for this year and next, with bank holidays, occasions, clock changes, working days, printable PDFs, and a tool to add your own birthdays and anniversaries (print or one .ics file) | 2027 calendar uk (4,400) | 28 Dec 2026 |
| `/widget` Countdown box for other websites: picker, preview, copyable iframe code for every occasion (boxes at `/embed/<key>`, noindex) | For outreach and links, not a search target | 28 Dec 2026 |
| `/birthday` What day was I born: weekday, Monday's child rhyme line, next birthday, birthstone, birth flower and star sign for any date from 1900, with gifts for each; tables by month, star sign and weekday. Data in `tools/birthday.py` | what day was i born (1,000) | 29 Dec 2026 |
| `/mr-and-mrs-questions` 72 questions with a picker and printable list | mr and mrs questions (5,400), mr and mrs game (1,300), mr and mrs questions for hen do (1,000) | 27 Dec 2026 |
| `/hen-party-games` 15 games with a filter, 12 dares and 12 bride questions | hen party games (6,600), hen do games (6,600), hen do dares (320), hen do quiz (260) | 27 Dec 2026 |
| `/hen-party-bingo` Bingo card maker, printed two to a page | hen party bingo (480), hen do bingo (480) | 27 Dec 2026 |
| `/about`, `/privacy`, `/404.html` | n/a | 10 Dec 2026 |
| `/printables/*.pdf` Printable anniversary and birthstone charts | n/a | 10 Dec 2026 |

## Content backlog (build in this order)

Reordered 11 December 2026 by season, from the traffic plan (`seo/traffic-plan.md` in the project files, codes T1 to T17), approved by Ace. Earlier codes refer to `seo/traffic-growth-ideas.md`. UK monthly searches and keyword difficulty (KD) from Semrush. Items with "due by" must be live by that date; items marked "not before" wait until then.

The Tuesday weekly run takes the first undone item here. The Friday run (until 5 March 2027) takes the first undone item in "Seasonal queue" below. When that has nothing ready it may take an undone tool from this list (items 3 and 4), but never a gift guide: guides stay at one a week and belong to Tuesday (Ace, 26 Dec 2026).

1. Done 15 Dec 2026. UK bank holidays (`/bank-holidays`) (T2): "bank holidays 2027" 40,500, KD 13, peaking November to January. Every bank holiday for this year and next for England and Wales, Scotland and Northern Ireland, read from `tools/bank-holidays.json` (the GOV.UK feed, saved weekly by `.github/workflows/bank-holidays.yml`; never typed in, and never fetched from gov.uk during the build, which cannot reach it). If the file is missing, run that workflow by hand first. Include any one-off bank holidays the feed lists, with its notes, a countdown to the next one, "add to calendar", and a short long-weekend and Easter gifts section. Build it in the occasions style.
2. Done 22 Dec 2026. Birth flower finder (`/birth-flowers`): birth flower by month, 590, KD 24. Include sections on flower meanings (1,900, KD 21) and "month flowers" (1,000, KD 13) on the same page, not separate pages (C7).
3. Done 29 Dec 2026. Birthday profile tool (`/birthday`) (B2): enter a date, get the day of the week born, birthstone, birth flower and star sign, with gifts for each. "what day was i born" 1,000, KD 43. Needs item 2 first.
4. Milestone birthday gift finder (`/milestone-birthday-gifts`) (B3): ONE tool page, pick an age (18, 21, 30, 40, 50, 60, 70, 80), see ideas and any UK traditions. 60th 14,800, 18th 12,100, 40th, 50th and 70th 8,100 each, KD 16 to 26. Do not make one page per age.
5. Baby shower gifts (`/baby-shower-gifts`) (T5): 18,100, KD 21. What a UK baby shower is, what to bring, and gift ideas.
6. Wedding gifts (`/wedding-gifts`) (T5): 14,800, KD 21. UK wedding gift list etiquette and gift ideas. No made-up spending figures.
7. Engagement gifts (`/engagement-gifts`) (T5): 12,100, KD 28.
8. Teacher gifts (`/teacher-gifts`) (T5): 9,900, KD 27, end of term in July. Due by 15 May 2027.
9. Graduation gifts (`/graduation-gifts`) (T5): 12,100, KD 22, June and July. Due by 15 May 2027.
10. Personalised dog gifts guide (`/personalised-dog-gifts`): 2,400, KD 11. Start of the pets section.
11. Pet lover gift guides (C6): gifts for cat lovers (1,900, KD 19), gifts for dog lovers (1,900, KD 23), personalised cat gifts (590, KD 8). One a week.
12. Cat years and dog years calculators (`/cat-years`, `/dog-years`): 12,100 and 9,900 searches. Confirmed by Rhys on 10 Dec 2026. Build them after the pet gift guides (items 10 and 11) and link each one prominently to those guides. Use "dog age calculator" (2,400) wording on the dog page. No health advice.
13. Life event gift guides, one a week: christening gifts (12,100, KD 22) (C3), new home gifts (9,900, KD 18) (C2), thank you gifts (8,100, KD 14) (T5), new baby gifts (8,100, KD 28) (T5), retirement gifts (8,100, KD 17) (C4), get well soon gifts (4,400, KD 12) (T5), leaving gifts (3,600, KD 17) (T5), gifts for grandparents (3,600, KD 10) (C5). Each needs real information, such as UK traditions, not just a product list.
14. Anniversary year guides, by volume (C1): golden 50th (4,400), ruby 40th (3,600), paper 1st (2,900), silver 25th (2,400), pearl 30th (2,400), tin 10th (1,900), wood 5th (880). All KD 9 to 24. One a week.
15. Diwali and Eid dates with gift sections (`/diwali`, `/eid`) (T6): 18,100 (KD 26) and 90,500 (KD 46). Due by 1 September 2027. Eid dates depend on the moon being sighted: say "expected" and explain why. Check every date against a reliable source when building.
16. Secret Santa picker (`/secret-santa`) plus a Secret Santa ideas section (4,400, KD 14) (C8): due by 1 October 2027.
17. Parked: star sign dates (27,100) and Chinese zodiac (22,200), KD 66 to 75. Too hard for now; star sign can be a section of item 3.
18. Gifts by interest guides, one a week (requested by Ace, 27 Dec 2026; Semrush UK, same date): gifts for walkers (1,000, KD 9), gifts for bakers (1,300, KD 12), gifts for new parents (1,900, KD 16), gifts for gardeners (3,600, KD 22).
    - Gifts for new parents covers presents for the parents themselves. Baby presents belong in the new baby gifts guide (item 13).
    - A guide can include a comparison table, such as secateurs in the gardeners guide. Take the facts from manufacturers' published specifications, link any published expert test it mentions, and say plainly that we have not tested the products.
    - Never use Amazon customer reviews or star ratings, copied, summarised or reworded. The Amazon Associates policies forbid it. Show no prices.

### Seasonal queue (Friday run, 18 December 2026 to 5 March 2027)

The Monday run on 28 December 2026 brought items 3, 5 and 7 forward and built them back to back (Ace, 26 Dec 2026). The Friday run carries on with whatever is not marked done.

Upgrades to existing pages and date pages that must beat their search peak. An upgrade changes the existing page and its data file; it does not add a new page or a new TOOLS entry. Keep the page's URL.

1. Done 18 Dec 2026. Valentine's Day upgrade (`/valentines-day`) (T4): gift ideas for him and for her ("valentines gifts for him" 5,400, KD 21), split by budget type (small token, experience, keepsake) without prices. Due by 10 January 2027.
2. Done 25 Dec 2026. Easter 2027 (`/easter`) (T3): "when is easter 2027" 33,100, KD 49. Easter Sunday date for the next five years and the last two, calculated with the existing `easter()` rule, Good Friday and Easter Monday, a countdown and Easter gifts. Due by 15 January 2027.
3. Done 28 Dec 2026. Mother's Day upgrade (`/mothers-day`) (T4): "mothers day gifts" 27,100, KD 36; "mothers day 2027" 9,900, KD 25. Gift ideas by who it is from and for (from the children, for a new mum, for a grandmother, for a mum who has everything), a "what to write in a Mother's Day card" section (390, KD 11) with short message ideas, and why the UK date differs from the US one. Due by 15 January 2027.
4. Done 1 Jan 2027. Pancake Day (`/pancake-day`) (T3): "when is pancake day" 40,500, KD 35. Shrove Tuesday dates (47 days before Easter Sunday) for the next five years and the last two, a countdown, and a small kitchen gifts section. Due by 22 January 2027.
5. Done 28 Dec 2026. Mother's Day search data page (`/mothers-day-searches`) (T10, J14): "What the UK searches for before Mother's Day", from Semrush UK figures (phrase_these, cheap), with the date the figures were taken, a chart drawn as SVG, the table in HTML and a CSV download. Only figures from Semrush, each labelled as a Semrush estimate. Due by 25 January 2027.
6. Anniversary card messages (T7): "what to write in an anniversary card" 720, KD 19. A few short message ideas for each milestone year (1st, 5th, 10th, 25th, 40th, 50th, 60th), shown in the anniversary finder result and in the full list. No new page.
7. Done 28 Dec 2026, with no visitor counting in the boxes. Countdown widget (`/widget`) (T12, D2): a small embeddable "days until" box for Christmas, Mother's Day and the other occasions in `OCCASIONS`, for schools, nurseries, churches and parent blogs. A page that explains it and gives the copy-and-paste code for each occasion (an iframe to a tiny page under `/embed/`, so no outside script runs on their site), with a plain "Paper to Pearl" credit link that carries rel="nofollow". The embed pages get `noindex`. No tracking beyond GoatCounter's usual count. Due by 31 January 2027, so the T20 outreach emails can offer it before Mother's Day.
8. Father's Day upgrade (`/fathers-day`) (T4): "fathers day gifts" 22,200, KD 22. Same shape as the Mother's Day upgrade. Not before 1 February 2027 (Father's Day is 20 June 2027).

### Bigger tools and data pages (Monday run, one a month)

**January 2027 is already done (item 1), so skip this section on 4 January 2027.** Built on the first Monday of each month, first undone item first. These are the pages most likely to earn links, so each needs something other sites can cite or use. They are tools or data pages, never gift guides. When the list is empty, the Monday run picks the next one itself: UK data or a useful tool on gifts and occasions, a source that allows reuse, and a Semrush UK check first. It adds the idea here with its figures before building it.

1. Done 28 Dec 2026, a week early. **This is January 2027's item: the Monday run on 4 January 2027 builds nothing from this list.** The next item is number 2, on 1 February 2027. UK year calendar (`/calendar`): "2027 calendar uk" 4,400, KD 17, peaking November to January (Semrush, 26 Dec 2026). This year and next, with bank holidays from `tools/bank-holidays.json` and the occasions from `OCCASIONS`, a printable PDF, and a tool to add your own birthdays and anniversaries and download them all as one .ics file with reminders. Everything typed in stays in the browser. Link to `/bank-holidays` for the detail by nation; do not repeat that page. Due 4 January 2027.
2. How common is your birthday (`/common-birthdays`): "most common birthday" 2,400, KD 20; "most popular birthday uk" 210, KD 13. Pick a date, see how it ranks out of 366, with a heat map of the year, the full table and a CSV. Data: Office for National Statistics daily births, England and Wales, 1995 to 2016, Open Government Licence v3.0, credited on the page, always described as England and Wales and never as the whole UK. The cloud cannot reach ons.gov.uk, so a one-off GitHub Action saves the file to `tools/`. Due 1 February 2027.
3. When the UK starts looking for gifts (`/gift-search-calendar`): Semrush UK monthly trend for each main occasion, showing the month searches start to climb and the month they peak, as an SVG chart, table and CSV, all labelled as Semrush estimates with the date taken. Aimed at journalists more than searchers. Different from `/mothers-day-searches`, which covers one occasion in depth. Due 1 March 2027.

### Page review log (Monday run)

One or two live pages a week, longest since last review first. A page added in the last 14 days waits. Record the date and what changed in a few words.

"Fact-check only" rows are from a one-off pass on 28 December 2026 that did not compare the page with what ranks on Google. Those pages still count as never reviewed for the weekly run, which does the full comparison.

| Page | Last reviewed | What changed |
|---|---|---|
| `/` | 28 Dec 2026 (full review) | Added what ranking pages had and ours lacked: gifts for the 16th to 19th and 21st to 29th (American lists, `BETWEEN` in `anniversaries.py`), where the lists come from, and how to ask for a message from the King (GOV.UK). Linked `/calendar`. Earlier the same day: corrected the 4th (linen is not a US-only difference), the 10th (tin is soft) and the 14th (ivory sales have exemptions), and added UK alternatives for the 1st, 2nd, 8th and 9th |
| `/birthstones` | 28 Dec 2026 (full review) | Added meanings, hardness and whether each stone suits an everyday ring (`WEAR` in `birthstones.py`), and how UK and US lists differ. Linked `/birth-flowers`. Earlier the same day: corrected which months have three stones; added when tanzanite, citrine and spinel joined the list |
| `/birth-flowers` | 28 Dec 2026 (fact-check only) | White rose and honeysuckle meanings corrected; daffodil is a national emblem of Wales |
| `/easter` | 28 Dec 2026 (fact-check only) | "Most" Orthodox churches; dates and shop rules confirmed |
| `/valentines-day` | 28 Dec 2026 (fact-check only) | Removed unsupported claims about how people shop |
| `/christmas-countdown` | 28 Dec 2026 (fact-check only) | Corrected the weekend bank holiday rule |
| `/fathers-day` | 28 Dec 2026 (fact-check only) | Nothing needed fixing |
| `/bank-holidays` | 28 Dec 2026 (fact-check only) | Nothing needed fixing; 2027 Scottish dates match mygov.scot |
| `/mr-and-mrs-questions` | 28 Dec 2026 (fact-check only) | Nothing needed fixing |
| `/hen-party-games` | 28 Dec 2026 (fact-check only) | Nothing needed fixing |
| `/hen-party-bingo` | 28 Dec 2026 (fact-check only) | Nothing needed fixing |

Done 10 Dec 2026 from the competitor comparison (`seo/competitor-comparison.md` in the project files): F1 to F7, F9, G1 to G5. H1 (product photos from the notonthehighstreet Awin feed) built 11 Dec; live once the NOTHS_FEED_URL secret is added. F8, G6 not doing.

Done 10 Dec 2026: occasion countdowns (B1), share images (A1), self-hosted fonts (A2), breadcrumbs (A3), clean URLs (A4), automatic related links (A5), shareable finder links (A6), IndexNow (A7), RSS feed and pin images (D1), printable charts (D3).

Check search volume in Semrush (UK database, `phrase_these`, cheap) before adding anything not on this list.

### Party pages: getting visitors (27 Dec 2026)

- **Outreach (fortnightly task):** offer the bingo maker and the Mr and Mrs questions to UK wedding and hen party blogs, bridesmaid advice pages, venues and accommodation that take hen groups. Offer the free pages only, never the paid kit.
- **Next free pages, one at a time, after checking the first three get impressions:** baby shower games (9,900, KD 18; pair it with `/baby-shower-gifts`), stag do games (590, KD 15), engagement party games (210, KD 7; could be a section of `/engagement-gifts`).
- **Check on 27 January and 27 March 2027:** impressions and clicks for the three pages in the Search Console report. If there are no Google clicks by 27 March, build no more party pages.

## Rules for content

- **Be honest about AI.** The About page says the site is made with AI. Never invent authors, experts, reviews, testimonials, prices, ratings or statistics. Missing facts become placeholders or are left out.
- **No scaled content.** Every page must do something different: a tool, or a guide that adds real information. No near-duplicate pages for search variations. Pace: tools can go faster, guides about one a week.
- **Accuracy.** Traditions vary between sources, so show the common alternatives instead of picking one silently. UK spellings and UK lists first.
- **Writing style:** plain, friendly, direct British English. Never use em dashes or en dashes. Avoid AI writing tells (forced groups of three, "not X but Y", inflated significance, filler closers).
- **Names:** never use "Lord Libidan" or "Rhys Turton" publicly on the site or in promotion. The Amazon tag is the one exception Rhys approved.
- **Health and money advice:** none. No pet food, medication or health calculators.
- **Images:** original illustrations only, drawn in `tools/art.py` in the same flat style. No photos or images copied from other sites, shops or image searches. One exception, approved by Ace on 10 Dec 2026 (H1): notonthehighstreet product photos from its Awin product feed, shown as "Examples at notonthehighstreet" next to the gift ideas. They are hotlinked from Awin's image URLs (never downloaded into the repository), link to the product with the feed's tracked link, and show no prices. `tools/products.py` matches them weekly through `.github/workflows/products.yml`, which needs the repository secret `NOTHS_FEED_URL`. No Amazon product images: Amazon's rules forbid storing or caching them. Second exception, approved by Ace on 11 Dec 2026 (V1 to V9): free-licence stock photos from Unsplash or Pexels only, listed in `tools/photos.json` (source URL, page, photographer, alt text). `.github/workflows/photos.yml` downloads them into `img/photos/` (800 and 1600 wide) when that file changes, because the build server cannot reach those sites. Credit every photographer on the About page (the build does this from `photos.json`). No other stock sites, no AI generated photos.
- **Design (no AI template look, set 10 Dec 2026):** white background, Source Serif 4 for headings and Public Sans for text. Brand colour plum #5B2D6B (buttons, links, the hero band). Each anniversary material and birthstone has its own colour in `COLOURS` (anniversaries.py) or the stone hex, used as a light tint on its row and panel; keep tints away from cream or beige. Do not add: eyebrow or pill labels above headings, italic words in headlines, cream backgrounds, everything boxed in cards, rows of three icon cards, arrows on buttons, sparkle icons, glows, coloured left borders, numbered sections, fade-in on scroll, dithering, made-up stats, or very short fragment sentences. Lists and dividers instead of cards; one panel for each interactive tool is fine. Avoid the words "real" and "quiet" as filler. Every section heading needs clear space above it (88px between sections, 56px before a heading inside a section; see the end of style.css).
- **Accessibility:** real buttons and links, labels, colour contrast 4.5:1, works at phone width.
- **Answer first, readable without JavaScript (J3, J4):** a tool page's first sentence answers the search itself, built from the data (for example "Each month has a main birthstone: January garnet, ..."), not "Pick a month to see...". Every tool also writes its full set of answers into the page HTML as a plain `<table>`, plus one worked example in a sentence (for example "Someone born on 3 May 1990 was born on a Thursday, their birthstone is emerald..."), so Google and AI tools can read and quote it without running the finder. `tools/check.mjs` fails a tool page with no table.
- **Testing before every push (J6):** run `python3 tools/build.py`, then `node tools/check.mjs`. It must end with "All checks passed"; if it prints any FAIL line, fix it and run it again, and never push while it fails. It checks every page loads with no JavaScript errors at phone and desktop width, no sideways scroll, one h1, title, description, canonical, no dashes, no broken internal links or anchors, affiliate tags and rel on every shop link, labels on form controls, an answers table on tool pages, and Lighthouse accessibility and SEO scores. WARN lines (sites that block link checkers, Lighthouse unable to run) do not stop a push but go in the summary. Also check by hand that the new tool works for at least two inputs.
- **Sitemap dates (J9):** `tools/lastmod.json` records each page's content hash and the date it last changed; the build updates it. Commit it with the pages. Do not edit it by hand.

## Automation

- **Weekly content task** (scheduled, runs in the cloud): adds the next backlog item, rebuilds, tests and pushes to `main`, updates this file's tables, then sends Rhys a short summary.
- **Friday seasonal task** (scheduled, Fridays 18 December 2026 to 5 March 2027, approved by Ace 11 Dec 2026, T17): takes the first undone item in "Seasonal queue", or a tool (never a guide) from the main backlog when the queue is empty. Same build, test and push rules as the weekly task. Mark items done in the queue with the date.
- **Monday spare allowance run** (scheduled, Mondays 18:53 UK, approved by Ace 26 Dec 2026): uses what is left of Ace's weekly Claude allowance before it resets at midnight. Builds the seasonal items brought forward, then on the first Monday of the month one item from "Bigger tools and data pages", then reviews one or two live pages (facts, comparison with what ranks, fixes). Pushes each piece separately and starts nothing new after 22:30. Adds no gift guides.
- **Search Console report** (T8, approved by Ace 11 Dec 2026): `.github/workflows/gsc.yml` runs `tools/gsc.py` on the 1st of each month and keeps the last 28 days of pages and queries, plus GoatCounter visits and shop click events (`tools/goatcounter.py`, secret `GOATCOUNTER_TOKEN`, T18), as the `gsc-report` workflow artifact (90 days, nothing committed). Needs the repository secret `GSC_SERVICE_ACCOUNT_KEY`. Search Console's Add user refused the new service account (Google bug, Dec 2026), so the account verifies the domain itself with a DNS TXT record through `.github/workflows/gsc-verify.yml` (`tools/gsc_verify.py`, steps token then verify); keep that TXT record at 123-reg. A monthly Claude task reads it and tunes titles and descriptions for pages with impressions but few clicks.
- **Bluesky** (T15, approved by Ace 11 Dec 2026): `.github/workflows/bluesky.yml` runs `tools/bluesky.py` daily at 08:40 UTC. It posts each new page in `feed.xml` and countdowns to every occasion in `OCCASIONS` (4, 2 and 1 weeks before and the day before), at most two posts a run, with the page's share card. `tools/bluesky.json` records what it posted; do not edit it by hand. Uses Ace's existing account through the secrets `BLUESKY_HANDLE` and `BLUESKY_APP_PASSWORD` (an app password). By-hand steps: status, setup (name, bio, pictures), handle (switch to papertopearl.co.uk once the `_atproto` TXT record is in place).
- **Journalist requests** (T11): `.github/workflows/journo.yml` runs `tools/journo.py` every four hours. It searches Bluesky for #journorequest and similar posts about gifts and occasions and opens a GitHub issue labelled `journo-request` for each new one, which emails the owner. Ace answers them himself as "Ace Roberts" from hello@papertopearl.co.uk and closes the issue.
- **Competition finder** (separate strand of the same experiment): runs Mondays and Thursdays.

## Still to do (Ace)

- Search Console API access for the monthly report (T8): add the service account as a Restricted user (in progress, see the traffic plan).
- Choose the address outreach emails come from (see the traffic plan, "Ace's list").
- ICO data protection fee self-assessment.
- Later, optionally: Google AdSense once the site has traffic (needs the owner's identity and tax details).

## Done by Ace

- HTTPS enforced, Search Console verified and sitemap submitted (10 Dec 2026).
- papertopearl.co.uk added to the Amazon Associates website list (10 Dec 2026).
- Bing Webmaster Tools set up from Search Console (11 Dec 2026).
- GoatCounter analytics at papertopearl.goatcounter.com (10 Dec 2026), script on every page.
- Repository secrets AWIN_API_TOKEN and NOTHS_FEED_URL added (11 Dec 2026).

## Budget

Seed money available: under £100. Spent so far: domain, £20.
