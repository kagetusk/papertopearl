"""Journalist request watcher (traffic plan T11).

Run by .github/workflows/journo.yml every four hours. Searches Bluesky for
journalist requests (#journorequest and similar) from the last eight hours that
mention a topic the site covers, and opens one GitHub issue per new match,
labelled "journo-request", so the repository owner gets an email. Ace answers
them himself as "Ace Roberts" from hello@papertopearl.co.uk.

Needs BLUESKY_HANDLE and BLUESKY_APP_PASSWORD (search needs a login) and the
workflow's GITHUB_TOKEN. Without the Bluesky secrets it does nothing.
"""
import datetime
import os
import re
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bluesky import login, PDS  # noqa: E402

TAGS = ["#journorequest", "#journorequests", "#prrequest", "#mediarequest"]
TOPICS = re.compile(
    r"\b(gift|gifts|gifting|present|presents|anniversar\w*|birthstone\w*|mother'?s day|mothering sunday|"
    r"father'?s day|valentine\w*|wedding\w*|birthday\w*|christening|baby shower|retirement|"
    r"jewel+ery|keepsake\w*|secret santa|stocking filler\w*)\b", re.I)
REPO = os.environ.get("GITHUB_REPOSITORY", "kagetusk/papertopearl")
LABEL = "journo-request"


def gh(method, path, **kw):
    token = os.environ.get("GITHUB_TOKEN", "")
    r = requests.request(method, f"https://api.github.com/repos/{REPO}{path}", timeout=60,
                         headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}, **kw)
    if r.status_code >= 300 and r.status_code != 422:
        sys.exit(f"GitHub {method} {path} failed with {r.status_code}: {r.text[:300]}")
    return r.json() if r.text else {}


def seen_uris():
    uris = set()
    for state in ("open", "closed"):
        for page in range(1, 4):
            issues = gh("GET", "/issues", params={"labels": LABEL, "state": state, "per_page": 100, "page": page})
            for i in issues:
                uris.update(re.findall(r"at://[^\s>]+", i.get("body") or ""))
            if len(issues) < 100:
                break
    return uris


def main():
    sess, _ = login()
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=8)).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = {}
    for tag in TAGS:
        r = sess.get(f"{PDS}/app.bsky.feed.searchPosts",
                     params={"q": tag, "since": since, "sort": "latest", "limit": 100}, timeout=60)
        if r.status_code >= 300:
            print(f"Search for {tag} failed with {r.status_code}: {r.text[:200]}")
            continue
        for p in r.json().get("posts", []):
            text = p.get("record", {}).get("text", "")
            if TOPICS.search(text):
                found[p["uri"]] = p
    print(f"{len(found)} matching request(s) in the last 8 hours.")
    if not found:
        return
    gh("POST", "/labels", json={"name": LABEL, "color": "5B2D6B", "description": "Journalist request to answer (T11)"})
    seen = seen_uris()
    for uri, p in found.items():
        if uri in seen:
            continue
        a = p["author"]
        text = p["record"]["text"]
        web = f"https://bsky.app/profile/{a['handle']}/post/{uri.rsplit('/', 1)[1]}"
        topic = TOPICS.search(text).group(0)
        body = (f"**{a.get('displayName') or a['handle']}** (@{a['handle']}) posted at {p['record'].get('createdAt', '')[:16]} UTC:\n\n"
                + "\n".join("> " + line for line in text.splitlines()) +
                f"\n\nOpen it: {web}\n\n"
                "Before replying: check the deadline and that the request fits the site (UK gifts, anniversaries, "
                "birthstones, occasion dates). Reply the way the post asks (usually email or DM), signed Ace Roberts, "
                "Paper to Pearl, from hello@papertopearl.co.uk, with one useful fact and a link to the matching page. "
                "Close this issue when done or skipped.\n\n"
                f"<!-- {uri} -->")
        gh("POST", "/issues", json={"title": f"Journalist request: {topic} ({a['handle']})"[:120],
                                     "body": body, "labels": [LABEL]})
        print("Opened an issue for", web)


if __name__ == "__main__":
    main()
