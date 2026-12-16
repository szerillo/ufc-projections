#!/usr/bin/env python3
"""Fighter extras for the next card (12/16, Sean: Dallas fighters show country + round-by-round stats; Guaylupo gets a page).

Reads form/data/next_card.json (scripts/next_card.py). For every fighter on that card writes, to
form/data/next_card_fighters.json:
  country    the country ESPN lists for the fighter (ESPN public scoreboard JSON, the flag next to the name)
  pro        pro record as ESPN lists it (all promotions)
  rounds     round-by-round UFC stats from UFCStats (public mirror github.com/Greco1899/scrape_ufc_stats, GPL-3.0):
             per round number 1..5: rounds fought, significant strikes landed / absorbed, takedowns, control seconds, knockdowns
  last       the last 3 UFC fights, one row per round: [round, sig landed, sig absorbed, takedowns, control secs, knockdowns]
Only fights listed on the fighter's own Fight Form page are used, so two UFCStats fighters who share a name do not mix.

A fighter with no UFC fights has no fighters/<slug>.json (build_form.py only writes fighters with UFC fights). This script
writes a starter page for them (bio from ESPN, no fights, "debut": true) and adds them to search.json. It never touches an
existing fighter page. build_form.py wipes fighters/ on a full rebuild; the daily post-card job runs this script again.

  python3 -I scripts/next_card_fighters.py [--root DIR] [--cache DIR] [--check]
Exit 0 = written; 1 = feed error (old file left as is) or a fighter is missing a country.
"""
import argparse, csv, datetime as dt, io, json, os, re, sys, unicodedata, urllib.request

ESPN_DAY = "https://site.api.espn.com/apis/site/v2/sports/mma/ufc/scoreboard?dates={d}"
ESPN_ATH = "https://site.web.api.espn.com/apis/common/v3/sports/mma/athletes/{id}"
GRECO = "https://raw.githubusercontent.com/Greco1899/scrape_ufc_stats/main/ufc_fight_stats.csv"
UA = {"User-Agent": "Mozilla/5.0 (fight-form next_card_fighters)"}


def get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def norm(name):
    s = unicodedata.normalize("NFD", name or "")
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn").lower()
    s = re.sub(r"[^a-z0-9 ]+", " ", s.replace("-", " ").replace("'", ""))
    return re.sub(r"\s+", " ", s).strip()


def slugify(name):  # same rule as build_form.py
    return re.sub(r"[^a-z0-9]+", "-", norm(name)).strip("-")


def of(s):
    m = re.match(r"\s*(\d+)\s+of\s+(\d+)", s or "")
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def mmss(s):
    m = re.match(r"\s*(\d+):(\d+)", s or "")
    return int(m.group(1)) * 60 + int(m.group(2)) if m else 0


def num(s):
    try:
        return int(float(s or 0))
    except ValueError:
        return 0


def espn_card(nc):
    """name(norm) -> {id, country, pro} from ESPN's scoreboard for the card's day (UTC date of the first bout and the day after)."""
    out = {}
    d0 = dt.date.fromisoformat(nc["date"])
    for d in (d0, d0 + dt.timedelta(days=1)):
        j = json.loads(get(ESPN_DAY.format(d=d.strftime("%Y%m%d"))))
        for e in j.get("events") or []:
            if nc.get("espn_id") and str(e.get("id")) != str(nc["espn_id"]):
                continue
            for c in e.get("competitions") or []:
                for x in c.get("competitors") or []:
                    a = x.get("athlete") or {}
                    rec = next((r.get("summary") for r in x.get("records") or [] if r.get("type") == "total"), None)
                    out[norm(a.get("displayName"))] = {"id": x.get("id"), "country": (a.get("flag") or {}).get("alt"), "pro": rec}
    return out


def espn_bio(aid):
    try:
        a = json.loads(get(ESPN_ATH.format(id=aid), timeout=30)).get("athlete") or {}
    except Exception:
        return {}
    dob = a.get("displayDOB")
    try:
        dob = dt.datetime.strptime(dob, "%d/%m/%Y").date().isoformat() if dob else None
    except ValueError:
        dob = None
    ht = (a.get("displayHeight") or "").replace(" ", "") or None
    return {"ht": ht, "wt": a.get("displayWeight"), "reach": (a.get("displayReach") or "").replace('"', "") or None,
            "stance": (a.get("stance") or {}).get("text"), "dob": dob, "url": None,
            "camp": (a.get("association") or {}).get("name"), "wc": (a.get("weightClass") or {}).get("text")}


def load_stats(cache):
    path = os.path.join(cache, "ufc_fight_stats.csv") if cache else None
    if path and os.path.exists(path):
        text = open(path, encoding="utf-8").read()
    else:
        text = get(GRECO, timeout=120).decode("utf-8")
    by = {}
    for r in csv.DictReader(io.StringIO(text)):
        f = (r.get("FIGHTER") or "").strip()
        bout = (r.get("BOUT") or "").strip()
        if not f or " vs. " not in bout:
            continue
        rn = re.search(r"(\d+)", r.get("ROUND") or "")
        if not rn:
            continue
        by.setdefault((r["EVENT"].strip(), bout), {}).setdefault(int(rn.group(1)), {})[norm(f)] = r
    return by


def fight_rounds(stats, line, me):
    """Per-round rows [rd, sl, absorbed, td, ctrl, kd] for one fight on the fighter's page, or None if UFCStats has no round rows."""
    opp = norm(line["o"])
    for (ev, bout), rounds in stats.items():
        if ev != line["e"]:
            continue
        names = [norm(x) for x in bout.split(" vs. ", 1)]
        if me not in names or opp not in names:
            continue
        rows = []
        for rd in sorted(rounds):
            a, b = rounds[rd].get(me), rounds[rd].get(opp)
            if not a or not b:
                continue
            rows.append([rd, of(a["SIG.STR."])[0], of(b["SIG.STR."])[0], of(a["TD"])[0], mmss(a["CTRL"]), num(a["KD"])])
        return rows or None
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--cache", default=None, help="folder holding a downloaded ufc_fight_stats.csv (optional)")
    ap.add_argument("--check", action="store_true", help="print, don't write")
    a = ap.parse_args(argv)
    data = os.path.join(a.root, "form", "data")
    nc = json.load(open(os.path.join(data, "next_card.json"), encoding="utf-8"))
    try:
        card = espn_card(nc)
        stats = load_stats(a.cache)
    except Exception as e:
        print(f"NEXT CARD FIGHTERS FAILED: {type(e).__name__}: {e}"); return 1

    out, missing, stubs = {}, [], []
    for b in nc["bouts"]:
        for name in (b["a"], b["b"]):
            slug, me = slugify(name), norm(name)
            esp = card.get(me) or {}
            if not esp.get("country"):
                missing.append(name)
            fp = os.path.join(data, "fighters", f"{slug}.json")
            page = json.load(open(fp, encoding="utf-8")) if os.path.exists(fp) else None
            if page is None:
                stubs.append(name)
                bio = espn_bio(esp["id"]) if esp.get("id") else {}
                page = {"name": name, "slug": slug, "bio": {k: bio.get(k) for k in ("ht", "wt", "reach", "stance", "dob", "url")},
                        "dup_name": False, "elo": None, "fig": None, "ufc": {"W": 0, "L": 0, "D": 0, "NC": 0}, "fights": [],
                        "debut": True, "camp": bio.get("camp"), "src": "ESPN public athlete page (UFC debut, no UFCStats fights yet)"}
                if not a.check:
                    json.dump(page, open(fp, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
            me = norm(page.get("name") or name)  # UFCStats spelling on the page
            tot = {}
            last = []
            for i, line in enumerate(page.get("fights") or []):
                rows = fight_rounds(stats, line, me)
                if not rows:
                    continue
                if len(last) < 3:
                    last.append({"d": line["d"], "o": line["o"], "r": line["r"], "m": line.get("m"), "rows": rows})
                for rd, sl, ab, td, ct, kd in rows:
                    t = tot.setdefault(str(rd), [0, 0, 0, 0, 0, 0])
                    t[0] += 1; t[1] += sl; t[2] += ab; t[3] += td; t[4] += ct; t[5] += kd
            out[slug] = {"name": name, "country": esp.get("country"), "pro": esp.get("pro"), "espn_id": esp.get("id"),
                         "page": True, "debut": bool(page.get("debut")), "ufc_fights": len(page.get("fights") or []),
                         "rounds": tot, "last": last}

    if stubs and not a.check:  # starter pages also go in search so the name box finds them
        sp = os.path.join(data, "search.json")
        S = json.load(open(sp, encoding="utf-8"))
        have = {x[1] for x in S}
        for name in stubs:
            s = slugify(name)
            if s not in have:
                S.append([name, s, nc["date"], next((bb["wc"] for bb in nc["bouts"] if name in (bb["a"], bb["b"])), ""), "0-0-0", None, None, 0])
        json.dump(S, open(sp, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)

    doc = {"card": nc["name"], "date": nc["date"], "fighters": out,
           "sources": {"country": "ESPN public UFC schedule (flag shown with each fighter)",
                       "rounds": "UFCStats round-by-round rows, public mirror Greco1899/scrape_ufc_stats (GPL-3.0)"},
           "built": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with_rounds = sum(1 for v in out.values() if v["rounds"])
    print(f"next card fighters: {len(out)} fighters, {len(out) - len(missing)} with country, {with_rounds} with round stats, "
          f"starter pages {stubs or 'none'}")
    if not a.check:
        json.dump(doc, open(os.path.join(data, "next_card_fighters.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if missing:
        print(f"MISSING COUNTRY: {missing}"); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
