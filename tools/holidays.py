"""UK bank holidays page: data helpers, page copy and gift ideas.

Every date comes from tools/bank-holidays.json, the GOV.UK feed saved weekly by
.github/workflows/bank-holidays.yml (tools/bank_holidays.py). Nothing here types a date in,
and the build never fetches gov.uk.
Gift tuples are (label, shop, search term), the same as anniversaries.py.
"""
import collections
import datetime
import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bank-holidays.json")

REGIONS = [
    ("england-and-wales", "England and Wales"),
    ("scotland", "Scotland"),
    ("northern-ireland", "Northern Ireland"),
]


def _clean(title):
    return title.replace("’", "'")


def load():
    """{region key: [(date, title, notes, one_off)]}, sorted by date.

    one_off is True for a title that appears in only one year of the feed (a jubilee, a coronation)."""
    if not os.path.exists(DATA_FILE):
        raise SystemExit("tools/bank-holidays.json is missing: run the bank holidays workflow first")
    with open(DATA_FILE, encoding="utf-8") as f:
        raw = json.load(f)
    out = {}
    for key, _ in REGIONS:
        events = raw[key]["events"]
        years = collections.defaultdict(set)
        for e in events:
            years[e["title"]].add(e["date"][:4])
        out[key] = sorted(
            (datetime.date.fromisoformat(e["date"]), _clean(e["title"]), e.get("notes", ""), len(years[e["title"]]) == 1)
            for e in events)
    return out


def long_weekends(events, year):
    """Runs of three or more days off in a row (weekends plus bank holidays) that start in this year."""
    hols = {d: t for d, t, _, _ in events}
    runs, run = [], []
    day = datetime.date(year, 1, 1) - datetime.timedelta(days=3)
    end = datetime.date(year, 12, 31) + datetime.timedelta(days=4)
    while day <= end:
        if day.weekday() >= 5 or day in hols:
            run.append(day)
        else:
            if len(run) >= 3 and any(d in hols for d in run) and run[0].year == year:
                runs.append((run[0], run[-1], [hols[d] for d in run if d in hols]))
            run = []
        day += datetime.timedelta(days=1)
    return runs


SOURCES = [
    ("GOV.UK: UK bank holidays", "https://www.gov.uk/bank-holidays"),
    ("mygov.scot: public and bank holidays in Scotland", "https://www.mygov.scot/scotland-bank-holidays"),
    ("Acas: bank holidays and Christmas", "https://www.acas.org.uk/checking-holiday-entitlement/bank-holidays-and-christmas"),
]

ACCENT = "#2F6F8F"

# Page copy. {placeholders} are filled from the data by build_bank_holidays().
HOW = [
    "England and Wales share one list. Scotland adds 2 January and St Andrew's Day (30 November), "
    "has its summer bank holiday on the first Monday in August instead of the last, and has no Easter Monday bank holiday. "
    "Northern Ireland follows the England and Wales list and adds St Patrick's Day (17 March) and the Battle of the Boyne (12 July).",
    "If a bank holiday lands on a Saturday or Sunday, a weekday takes its place. This substitute day is usually the "
    "following Monday. {sub_example}",
    "Scottish councils can also set local public holidays, which vary from town to town. They aren't in the lists here, "
    "so check with your council if you need them.",
]

GIFTS_INTRO = ("Easter gives England, Wales and Northern Ireland a four-day weekend, and Scotland three days. "
               "These gift ideas suit Easter and the other bank holiday weekends.")

ONE_OFF_INTRO = "The government sometimes adds an extra bank holiday for a national event. These are the one-off days in the GOV.UK list:"

FAQ = [
    ("How many bank holidays are there in {ay}?",
     "In {ay} England and Wales have {n_ew}, Scotland has {n_sc} and Northern Ireland has {n_ni}, counting substitute days."),
    ("When is the next bank holiday?",
     "The next bank holiday in England and Wales is {next_ew}. The countdown at the top of this page shows the next one for each part of the UK."),
    ("Do I get bank holidays off work?",
     "Not automatically. Whether you work on a bank holiday is up to your employer and your contract. Employers can count "
     "bank holidays as part of the statutory 5.6 weeks of paid holiday, or give them on top."),
]

GIFTS = [
    ("Easter egg gifts", "noths", "easter egg gift"),
    ("Easter hampers", "noths", "easter hamper"),
    ("Picnic sets", "noths", "picnic set"),
    ("Personalised weekend bags", "noths", "personalised weekend bag"),
    ("Garden games", "amazon", "garden games"),
    ("Family board games", "amazon", "family board games"),
]
