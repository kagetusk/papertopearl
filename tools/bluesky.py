"""Paper to Pearl on Bluesky (traffic plan T15).

Run by .github/workflows/bluesky.yml. Steps:
  status  print the account's handle, DID, name, bio and counts (no login needed)
  setup   set the display name, bio, avatar and banner (needs login)
  handle  switch the handle to papertopearl.co.uk; needs the _atproto TXT record
          that the status step prints (needs login)
  wipe    one-off, approved by Ace 12 Dec 2026: delete every post the account
          made before the rebrand (the old Kagetusk band posts) (needs login)
  post    daily: post new pages from feed.xml and countdowns to each occasion
          at 4, 2 and 1 weeks and the day before; remembers what it posted in
          tools/bluesky.json (needs login)
Login uses the repository secrets BLUESKY_HANDLE and BLUESKY_APP_PASSWORD
(an app password, never the account password). Without them, every step except
status prints a note and exits without error.
"""
import datetime
import html
import json
import os
import re
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import occasions  # noqa: E402

PDS = "https://bsky.social/xrpc"
PUBLIC = "https://public.api.bsky.app/xrpc"
SITE = "https://papertopearl.co.uk"
DOMAIN = "papertopearl.co.uk"
STATE = os.path.join(ROOT, "tools", "bluesky.json")
NAME = "Paper to Pearl"
BIO = ("Free UK gift tools: anniversary gifts by year, birthstones, and the dates of "
       "Mother's Day, Father's Day and other occasions. Made with AI. papertopearl.co.uk")
AVATAR = os.path.join(ROOT, "apple-touch-icon.png")
BANNER = os.path.join(ROOT, "img", "share", "home.png")
COUNTDOWN_DAYS = {28: "4 weeks", 14: "2 weeks", 7: "1 week", 1: None}
MAX_POSTS_PER_RUN = 2


def login():
    handle = os.environ.get("BLUESKY_HANDLE", "").strip()
    password = os.environ.get("BLUESKY_APP_PASSWORD", "").strip()
    if not handle or not password:
        print("BLUESKY_HANDLE or BLUESKY_APP_PASSWORD is not set; nothing to do.")
        sys.exit(0)
    # After the switch to papertopearl.co.uk the old handle stops working, so try both.
    for ident in dict.fromkeys([handle, DOMAIN]):
        r = requests.post(f"{PDS}/com.atproto.server.createSession",
                          json={"identifier": ident, "password": password}, timeout=60)
        if r.status_code < 300:
            break
    ok(r, "Logging in")
    s = r.json()
    sess = requests.Session()
    sess.headers["Authorization"] = "Bearer " + s["accessJwt"]
    return sess, s["did"]


def ok(r, what):
    if r.status_code >= 300:
        sys.exit(f"{what} failed with {r.status_code}: {r.text[:500]}")


def upload(sess, path):
    with open(path, "rb") as f:
        data = f.read()
    r = sess.post(f"{PDS}/com.atproto.repo.uploadBlob", data=data,
                  headers={"Content-Type": "image/png"}, timeout=60)
    ok(r, "Uploading " + os.path.basename(path))
    return r.json()["blob"]


def status():
    for actor in dict.fromkeys([DOMAIN, os.environ.get("BLUESKY_HANDLE", "").strip() or DOMAIN]):
        r = requests.get(f"{PUBLIC}/app.bsky.actor.getProfile", params={"actor": actor}, timeout=60)
        if r.status_code < 300:
            break
    ok(r, "Reading the profile")
    p = r.json()
    for k in ("handle", "did", "displayName", "description", "followersCount", "followsCount", "postsCount"):
        print(f"{k}: {p.get(k)}")
    print("\nFor the papertopearl.co.uk handle, add this TXT record at 123-reg:")
    print(f"    host _atproto   value did={p['did']}")


def setup():
    sess, did = login()
    r = sess.get(f"{PDS}/com.atproto.repo.getRecord",
                 params={"repo": did, "collection": "app.bsky.actor.profile", "rkey": "self"}, timeout=60)
    record = r.json().get("value", {}) if r.status_code == 200 else {}
    record.update({"$type": "app.bsky.actor.profile", "displayName": NAME, "description": BIO,
                   "avatar": upload(sess, AVATAR), "banner": upload(sess, BANNER)})
    r = sess.post(f"{PDS}/com.atproto.repo.putRecord", json={
        "repo": did, "collection": "app.bsky.actor.profile", "rkey": "self", "record": record}, timeout=60)
    ok(r, "Saving the profile")
    print("Profile updated:", NAME)


def handle():
    sess, _ = login()
    r = sess.post(f"{PDS}/com.atproto.identity.updateHandle", json={"handle": DOMAIN}, timeout=60)
    ok(r, "Changing the handle (is the _atproto TXT record in place yet?)")
    print("Handle is now", DOMAIN)


def wipe():
    sess, did = login()
    deleted, cursor = 0, None
    while True:
        params = {"repo": did, "collection": "app.bsky.feed.post", "limit": 100}
        if cursor:
            params["cursor"] = cursor
        r = sess.get(f"{PDS}/com.atproto.repo.listRecords", params=params, timeout=60)
        ok(r, "Listing posts")
        page = r.json()
        for rec in page.get("records", []):
            rkey = rec["uri"].rsplit("/", 1)[1]
            d = sess.post(f"{PDS}/com.atproto.repo.deleteRecord", json={
                "repo": did, "collection": "app.bsky.feed.post", "rkey": rkey}, timeout=60)
            ok(d, "Deleting " + rec["uri"])
            deleted += 1
        cursor = page.get("cursor")
        if not cursor or not page.get("records"):
            break
    r = sess.get(f"{PDS}/com.atproto.repo.listRecords",
                 params={"repo": did, "collection": "app.bsky.feed.repost", "limit": 100}, timeout=60)
    reposts = len(r.json().get("records", [])) if r.status_code == 200 else "unknown"
    print(f"Deleted {deleted} post(s). Reposts left untouched: {reposts}.")


def feed_items():
    with open(os.path.join(ROOT, "feed.xml"), encoding="utf-8") as f:
        xml = f.read()
    items = []
    for block in re.findall(r"<item>(.*?)</item>", xml, re.S):
        get = lambda tag: html.unescape(re.search(f"<{tag}[^>]*>(.*?)</{tag}>", block, re.S).group(1).strip())
        pin = re.search(r'enclosure url="[^"]*/img/pins/([^"/]+)\.png"', block)
        items.append({"guid": get("guid"), "title": get("title"), "description": get("description"),
                      "link": get("link"), "image": pin.group(1) if pin else None})
    return items


def card(sess, url, title, description, image_key):
    ext = {"uri": url, "title": title, "description": description}
    path = os.path.join(ROOT, "img", "share", f"{image_key}.png") if image_key else None
    if path and os.path.exists(path):
        ext["thumb"] = upload(sess, path)
    return {"$type": "app.bsky.embed.external", "external": ext}


def send(sess, did, text, embed):
    record = {"$type": "app.bsky.feed.post", "text": text, "langs": ["en-GB"],
              "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
              "embed": embed}
    r = sess.post(f"{PDS}/com.atproto.repo.createRecord",
                  json={"repo": did, "collection": "app.bsky.feed.post", "record": record}, timeout=60)
    ok(r, "Posting")
    print("Posted:", text)


def nice(d):
    return f"{d:%A} {d.day} {d:%B %Y}"


def post():
    first_run = not os.path.exists(STATE)
    state = {"pages": [], "countdowns": []} if first_run else json.load(open(STATE))
    items = feed_items()
    if first_run:
        # Pages that existed before the bot started are not announced.
        state["pages"] = [i["guid"] for i in items]
    sess, did = None, None
    sent = 0
    today = datetime.date.today()
    todo = []
    for i in items:
        if i["guid"] not in state["pages"]:
            todo.append(("page", i["guid"], f"New on Paper to Pearl: {i['title']}. {i['description']}",
                         (i["link"], i["title"], i["description"], i["image"])))
    for o in occasions.OCCASIONS:
        d = o["date"](today.year)
        if d < today:
            d = o["date"](today.year + 1)
        days = (d - today).days
        if days in COUNTDOWN_DAYS:
            key = f"{o['key']}-{d.isoformat()}-{days}"
            if key in state["countdowns"]:
                continue
            gap = COUNTDOWN_DAYS[days]
            text = (f"{gap} to {o['name']}: {nice(d)}." if gap else f"{o['name']} is tomorrow, {nice(d)}.")
            url = f"{SITE}/{o['key']}"
            todo.append(("countdown", key, text, (url, f"{o['name']} {d.year}", text, o["key"])))
    for kind, key, text, (url, title, desc, img) in todo[:MAX_POSTS_PER_RUN]:
        if sess is None:
            sess, did = login()
        send(sess, did, text[:300], card(sess, url, title, desc, img))
        state["pages" if kind == "page" else "countdowns"].append(key)
        sent += 1
    with open(STATE, "w") as f:
        json.dump(state, f, indent=1)
        f.write("\n")
    print(f"{sent} post(s) sent, {max(0, len(todo) - sent)} left for the next run.")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"status": status, "setup": setup, "handle": handle, "wipe": wipe, "post": post}[step]()
