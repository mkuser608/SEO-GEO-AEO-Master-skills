#!/usr/bin/env python3
"""Check that every URL in sources.json still answers, and list old entries.

Usage: python3 check_sources.py [--max-age DAYS] [--only G-01,B-02]
Read-only. A 403 or 429 often means the site refuses scripts, so open it in a browser.
"""
import argparse
import datetime as dt
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "references" / "sources.json"


def status(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; source-check/1.0)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            return res.status, res.geturl()
    except urllib.error.HTTPError as err:
        return err.code, url
    except (OSError, ValueError) as err:
        return f"error: {err}", url


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max-age", type=int, default=90, help="flag entries researched more than DAYS ago (default 90)")
    ap.add_argument("--only", help="comma-separated source IDs")
    args = ap.parse_args()
    wanted = set(args.only.split(",")) if args.only else None
    today = dt.date.today()
    problems = 0
    for s in json.loads(DATA.read_text(encoding="utf-8"))["sources"]:
        if wanted and s["id"] not in wanted:
            continue
        code, final = status(s["url"])
        age = (today - dt.date.fromisoformat(s["researched"])).days
        notes = []
        if code != 200:
            notes.append("CHECK")
        if final.rstrip("/") != s["url"].rstrip("/"):
            notes.append(f"now at {final}")
        if age > args.max_age:
            notes.append(f"researched {age} days ago")
        problems += bool(notes)
        print(f"{s['id']:5} {code} {s['url']} {'; '.join(notes)}".rstrip())
    print(f"\n{problems} entries need a look")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
