"""Mother's Day search data page (/mothers-day-searches): figures and copy.

tools/mothers_day_searches.csv is the Semrush export exactly as it came (phrase_these report, UK database),
taken on the date in TAKEN. "Search Volume" is Semrush's average monthly searches over 12 months. "Trends" is
its interest figure for each of those months, oldest first. They run from November 2025 to October 2026: the
peaks fall on Mother's Day (15 March 2026) and, for simnel cake, on Easter too (5 April 2026).
To refresh the page, replace the CSV, then change TAKEN and MONTHS. Nothing else is typed in.
"""
import csv
import datetime
import os

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mothers_day_searches.csv")
TAKEN = datetime.date(2026, 12, 28)
YEAR = 2026  # the Mother's Day these figures cover
MONTHS = ["Nov 2025", "Dec 2025", "Jan 2026", "Feb 2026", "Mar 2026", "Apr 2026", "May 2026", "Jun 2026",
          "Jul 2026", "Aug 2026", "Sep 2026", "Oct 2026"]
MARCH = MONTHS.index("Mar 2026")


def load():
    """[{term, volume, months, before, march, after}], most searched first. Shares are percentages of the 12 months."""
    out = []
    with open(FILE, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            months = [float(x) for x in r["Trends"].split(",")]
            assert len(months) == len(MONTHS), r["Keyword"]
            total = sum(months)
            before, march = (round(100 * x / total) for x in (sum(months[:MARCH]), months[MARCH]))
            out.append({"term": r["Keyword"], "volume": int(r["Search Volume"]), "months": months,
                        "before": before, "march": march, "after": 100 - before - march})
    return sorted(out, key=lambda r: (-r["volume"], r["term"]))


# Chart 1: kinds of present and treat. Simnel cake is left out because it is searched for at Easter as well.
KINDS = {"mothers day flowers": "Flowers", "mothers day cards": "Cards", "mothers day afternoon tea": "Afternoon tea",
         "mothers day hampers": "Hampers", "mothers day cake": "Cake", "mothers day chocolates": "Chocolates",
         "mothers day breakfast": "Breakfast", "mothers day crafts": "Crafts", "mothers day jewellery": "Jewellery",
         "mothers day plants": "Plants", "mothers day lunch": "Lunch"}

# Chart 2: how much of the searching is done before March starts.
EARLY = {"first mothers day gifts": "First Mother's Day gifts", "mothers day afternoon tea": "Afternoon tea",
         "mothers day crafts": "Crafts", "mothers day hampers": "Hampers", "mothers day jewellery": "Jewellery",
         "mothers day gifts": "Gifts", "mothers day cards": "Cards", "mothers day flowers": "Flowers",
         "mothers day messages": "Messages"}

SOURCES = [
    ("Semrush: what search volume means", "https://www.semrush.com/kb/683-search-volume"),
]
