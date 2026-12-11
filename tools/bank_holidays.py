"""Saves the GOV.UK bank holidays feed to tools/bank-holidays.json.

Run weekly by .github/workflows/bank-holidays.yml, because the build machines (and Claude's
scheduled runs) cannot reach gov.uk. The build reads only the saved file, never the web.
The file keeps the feed as GOV.UK publishes it: one entry per division
(england-and-wales, scotland, northern-ireland), each with a list of events
{title, date, notes, bunting}.
"""
import json
import os
import sys
import urllib.request

URL = "https://www.gov.uk/bank-holidays.json"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bank-holidays.json")

with urllib.request.urlopen(URL, timeout=30) as r:
    data = json.load(r)

for division in ("england-and-wales", "scotland", "northern-ireland"):
    events = data.get(division, {}).get("events", [])
    if len(events) < 20:
        sys.exit(f"{division}: only {len(events)} events, feed looks wrong; keeping the old file")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=1, ensure_ascii=False, sort_keys=True)
    f.write("\n")
print("saved", OUT)
