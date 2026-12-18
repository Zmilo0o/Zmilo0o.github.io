#!/usr/bin/env python3
"""Turn a Vinted member's wardrobe into the site's products.json.

Vinted blocks scripts, so your own browser loads the data: this opens the
wardrobe page, you copy it, and the script reads it from the clipboard (macOS).
"""

import argparse
import json
import os
import subprocess
import sys
import webbrowser
from pathlib import Path


def read_clipboard():
    # Without a UTF-8 locale, pbpaste mangles accented characters.
    env = {**os.environ, "LC_ALL": "en_US.UTF-8"}
    return subprocess.run(["pbpaste"], env=env, capture_output=True, check=True).stdout.decode("utf-8")


def copy_page(url, page):
    """Open one page of the wardrobe and return the JSON the user copies from it."""
    print(f"\nOpening {url}")
    webbrowser.open(url)
    input("Copy everything on that page (⌘A ⌘C), then press Enter here: ")

    text = read_clipboard()
    try:
        # Start at the first brace: browsers may add their own labels above the JSON.
        data, _ = json.JSONDecoder().raw_decode(text, text.index("{"))
        data["items"], data["pagination"]
    except (ValueError, KeyError):
        sys.exit(
            "The clipboard doesn't contain Vinted's item list; nothing was changed.\n"
            "Check that the page shows raw text containing \"items\" (in Firefox, use the Raw Data tab).\n"
            "If it shows an error, open vinted.sk in the same browser, sign in and try again."
        )
    if data["pagination"]["current_page"] != page:
        sys.exit(f"The clipboard doesn't contain page {page} of the items; nothing was changed.")
    return data


def copy_items(host, user):
    """Return every raw item in the wardrobe, across all pages."""
    items, page, total = [], 1, 1
    while page <= total:
        data = copy_page(f"https://{host}/api/v2/wardrobe/{user}/items?page={page}&per_page=96", page)
        items += data["items"]
        total = data["pagination"]["total_pages"]
        page += 1
    return items


def is_public(item):
    """Signed-in members also see their own drafts and hidden items; keep those off the site."""
    return not (item.get("is_draft") or item.get("is_hidden"))


def to_product(item):
    """Map a raw Vinted item to the shape index.html renders."""
    return {
        "name": item["title"],
        "imageUrl": item["photos"][0]["url"],
        "link": item["url"],
        "isAvailable": not item["is_closed"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("host", help="Vinted domain, e.g. www.vinted.sk")
    parser.add_argument("user", help="Vinted member id")
    parser.add_argument("out", type=Path, help="file to write")
    args = parser.parse_args()

    products = [to_product(item) for item in copy_items(args.host, args.user) if is_public(item)]
    if not products:
        sys.exit("Vinted returned no public items; nothing was changed.")
    args.out.write_text(json.dumps(products, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(products)} items to {args.out}. Commit and push to publish.")


if __name__ == "__main__":
    main()
