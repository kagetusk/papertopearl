"""UK gift occasions: how each date is worked out, page copy and gift ideas.

Dates are calculated, never typed in, so the pages stay right every year.
Gift tuples are (label, shop, search term), the same as anniversaries.py.
"""
import datetime

from easter_page import EASTER


def easter(year):
    """Western (Gregorian) Easter Sunday, anonymous Gregorian algorithm."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return datetime.date(year, month, day)


def orthodox_easter(year):
    """Orthodox Easter Sunday: the Julian calendar rule, given as a Gregorian date (right for 1900 to 2099)."""
    d = (19 * (year % 19) + 15) % 30
    e = (2 * (year % 4) + 4 * (year % 7) - d + 34) % 7
    month, day = divmod(d + e + 114, 31)
    return datetime.date(year, month, day + 1) + datetime.timedelta(days=13)


def paschal_moon(year):
    """The church's calculated full moon that Easter Sunday follows (Gregorian tables)."""
    a, b = year % 19, year // 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    if h == 29 or (h == 28 and a > 10):
        h -= 1
    return datetime.date(year, 3, 21) + datetime.timedelta(days=h)


def last_sunday_in_march(year):
    """The day British Summer Time starts."""
    d = datetime.date(year, 3, 31)
    return d - datetime.timedelta(days=(d.weekday() + 1) % 7)


def mothering_sunday(year):
    """UK Mother's Day: the fourth Sunday of Lent, three weeks before Easter Sunday."""
    return easter(year) - datetime.timedelta(days=21)


def nth_sunday(year, month, n):
    d = datetime.date(year, month, 1)
    d += datetime.timedelta(days=(6 - d.weekday()) % 7)
    return d + datetime.timedelta(weeks=n - 1)


def fathers_day(year):
    """UK Father's Day: the third Sunday in June."""
    return nth_sunday(year, 6, 3)


def us_mothers_day(year):
    return nth_sunday(year, 5, 2)


OCCASIONS = [
    {
        "key": "mothers-day",
        "name": "Mother's Day",
        "short": "Mother's Day",
        "date": mothering_sunday,
        "accent": "#C25B78",
        "title": "When Is Mother's Day {year} in the UK? Date and Countdown",
        "description": "Mother's Day in the UK is on {date_long}. See the UK date for the next five years, a live countdown and gift ideas for mum.",
        "h1": "When is Mother's Day {year} in the UK?",
        "answer": "Mother's Day (Mothering Sunday) in the UK is on <strong>{date_long}</strong>.",
        "rule": "In the UK, Mother's Day is Mothering Sunday: the fourth Sunday of Lent, which is always exactly three weeks before Easter Sunday. Easter moves every year, so Mother's Day moves with it and can fall anywhere from early March to early April.",
        "extra": [
            ("Why the UK date is different from the US",
             "The US, Canada, Australia and many other countries celebrate Mother's Day on the second Sunday in May. If your mum lives abroad, check which date she goes by. The UK and Ireland both use Mothering Sunday."),
            ("Where Mothering Sunday comes from",
             "It grew out of an older church custom of returning to your home or \"mother\" church in the middle of Lent. Over time it became a day for visiting and thanking mothers, and later took on the Mother's Day name."),
        ],
        "show_us": True,
        "gifts": [
            ("Flowers delivered", "noths", "mothers day flowers"),
            ("Personalised gifts for mum", "noths", "personalised mum gift"),
            ("Afternoon tea gifts", "noths", "afternoon tea gift"),
            ("Birthstone jewellery", "noths", "birthstone necklace"),
            ("Pamper gift sets", "amazon", "pamper gift set for women"),
            ("Mother's Day cards", "amazon", "mothers day card"),
        ],
        "related_note": "Her birthstone makes an easy personal touch.",
    },
    {
        **EASTER,
        "date": easter,
        # Date table columns after the year: (heading, rule).
        "columns": [
            ("Good Friday", lambda y: easter(y) - datetime.timedelta(days=2)),
            ("Easter Sunday", easter),
            ("Easter Monday", lambda y: easter(y) + datetime.timedelta(days=1)),
            ("Orthodox Easter", orthodox_easter),
        ],
        # Extra dates for the page copy, on top of {year} and {date_long}.
        "dates": {
            "good_friday": lambda y: easter(y) - datetime.timedelta(days=2),
            "easter_sunday": easter,
            "easter_monday": lambda y: easter(y) + datetime.timedelta(days=1),
            "full_moon": paschal_moon,
        },
        "clocks_change": lambda y: easter(y) == last_sunday_in_march(y),
    },
    {
        "key": "fathers-day",
        "name": "Father's Day",
        "short": "Father's Day",
        "date": fathers_day,
        "accent": "#2F5FA7",
        "title": "When Is Father's Day {year} in the UK? Date and Countdown",
        "description": "Father's Day in the UK is on {date_long}. See the UK date for the next five years, a live countdown and gift ideas for dad.",
        "h1": "When is Father's Day {year} in the UK?",
        "answer": "Father's Day in the UK is on <strong>{date_long}</strong>.",
        "rule": "Father's Day in the UK is always the third Sunday in June, so it falls somewhere between 15 and 21 June.",
        "extra": [
            ("Is it the same date in other countries?",
             "The US, Canada and Ireland use the same third Sunday in June. Australia and New Zealand celebrate on the first Sunday in September, so check if your dad lives there."),
        ],
        "show_us": False,
        "gifts": [
            ("Personalised gifts for dad", "noths", "personalised dad gift"),
            ("Beer and gin gifts", "noths", "beer gift set"),
            ("Engraved wallets", "noths", "engraved wallet"),
            ("Gardening gifts", "noths", "gardening gift"),
            ("Grooming kits", "amazon", "mens grooming kit"),
            ("Father's Day cards", "amazon", "fathers day card"),
        ],
        "related_note": None,
    },
    {
        "key": "valentines-day",
        "name": "Valentine's Day",
        "short": "Valentine's Day",
        "date": lambda y: datetime.date(y, 2, 14),
        "accent": "#B0153A",
        "title": "When Is Valentine's Day {year}? Date, Countdown and Gift Ideas",
        "description": "Valentine's Day {year} is on {date_long}. See the day of the week for the next five years, a countdown, and gift ideas for him and for her.",
        "h1": "When is Valentine's Day {year}?",
        "answer": "Valentine's Day {year} is on <strong>{date_long}</strong>.",
        "rule": "Valentine's Day is always 14 February. The day of the week changes each year, which is worth knowing if you're booking a table or a weekend away.",
        "extra": [
            ("Is Valentine's Day only for couples?",
             "No. Some people send cards to friends, or celebrate \"Galentine's Day\" with female friends on 13 February, and some children swap cards at school."),
        ],
        "show_us": False,
        "gifts": [
            ("Personalised couple gifts", "noths", "personalised couple gift"),
            ("Red roses delivered", "noths", "red roses delivery"),
            ("Love letter and memory books", "noths", "personalised love book"),
            ("Chocolate gifts", "noths", "luxury chocolate gift"),
            ("Jewellery for her", "amazon", "valentines necklace for her"),
            ("Gifts for him", "amazon", "valentines gift for him"),
        ],
        "related_note": "If it's also near your wedding anniversary, the anniversary finder gives you a theme.",
        # Gift guide by who it's for and kind of gift (T4, "valentines gifts for him"). No prices, on purpose:
        # shop prices change, and the three kinds describe the gift, not a spend.
        "guide_intro": ("These ideas are sorted into three kinds. A small token is something to open on "
                        "the day, like flowers, chocolates or a card with a little extra. An experience is time spent "
                        "together, booked or planned at home. A keepsake is something personal that lasts, often "
                        "engraved or printed with a name, a date or a place. Many of these ideas suit "
                        "anyone, so it's worth looking at both lists."),
        "guides": [
            ("him", "Valentine's gifts for him", [
                ("Small tokens", [
                    ("Personalised keyrings", "noths", "personalised keyring for him"),
                    ("Chocolate or sweet gifts", "noths", "chocolate gift for him"),
                    ("Gin gift sets", "noths", "gin gift set"),
                    ("Funny Valentine's cards", "amazon", "funny valentines card for him"),
                ]),
                ("Experiences", [
                    ("Experience days for two", "noths", "experience day for two"),
                    ("Whisky and gin tasting sets", "noths", "whisky tasting set"),
                    ("Date night boxes", "noths", "date night box"),
                ]),
                ("Keepsakes", [
                    ("Engraved wallets", "noths", "engraved wallet"),
                    ("Star map prints of a special night", "noths", "star map print"),
                    ("Engraved watches", "amazon", "engraved watch for men"),
                ]),
            ]),
            ("her", "Valentine's gifts for her", [
                ("Small tokens", [
                    ("Red roses delivered", "noths", "red roses delivery"),
                    ("Luxury chocolates", "noths", "luxury chocolate gift"),
                    ("Candle gift sets", "noths", "luxury candle gift set"),
                ]),
                ("Experiences", [
                    ("Spa days for two", "noths", "spa day for two"),
                    ("Afternoon tea for two", "noths", "afternoon tea for two"),
                    ("Date night boxes", "noths", "date night box"),
                ]),
                ("Keepsakes", [
                    ("Birthstone necklaces", "noths", "birthstone necklace"),
                    ("Personalised love books", "noths", "personalised love book"),
                    ("Personalised map prints", "noths", "personalised map print"),
                    ("Engraved bracelets", "amazon", "engraved bracelet for women"),
                ]),
            ]),
        ],
    },
    {
        "key": "christmas-countdown",
        "name": "Christmas",
        "short": "Christmas",
        "date": lambda y: datetime.date(y, 12, 25),
        "accent": "#2E7D4F",
        "title": "How Many Days Until Christmas? Live UK Countdown",
        "nav": "Christmas countdown",
        "description": "A live countdown to Christmas Day, {date_long}, with the days of the week for Christmas Eve, Christmas Day and Boxing Day for the next five years.",
        "h1": "How many days until Christmas?",
        "answer": "Christmas Day is on <strong>{date_long}</strong>.",
        "rule": "Christmas Day is always 25 December, with Christmas Eve on the 24th and Boxing Day on the 26th. When Christmas Day or Boxing Day falls on a weekend, its bank holiday moves to the Monday or Tuesday after.",
        "extra": [
            ("When should I post Christmas cards and presents?",
             "Royal Mail publishes its last recommended posting dates each autumn, and they change every year. Check its website before you send anything, especially to addresses abroad."),
        ],
        "show_us": False,
        "christmas_table": True,
        "gifts": [
            ("Personalised Christmas baubles", "noths", "personalised christmas bauble"),
            ("Stocking fillers", "noths", "stocking fillers"),
            ("Christmas Eve boxes", "noths", "christmas eve box"),
            ("Advent calendars", "amazon", "advent calendar"),
            ("Christmas jumpers", "amazon", "christmas jumper"),
            ("Secret Santa gifts", "amazon", "secret santa gifts under 10"),
        ],
        "related_note": None,
    },
]
