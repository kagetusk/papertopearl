"""Finds a live notonthehighstreet offer through the Awin Promotions API for the banner above every page.

Writes tools/offer.json: {} when there is no offer, else {"title", "code", "end", "url"}.
The build shows the banner only when the file holds an offer, and a small script hides it once the
end date has passed, so an old offer never shows even if this job stops running.

Run:  AWIN_API_TOKEN=... python3 tools/offers.py      (the GitHub Action does this daily)
      python3 tools/offers.py path/to/response.json    (for testing with a saved API answer)

The token comes from Awin: your name (top right), API Credentials. It can read the whole Awin
account, so it lives only in the repository secret AWIN_API_TOKEN and never in the code.
API docs: https://help.awin.com/apidocs/promotions
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tools", "offer.json")
PUBLISHER_ID = 538429
NOTHS_ID = 18484
API = f"https://api.awin.com/publisher/{PUBLISHER_ID}/promotions"


def fetch(token):
    body = json.dumps({"filters": {"advertiserIds": [NOTHS_ID], "membership": "joined", "status": "active",
                                   "regionCodes": ["GB"], "type": "all"},
                       "pagination": {"page": 1, "pageSize": 200}}).encode()
    req = urllib.request.Request(API, data=body, method="POST", headers={
        "Authorization": "Bearer " + token, "Content-Type": "application/json", "User-Agent": "papertopearl-offers"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def clean(text, limit=110):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    text = re.sub(r"\s*[–—]\s*", ", ", text)  # the site never shows en or em dashes
    text = re.sub(r"\s+", " ", text).strip().rstrip(".")
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0] + "..."
    return text


def pick(data, today):
    items = data.get("data", data) if isinstance(data, dict) else data
    offers = []
    for p in items or []:
        if (p.get("advertiser") or {}).get("id") not in (NOTHS_ID, None):
            continue
        end = (p.get("endDate") or "")[:10]
        start = (p.get("startDate") or "")[:10]
        if not end or end < today or (start and start > today):
            continue
        title = clean(p.get("title"))
        if not title:
            continue
        code = ((p.get("voucher") or {}).get("code") or "").strip()
        url = p.get("url") or "https://www.notonthehighstreet.com/"
        if not url.startswith("https://www.notonthehighstreet.com"):
            url = "https://www.notonthehighstreet.com/"
        offers.append({"title": title, "code": code, "end": end, "url": url})
    # A code people can use beats a general promotion; then the one that lasts longest.
    offers.sort(key=lambda o: (o["code"] == "", -int(o["end"].replace("-", ""))))
    return offers[0] if offers else {}


def main():
    today = datetime.date.today().isoformat()
    if len(sys.argv) > 1:
        data = json.load(open(sys.argv[1], encoding="utf-8"))
    else:
        token = os.environ.get("AWIN_API_TOKEN", "").strip()
        if not token:
            print("AWIN_API_TOKEN is not set, leaving the offer as it is")
            return
        data = fetch(token)
    items = data.get("data", data) if isinstance(data, dict) else data
    print(f"the API returned {len(items or [])} promotion(s)")
    for p in (items or [])[:10]:
        print(" -", (p.get("advertiser") or {}).get("id"), (p.get("startDate") or "")[:10], "to",
              (p.get("endDate") or "")[:10], clean(p.get("title"), 60))
    offer = pick(data, today)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(offer, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print("offer:", offer or "none")


if __name__ == "__main__":
    main()
