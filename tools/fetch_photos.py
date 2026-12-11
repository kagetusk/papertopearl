"""Downloads the free-licence photos listed in tools/photos.json into img/photos/.

Each photo is saved at 1600 and 800 pixels wide (3:2, JPEG) as img/photos/<key>-1600.jpg and
<key>-800.jpg. Files that already exist are skipped. Run by the "Photos" GitHub Action, because the
cloud machine Claude builds on can't reach Unsplash or Pexels.

To add a photo: add an entry to photos.json with src (the images.unsplash.com or images.pexels.com
URL without its query string), page, by (the photographer) and alt, then push to main.
"""
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = (1600, 800)


def sized(src, w):
    h = w * 2 // 3
    if "images.pexels.com" in src:
        return f"{src}?auto=compress&cs=tinysrgb&fit=crop&w={w}&h={h}"
    return f"{src}?w={w}&h={h}&fit=crop&crop=faces,entropy&fm=jpg&q=72"


def main():
    photos = json.load(open(os.path.join(ROOT, "tools", "photos.json"), encoding="utf-8"))
    os.makedirs(os.path.join(ROOT, "img", "photos"), exist_ok=True)
    got = 0
    for key, p in photos.items():
        if key.startswith("_"):
            continue
        for w in SIZES:
            out = os.path.join(ROOT, "img", "photos", f"{key}-{w}.jpg")
            if os.path.exists(out):
                continue
            req = urllib.request.Request(sized(p["src"], w), headers={"User-Agent": "papertopearl-photos/1.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
            if data[:2] != b"\xff\xd8":
                print(f"{key} {w}: not a JPEG, skipped")
                continue
            with open(out, "wb") as f:
                f.write(data)
            got += 1
            print(f"{key} {w}: {len(data) // 1024} KB")
    print(f"downloaded {got} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
