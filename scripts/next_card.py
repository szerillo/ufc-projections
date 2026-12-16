#!/usr/bin/env python3
"""Next UFC card for the Fight Form home page (12/16, Sean: the home page always shows the next card, even before
projections exist). Reads ESPN's public UFC schedule JSON (no key; UFCStats now sits behind a browser check, which we
don't try to get past) and writes form/data/next_card.json: name, date (ET), venue, city, bouts (main event first).

  python3 -I scripts/next_card.py [--root DIR] [--today YYYY-MM-DD] [--check]
Exit 0 = written (or unchanged); 1 = feed error or no card found in the next 120 days (the old file is left as is).
"""
import argparse, datetime as dt, json, os, sys, urllib.request
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
URL = "https://site.api.espn.com/apis/site/v2/sports/mma/ufc/scoreboard?dates={a}-{b}"


def fetch(today):
    a, b = today.strftime("%Y%m%d"), (today + dt.timedelta(days=120)).strftime("%Y%m%d")
    req = urllib.request.Request(URL.format(a=a, b=b), headers={"User-Agent": "Mozilla/5.0 (fight-form next_card)"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def pick_card(d, today):
    evs = []
    for e in d.get("events") or []:
        comps = e.get("competitions") or []
        if not comps:
            continue
        start = dt.datetime.fromisoformat(e["date"].replace("Z", "+00:00")).astimezone(ET)
        if start.date() < today:
            continue
        evs.append((start, e))
    if not evs:
        return None
    start, e = min(evs, key=lambda x: x[0])
    comps = e["competitions"]
    venue = (comps[0].get("venue") or {})
    addr = venue.get("address") or {}
    bouts = []
    for c in comps:
        names = [((x.get("athlete") or {}).get("displayName") or "").strip() for x in sorted(c.get("competitors") or [], key=lambda x: x.get("order", 0))]
        if len(names) != 2 or not all(names):
            continue
        wc = (c.get("type") or {}).get("abbreviation") or (c.get("type") or {}).get("text") or ""
        wc = wc.replace("W ", "Women's ", 1) if wc.startswith("W ") else wc
        seg = ((c.get("cardSegment") or {}).get("description") or "").strip()
        bouts.append({"a": names[0], "b": names[1], "wc": wc, "seg": seg, "start": c.get("date")})
    # ESPN lists the first bout first; the page shows the main event on top
    bouts = list(reversed(bouts))
    return {"name": e.get("name") or e.get("shortName"), "date": start.date().isoformat(), "start_utc": e["date"],
            "venue": venue.get("fullName") or "", "city": ", ".join(x for x in (addr.get("city"), addr.get("state") or addr.get("country")) if x),
            "bouts": bouts, "source": "ESPN public schedule", "espn_id": e.get("id")}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--today", default=dt.datetime.now(ET).date().isoformat())
    ap.add_argument("--check", action="store_true", help="print, don't write")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today)
    try:
        card = pick_card(fetch(today), today)
    except Exception as e:
        print(f"NEXT CARD FAILED: {type(e).__name__}: {e}"); return 1
    if not card or not card["bouts"]:
        print("NEXT CARD FAILED: no UFC card with bouts in the next 120 days"); return 1
    out = os.path.join(a.root, "form", "data", "next_card.json")
    old = None
    try:
        old = json.load(open(out, encoding="utf-8"))
    except Exception:
        pass
    same = old and {k: v for k, v in old.items() if k != "fetched_at"} == card
    card["fetched_at"] = old["fetched_at"] if same else dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"next card: {card['name']} {card['date']} {card['venue']} {len(card['bouts'])} bouts{' (unchanged)' if same else ''}")
    if not a.check and not same:
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(card, fh, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
