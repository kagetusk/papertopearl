"""Easter page (/easter): copy, sources and gift ideas.

No date is typed in here. tools/occasions.py adds the date rules and puts this in OCCASIONS, and
build_occasion() in tools/build.py fills the {placeholders} from the calculated dates.
Gift tuples are (label, shop, search term), the same as anniversaries.py.
"""

EASTER = {
    "key": "easter",
    "name": "Easter",
    "short": "Easter",
    "added": "2026-12-25",
    "blurb": "Good Friday, Easter Sunday and Easter Monday for the next five years, a live countdown and gift ideas.",
    "accent": "#6B7F1F",
    "title": "When Is Easter {year}? UK Dates, Countdown and Gifts",
    "description": "Easter Sunday {year} is on {date_long}. See Good Friday and Easter Monday dates for the next five years, a live countdown and Easter gift ideas.",
    "h1": "When is Easter {year}?",
    "answer": "Easter Sunday {year} is on <strong>{date_long}</strong>. Good Friday is {good_friday} and Easter Monday is {easter_monday}.",
    "rule": "Easter Sunday is the first Sunday after the first full moon on or after 21 March. If that full moon falls on a "
            "Sunday, Easter is the Sunday after it. Churches use a calculated full moon, which can differ slightly from the "
            "one in the sky. Easter Sunday can be any date from 22 March to 25 April.",
    "worked": "For example, the calculated full moon in {year} is on {full_moon}, so Easter Sunday is {easter_sunday}, "
              "Good Friday is {good_friday} and Easter Monday is {easter_monday}.",
    "clocks": "The clocks also go forward an hour that morning, because British Summer Time starts on the last Sunday in March.",
    "table_title": "Easter dates for the next five years",
    "extra": [
        ("Is Easter a bank holiday?",
         "Good Friday is a bank holiday across the UK. Easter Monday is a bank holiday in England, Wales and Northern "
         "Ireland, but not in Scotland. Easter Sunday isn't a bank holiday."),
        ("Are shops open on Easter Sunday?",
         "Large shops, meaning those over 280 square metres, have to close on Easter Sunday in England, Wales and "
         "Northern Ireland, with a few exceptions such as shops at airports and railway stations. Smaller shops can open. "
         "Scotland has no such rule. If you still need a present, buy it by the Saturday."),
        ("Why is Orthodox Easter on a different date?",
         "Most Orthodox churches work out Easter from the older Julian calendar. Their date is often later and sometimes the "
         "same, as the table shows. If you're buying for a Greek or another Orthodox family, check which date they keep."),
        ("Why do people give eggs at Easter?",
         "Eggs were one of the foods people weren't allowed during Lent, so eating one on Easter Sunday was a treat. "
         "English Heritage says Fry's sold the first English chocolate egg in 1873."),
    ],
    # Links to other pages here, written as HTML.
    "links_html": 'Every date for each part of the UK is on the <a href="/bank-holidays">UK bank holidays page</a>. '
                  '<a href="/mothers-day">Mother\'s Day in the UK</a> is always three weeks before Easter Sunday.',
    "show_us": False,
    "gifts": [
        ("Easter egg gifts", "noths", "easter egg gift"),
        ("Easter hampers", "noths", "easter hamper"),
        ("Personalised Easter baskets", "noths", "personalised easter basket"),
        ("Spring flowers delivered", "noths", "spring flowers delivery"),
        ("Egg hunt kits", "amazon", "easter egg hunt kit"),
        ("Easter cards", "amazon", "easter cards"),
    ],
    "related_note": None,
    # Words tools/products.py normally blocks that are fine in a product name for this page.
    "allow": {"child", "children", "kid", "baby"},
    "guide_intro": "Plenty of children get several chocolate eggs from different relatives, so there are ideas without "
                   "chocolate here too. They also help if you're buying for someone who can't have it.",
    "guides": [
        ("children", "Easter gifts for children", [
            ("Eggs and sweets", [
                ("Personalised Easter eggs", "noths", "personalised easter egg"),
                ("Easter sweet jars", "noths", "easter sweets jar"),
            ]),
            ("Without chocolate", [
                ("Bunny soft toys", "noths", "bunny soft toy"),
                ("Personalised egg hunt bags", "noths", "easter egg hunt bag"),
                ("Easter craft kits", "amazon", "easter craft kit for kids"),
                ("Easter story and picture books", "amazon", "easter books for children"),
            ]),
        ]),
        ("grown-ups", "Easter gifts for grown-ups", [
            ("Food and drink", [
                ("Luxury Easter eggs", "noths", "luxury easter egg"),
                ("Easter biscuits", "noths", "easter biscuits"),
                ("Vegan Easter eggs", "amazon", "vegan easter egg"),
            ]),
            ("For the home", [
                ("Easter wreaths", "noths", "easter wreath"),
                ("Easter tree decorations", "noths", "easter tree decorations"),
                ("Spring bulbs in pots", "noths", "spring bulbs gift"),
            ]),
        ]),
    ],
}

SOURCES = [
    ("Royal Museums Greenwich: when is Easter?", "https://www.rmg.co.uk/stories/time/when-easter"),
    ("GOV.UK: UK bank holidays", "https://www.gov.uk/bank-holidays"),
    ("GOV.UK: trading hours for retailers", "https://www.gov.uk/trading-hours-for-retailers-the-law"),
    ("nibusinessinfo.co.uk: Easter Sunday trading in Northern Ireland", "https://www.nibusinessinfo.co.uk/content/when-can-shops-open-easter-sunday-and-christmas-day-northern-ireland"),
    ("English Heritage: why do we have Easter eggs?", "https://www.english-heritage.org.uk/visit/inspire-me/blog/articles/why-do-we-have-easter-eggs/"),
]
EASTER["sources"] = SOURCES
EASTER["data_file"] = "tools/easter_page.py"
