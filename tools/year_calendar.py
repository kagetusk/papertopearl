"""UK year calendar page (/calendar): the marked dates, working days, page copy and gift ideas.

Bank holidays come from tools/bank-holidays.json (through holidays.load()) and occasions from OCCASIONS,
so nothing here types a date in. build_calendar() in tools/build.py turns this into the page and the PDFs.
Gift tuples are (label, shop, search term), the same as anniversaries.py.
"""
import calendar
import collections
import datetime

import holidays
from occasions import OCCASIONS, last_sunday_in_march

MONTH_NAMES = list(calendar.month_name)[1:]
WEEKDAYS = list(calendar.day_name)

# What an occasion is called on its day, where its page name isn't quite that.
DAY_NAMES = {"easter": "Easter Sunday", "christmas-countdown": "Christmas Day"}

# Holidays that stay on their own date when the day off work moves to a weekday.
FIXED = {"New Year's Day": (1, 1), "St Patrick's Day": (3, 17), "St Andrew's Day": (11, 30),
         "Christmas Day": (12, 25), "Boxing Day": (12, 26)}


def last_sunday_in_october(year):
    """The day British Summer Time ends."""
    d = datetime.date(year, 10, 31)
    return d - datetime.timedelta(days=(d.weekday() + 1) % 7)


def key_dates(year, where_text):
    """[(date, kind, label)] for one year, in date order.

    kind is "bh" (bank holiday across the UK), "part" (bank holiday in part of the UK) or "day" (any other marked day).
    where_text turns a list of region names into plain words."""
    found = collections.OrderedDict()
    for key, name in holidays.REGIONS:
        for d, title, note, _ in holidays.load()[key]:
            if d.year == year:
                found.setdefault((d, title, note), []).append(name)
    out, names = [], set()
    for (d, title, note), where in found.items():
        everywhere = len(where) == len(holidays.REGIONS)
        place = "" if everywhere else where_text(where)
        if "bank holiday" in title:
            label = title + (f" ({place})" if place else "")
        else:
            label = f"{title}: bank holiday" + (f" in {place}" if place else "")
        if note:
            label += f" ({note[0].lower() + note[1:]})"
        out.append((d, "bh" if everywhere else "part", label))
        names.add((d, title))
        if note and title in FIXED:
            names.add((datetime.date(year, *FIXED[title]), title))
            out.append((datetime.date(year, *FIXED[title]), "day", title))
    for o in OCCASIONS:
        d, title = o["date"](year), DAY_NAMES.get(o["key"], o["name"])
        if (d, title) not in names:
            out.append((d, "day", title))
    out.append((last_sunday_in_march(year), "day", "Clocks go forward an hour at 1am"))
    out.append((last_sunday_in_october(year), "day", "Clocks go back an hour at 2am"))
    rank = {"bh": 0, "part": 1, "day": 2}
    return sorted(set(out), key=lambda x: (x[0], rank[x[1]], x[2]))


def working_days(year):
    """{region key: [working days in each month]}: Monday to Friday, less that region's bank holidays."""
    data = holidays.load()
    out = {}
    for key, _ in holidays.REGIONS:
        off = {d for d, *_ in data[key]}
        out[key] = [sum(1 for n in range(1, calendar.monthrange(year, m)[1] + 1)
                        if datetime.date(year, m, n).weekday() < 5 and datetime.date(year, m, n) not in off)
                    for m in range(1, 13)]
    return out


SOURCES = [
    ("GOV.UK: UK bank holidays", "https://www.gov.uk/bank-holidays"),
    ("GOV.UK: when do the clocks change?", "https://www.gov.uk/when-do-the-clocks-change"),
    ("Google Calendar Help: import events", "https://support.google.com/calendar/answer/37118?hl=en-GB"),
]

# Page copy. {placeholders} are filled from the data by build_calendar().
FAQ = [
    ("Is {year} a leap year?", "{leap}"),
    ("When do the clocks change in {year}?",
     "In the UK the clocks go forward an hour at 1am on {bst_start} and back an hour at 2am on {bst_end}."),
    ("Are the dates I add saved?",
     "No. They stay in your browser while the page is open and disappear when you close or reload it. Nothing you "
     "type is sent to us. Download the calendar file or print your calendar before you leave."),
    ("Will the reminders come back every year?",
     "Yes. Each birthday or anniversary you add repeats every year in your own calendar until you delete it. "
     "Bank holidays and other UK dates are added once for each year shown here, because most of them move."),
]

GIFTS = [
    ("Personalised calendars", "noths", "personalised calendar"),
    ("Personalised diaries", "noths", "personalised diary"),
    ("Family planners", "noths", "family planner"),
    ("Birthday books", "amazon", "birthday and anniversary book"),
    ("Wall planners", "amazon", "wall planner"),
    ("Boxes of birthday cards", "amazon", "box of birthday cards assorted"),
]
