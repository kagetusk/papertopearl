"""Pull Search Console data for papertopearl.co.uk (traffic plan T8).

Run by .github/workflows/gsc.yml. Needs the repository secret
GSC_SERVICE_ACCOUNT_KEY: the JSON key of a Google service account that has
been added as a Restricted user on the Search Console property.
Writes gsc-report/report.json and gsc-report/summary.md (not committed;
the workflow uploads them as an artifact for the monthly tuning task).
Without the secret it prints a note and exits without error.
"""
import datetime as dt
import json
import os
import sys
import urllib.parse

PROPERTY = "sc-domain:papertopearl.co.uk"
OUT = "gsc-report"


def main():
    key = os.environ.get("GSC_SERVICE_ACCOUNT_KEY", "").strip()
    if not key:
        print("GSC_SERVICE_ACCOUNT_KEY is not set; nothing to do.")
        return 0
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession

    creds = service_account.Credentials.from_service_account_info(
        json.loads(key),
        scopes=["https://www.googleapis.com/auth/webmasters.readonly"],
    )
    session = AuthorizedSession(creds)
    # Use the Domain property if the service account can see it, otherwise
    # any URL-prefix property for the site. Print what it can see either way.
    r = session.get("https://searchconsole.googleapis.com/webmasters/v3/sites", timeout=60)
    sites = [s["siteUrl"] for s in r.json().get("siteEntry", [])] if r.status_code == 200 else []
    print("Properties this key can read:", ", ".join(sites) or "none")
    prop = PROPERTY
    if PROPERTY not in sites:
        others = [s for s in sites if "papertopearl.co.uk" in s]
        if not others:
            print("The service account has not been added to the papertopearl Search Console property yet.")
            sys.exit(1)
        prop = others[0]
    # Search Console data lags by about two days; use the last 28 full days.
    end = dt.date.today() - dt.timedelta(days=3)
    start = end - dt.timedelta(days=27)
    url = ("https://searchconsole.googleapis.com/webmasters/v3/sites/"
           + urllib.parse.quote(prop, safe="") + "/searchAnalytics/query")

    def query(dims, limit=1000):
        body = {"startDate": start.isoformat(), "endDate": end.isoformat(),
                "dimensions": dims, "rowLimit": limit, "dataState": "final"}
        r = session.post(url, json=body, timeout=60)
        if r.status_code != 200:
            print(f"Search Console API error {r.status_code}: {r.text[:500]}")
            sys.exit(1)
        return r.json().get("rows", [])

    report = {
        "property": prop,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "pages": query(["page"]),
        "queries": query(["query"]),
        "page_queries": query(["page", "query"], 5000),
    }
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/report.json", "w") as f:
        json.dump(report, f, indent=1)

    lines = [f"# Search Console, {start} to {end}", "",
             "| Page | Clicks | Impressions | CTR | Position |", "|---|---|---|---|---|"]
    for r in sorted(report["pages"], key=lambda r: -r["impressions"]):
        lines.append(f"| {r['keys'][0]} | {r['clicks']:.0f} | {r['impressions']:.0f} "
                     f"| {r['ctr']*100:.1f}% | {r['position']:.1f} |")
    lines += ["", "| Query | Clicks | Impressions | CTR | Position |", "|---|---|---|---|---|"]
    for r in sorted(report["queries"], key=lambda r: -r["impressions"])[:50]:
        lines.append(f"| {r['keys'][0]} | {r['clicks']:.0f} | {r['impressions']:.0f} "
                     f"| {r['ctr']*100:.1f}% | {r['position']:.1f} |")
    with open(f"{OUT}/summary.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{len(report['pages'])} pages, {len(report['queries'])} queries, "
          f"{len(report['page_queries'])} page and query rows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
