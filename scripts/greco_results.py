#!/usr/bin/env python3
"""Results lines for post_card_rebuild.py --results, from the public UFCStats mirror (Greco1899/scrape_ufc_stats, GPL-3.0,
refreshed after each event). Prints "date|kind|winner|loser|method|round|time" for events in the last --days days.
kind: win / draw / nc. 12/16: lets the daily post-card job grade cards itself instead of leaving them "awaiting_results".

  python3 -I scripts/greco_results.py [--days 21] > /tmp/results.txt
"""
import argparse, csv, datetime as dt, io, sys, urllib.request

BASE = "https://raw.githubusercontent.com/Greco1899/scrape_ufc_stats/main/"


def get(name):
    req = urllib.request.Request(BASE + name, headers={"User-Agent": "fight-form post-card"})
    return list(csv.DictReader(io.StringIO(urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=21)
    a = ap.parse_args()
    cutoff = dt.date.today() - dt.timedelta(days=a.days)
    dates = {}
    for r in get("ufc_event_details.csv"):
        try:
            d = dt.datetime.strptime(r["DATE"].strip(), "%B %d, %Y").date()
        except ValueError:
            continue
        if d >= cutoff:
            dates[r["EVENT"].strip()] = d.isoformat()
    n = 0
    for r in get("ufc_fight_results.csv"):
        d = dates.get(r["EVENT"].strip())
        if not d or " vs. " not in r["BOUT"]:
            continue
        x, y = [s.strip() for s in r["BOUT"].split(" vs. ", 1)]
        o = r["OUTCOME"].strip().upper()
        kind, w, l = ("win", x, y) if o == "W/L" else ("win", y, x) if o == "L/W" else ("draw", x, y) if o.startswith("D") else ("nc", x, y)
        print("|".join([d, kind, w, l, r["METHOD"].strip(), r["ROUND"].strip() or "0", r["TIME"].strip()]))
        n += 1
    print(f"{n} results from {len(dates)} event(s) since {cutoff}", file=sys.stderr)


if __name__ == "__main__":
    main()
