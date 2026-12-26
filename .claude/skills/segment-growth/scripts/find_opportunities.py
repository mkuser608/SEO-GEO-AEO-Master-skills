#!/usr/bin/env python3
"""Find search opportunities in a Search Console export, using the site's own numbers.

Usage:
  python3 find_opportunities.py Queries.csv --brand "example rentals" --brand examplerentals
  python3 find_opportunities.py query-page.csv --brand example --min-impressions 100 --json

Queries.csv comes from Search Console: Performance, Export, Download CSV. The file needs the
columns query, clicks, impressions and position. If it also has a page column, for example from
the API, the script reports queries for which several pages appear.

Click rates are compared only with this site's own queries at a similar position, never with an
industry average. The groups are places to look, not proof of a problem and not a forecast.
Standard library only. Nothing is sent anywhere.
"""
import argparse
import csv
import json
import statistics
import sys

COLUMNS = {
    "query": {"query", "queries", "top queries"},
    "page": {"page", "pages", "top pages", "url"},
    "clicks": {"clicks"},
    "impressions": {"impressions"},
    "position": {"position", "average position", "avg. position"},
}
BANDS = [(1, 2), (2, 4), (4, 7), (7, 11), (11, 21)]  # position from, up to but not including
MIN_PEERS = 8
SHARE = 0.2


def number(text):
    return float(text.strip().replace(",", ""))


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        rows = csv.DictReader(handle)
        found = {}
        for header in rows.fieldnames or []:
            for name, aliases in COLUMNS.items():
                if (header or "").strip().lower() in aliases:
                    found[name] = header
        missing = {"query", "clicks", "impressions", "position"} - set(found)
        if missing:
            raise ValueError(f"missing columns: {', '.join(sorted(missing))}. Export the report in English")
        out = []
        for line, row in enumerate(rows, 2):
            try:
                out.append({"query": row[found["query"]].strip(),
                            "page": row[found["page"]].strip() if "page" in found else None,
                            "clicks": number(row[found["clicks"]]), "impressions": number(row[found["impressions"]]),
                            "position": number(row[found["position"]])})
            except (AttributeError, TypeError, ValueError) as err:
                raise ValueError(f"line {line} is not readable: {err}") from err
        return out


def by_query(rows):
    """One row per query. Position is weighted by impressions."""
    groups = {}
    for row in rows:
        groups.setdefault(row["query"].casefold(), []).append(row)
    merged = []
    for items in groups.values():
        shown = sum(r["impressions"] for r in items)
        if shown:
            clicks = sum(r["clicks"] for r in items)
            merged.append({"query": items[0]["query"], "clicks": clicks, "impressions": shown, "ctr": clicks / shown,
                           "position": sum(r["position"] * r["impressions"] for r in items) / shown, "rows": items})
    return merged


def analyze(rows, brands, minimum):
    names = [b.casefold().replace(" ", "") for b in brands]
    merged = by_query(rows)
    generic = [q for q in merged if not any(b in q["query"].casefold().replace(" ", "") for b in names)]
    usable = [q for q in generic if q["impressions"] >= minimum]
    low_ctr, close, far, shared, not_compared = [], [], [], [], 0
    for low, high in BANDS:
        band = [q for q in usable if low <= q["position"] < high]
        if len(band) < MIN_PEERS:
            not_compared += len(band)
            continue
        typical = statistics.median(q["ctr"] for q in band)
        low_ctr += [{**q, "typical_ctr": typical} for q in band if q["ctr"] < typical / 2]
    for q in usable:
        if 4 <= q["position"] < 21:
            close.append(q)
        elif q["position"] >= 21:
            far.append(q)
        pages = [r for r in q["rows"] if r["page"] and r["impressions"] >= SHARE * q["impressions"]]
        if len({r["page"] for r in pages}) > 1:
            shared.append({**q, "pages": sorted({r["page"] for r in pages})})

    def tidy(items):
        ranked = sorted(items, key=lambda q: -q["impressions"])
        return [{k: round(v, 4) if isinstance(v, float) else v for k, v in q.items() if k != "rows"} for q in ranked]

    clicks = sum(q["clicks"] for q in merged)
    return {
        "summary": {"queries": len(merged), "brand_queries": len(merged) - len(generic),
                    "below_minimum": len(generic) - len(usable), "considered": len(usable),
                    "clicks_in_file": clicks, "non_brand_clicks": sum(q["clicks"] for q in generic),
                    "ctr_not_compared": not_compared, "has_pages": any(r["page"] for r in rows)},
        "close": tidy(close), "low_ctr": tidy(low_ctr), "far": tidy(far), "several_pages": tidy(shared),
    }


TEXT = {
    "close": ("Average position 4 to 20", "Read the page as the searcher. What do better results give that it lacks?"),
    "low_ctr": ("Clicked less than half as often as this site's own queries at similar positions",
                "Look at the live results first. An ad, map or AI answer may explain it. Then the title and snippet."),
    "far": ("Position 21 or lower", "Does a page for this need exist? Can the business truly serve it?"),
    "several_pages": ("Several pages share the impressions", "Only a problem if they serve the same intent."),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--brand", action="append", default=[], help="brand name or spelling to leave out, repeatable")
    ap.add_argument("--min-impressions", type=int, default=50, help="ignore queries below this (default 50)")
    ap.add_argument("--top", type=int, default=20, help="rows per group (default 20)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        rows = read(args.csv)
    except (OSError, ValueError, csv.Error) as err:
        ap.error(str(err))
    if not rows:
        ap.error("the file has no rows")
    report = analyze(rows, [b for b in args.brand if b.strip()], args.min_impressions)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    s = report["summary"]
    print(f"{s['queries']} queries: {s['brand_queries']} brand, {s['below_minimum']} under {args.min_impressions} "
          f"impressions, {s['considered']} considered")
    if not args.brand:
        print("No --brand given, so brand searches are mixed in and the groups are less useful.")
    for key, (title, advice) in TEXT.items():
        if key == "several_pages" and not s["has_pages"]:
            print("\nSeveral pages per query: not checked, the file has no page column")
            continue
        print(f"\n{title}: {len(report[key])}\n  {advice}")
        for q in report[key][:args.top]:
            extra = f"  typical {q['typical_ctr']:.1%}" if "typical_ctr" in q else ""
            print(f"  {q['impressions']:>8.0f} shown {q['clicks']:>6.0f} clicks {q['ctr']:>6.1%}  "
                  f"pos {q['position']:>5.1f}  {q['query']}{extra}")
            for page in q.get("pages", []):
                print(f"{'':12}{page}")
    if s["ctr_not_compared"]:
        print(f"\nClick rate not compared for {s['ctr_not_compared']} queries: fewer than {MIN_PEERS} at that position")
    print("\nSearch Console hides rare queries and lists only the main rows, so this is not all demand.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
