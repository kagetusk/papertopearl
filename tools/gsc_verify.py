"""Make the Search Console service account a verified owner of the domain
(traffic plan T8 workaround). Search Console's "Add user" refuses new service
accounts ("email not found"), so the account verifies papertopearl.co.uk itself
with a DNS TXT record, then adds the Domain property to its own Search Console.

Run by .github/workflows/gsc-verify.yml, by hand:
  python3 tools/gsc_verify.py token   prints the TXT value to add at the registrar
  python3 tools/gsc_verify.py verify  checks the TXT record and adds the property
Needs GSC_SERVICE_ACCOUNT_KEY and the Google Site Verification API enabled in the
same Google Cloud project. The TXT value is not secret: anyone can read DNS.
"""
import json
import os
import sys
import urllib.parse

DOMAIN = "papertopearl.co.uk"
PROPERTY = "sc-domain:" + DOMAIN
SV = "https://www.googleapis.com/siteVerification/v1"


def session():
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession
    key = os.environ.get("GSC_SERVICE_ACCOUNT_KEY", "").strip()
    if not key:
        sys.exit("GSC_SERVICE_ACCOUNT_KEY is not set.")
    info = json.loads(key)
    print("Service account:", info.get("client_email"))
    creds = service_account.Credentials.from_service_account_info(info, scopes=[
        "https://www.googleapis.com/auth/siteverification",
        "https://www.googleapis.com/auth/webmasters",
    ])
    return AuthorizedSession(creds)


def check(r, what):
    if r.status_code >= 300:
        print(f"{what} failed with {r.status_code}: {r.text[:800]}")
        if "has not been used" in r.text or "disabled" in r.text:
            print("Enable the Google Site Verification API in the Google Cloud project, wait a minute, then run again.")
        sys.exit(1)
    return r.json() if r.text else {}


def main():
    step = sys.argv[1] if len(sys.argv) > 1 else "token"
    s = session()
    site = {"type": "INET_DOMAIN", "identifier": DOMAIN}
    if step == "token":
        r = check(s.post(f"{SV}/token", json={"site": site, "verificationMethod": "DNS_TXT"}, timeout=60), "Getting the token")
        print("\nAdd this TXT record at 123-reg (host @, keep the existing records):\n")
        print("    " + r["token"] + "\n")
        print("Then run this workflow again with step 'verify'.")
    elif step == "verify":
        r = check(s.post(f"{SV}/webResource?verificationMethod=DNS_TXT", json={"site": site}, timeout=60), "Verifying")
        print("Verified. Owners:", ", ".join(r.get("owners", [])))
        url = "https://searchconsole.googleapis.com/webmasters/v3/sites/" + urllib.parse.quote(PROPERTY, safe="")
        check(s.put(url, timeout=60), "Adding the Search Console property")
        print("Added", PROPERTY, "to the service account's Search Console. The monthly report can now run.")
    else:
        sys.exit("Step must be token or verify.")


if __name__ == "__main__":
    main()
