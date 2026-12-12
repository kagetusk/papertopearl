"""GoatCounter visits and shop clicks for the monthly report (traffic plan T18).

Run by .github/workflows/gsc.yml after tools/gsc.py. Writes
gsc-report/goatcounter.json and adds a section to gsc-report/summary.md.
Shop clicks are GoatCounter events named "shop-<shop>/<page>".
Needs the repository secret GOATCOUNTER_TOKEN (a read-only API key).
Without it, prints a note and exits without error.
"""
import datetime as dt
import json
import os
import sys
import time

import requests

API = "https://papertopearl.goatcounter.com/api/v0"
OUT = "gsc-report"


def main():
    token = os.environ.get("GOATCOUNTER_TOKEN", "").strip()
    if not token:
        print("GOATCOUNTER_TOKEN is not set; nothing to do.")
        return 0
    s = requests.Session()
    s.headers.update({"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    end = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = end - dt.timedelta(days=28)
    fmt = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")

    me = s.get(f"{API}/me", timeout=60)
    print("GoatCounter key accepted:", me.status_code == 200)

    hits, seen = [], []
    while True:
        params = {"start": fmt(start), "end": fmt(end), "limit": 100}
        if seen:
            params["exclude_paths"] = ",".join(str(i) for i in seen)
        r = s.get(f"{API}/stats/hits", params=params, timeout=60)
        if r.status_code != 200:
            # Warn but do not fail the job: the Search Console part of the report is still useful.
            print(f"::warning::GoatCounter error {r.status_code}: {r.text[:300]}")
            return 0
        data = r.json()
        batch = data.get("hits") or []
        hits += batch
        seen += [h["path_id"] for h in batch]
        if not data.get("more") or not batch or len(seen) > 1000:
            break
        time.sleep(0.5)
    r = s.get(f"{API}/stats/total", params={"start": fmt(start), "end": fmt(end)}, timeout=60)
    total = r.json() if r.status_code == 200 else {}

    pages = sorted(({"path": h["path"], "visitors": h["count"]} for h in hits if not h.get("event")),
                   key=lambda x: -x["visitors"])
    clicks = sorted(({"event": h["path"], "visitors": h["count"]} for h in hits if h.get("event")),
                    key=lambda x: -x["visitors"])
    report = {"start": fmt(start), "end": fmt(end), "total_visitors": total.get("total"),
              "total_event_visitors": total.get("total_events"), "pages": pages, "shop_clicks": clicks}
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/goatcounter.json", "w") as f:
        json.dump(report, f, indent=1)

    lines = ["", f"# GoatCounter, {start:%Y-%m-%d} to {end:%Y-%m-%d}", "",
             f"Visitors: {report['total_visitors']}. Visitors who clicked a shop link: {report['total_event_visitors']}.", "",
             "| Page | Visitors |", "|---|---|"] + [f"| {p['path']} | {p['visitors']} |" for p in pages[:40]] + \
            ["", "| Shop click | Visitors |", "|---|---|"] + [f"| {c['event']} | {c['visitors']} |" for c in clicks[:60]]
    with open(f"{OUT}/summary.md", "a") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{len(pages)} pages, {len(clicks)} shop click events.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
