#!/usr/bin/env python3
"""Keep the Model page's "Everything since June" record current between full builds (12/16, Sean decision 7: Two records).

build_form.py writes model.json "recs" (every moneyline bet the published projections flagged) only on a full rebuild, which
needs the model sheet. This script applies the SAME rule to the graded event files already in form/data/events/:
a fight counts when it has a model block with a "rec" side and a result of kind "win" (draws and no contests are out);
stake = risk 1u on plus money, to win 1u on minus money, at the price listed with the projection.
Rows already in model.json are kept exactly as they are (the full build's own numbers); only fights missing from it are
added. Added rows take the published (US-regulated) close. The splits are recounted. Nothing else in model.json changes;
the "Current model (v4)" line is read from the model sheet and still needs the full build.

  python3 -I scripts/model_recs_refresh.py [--root DIR] [--check]
Exit 0 = written (or nothing to add); 1 = a kept row no longer matches its event (result changed) -> fix by full rebuild.
"""
import argparse, datetime as dt, glob, json, os, sys


def american_to_dec(a):
    if a is None:
        return None
    return 1 + a / 100 if a > 0 else 1 + 100 / (-a)


def r3(x):
    return None if x is None else round(x, 4)


def rec_row(e, f):
    m, res = f.get("model"), f.get("result") or {}
    if not m or res.get("kind") != "win" or not m.get("rec"):
        return None
    side = m["rec"]
    ml = (m[side] or {}).get("ml")
    won = res.get("winner") == side
    dec = american_to_dec(ml) if ml else None
    if dec:
        pnl = ((dec - 1) if ml > 0 else 1.0) if won else (-1.0 if ml > 0 else -1 / (dec - 1))
        risk = 1.0 if ml > 0 else 1 / (dec - 1)
    else:
        pnl = risk = None
    close = (f.get("odds") or {}).get("close") or {}
    pc = close.get("p")
    if pc is not None and side == "b":
        pc = 1 - pc
    return {"d": e["date"], "e": e["name"], "es": e["slug"], "n": f["n"], "pick": f[side]["name"], "opp": f["b" if side == "a" else "a"]["name"],
            "ml": ml, "win": (m[side] or {}).get("win"), "won": won, "pnl": r3(pnl), "risk": r3(risk),
            "close_p": r3(pc), "close_ml": close.get("ma" if side == "a" else "mb")}


def split(rs):
    w_ = sum(1 for x in rs if x["won"]); pn = sum(x["pnl"] or 0 for x in rs); rk = sum(x["risk"] or 0 for x in rs)
    return {"n": len(rs), "w": w_, "pnl": round(pn, 2), "risk": round(rk, 2)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    data = os.path.join(a.root, "form", "data")
    mp = os.path.join(data, "model.json")
    M = json.load(open(mp, encoding="utf-8"))
    have = {(r["es"], r["n"]): r for r in M["recs"]}
    added, drift, through, cards = [], [], None, set()
    for p in sorted(glob.glob(os.path.join(data, "events", "*.json"))):
        e = json.load(open(p, encoding="utf-8"))
        if e.get("status") != "final" or e["date"] < "2026-06-01":
            continue
        if any(f.get("model") for f in e["fights"]) and all((f.get("result") or {}).get("kind") for f in e["fights"]):
            through = max(through or e["date"], e["date"]); cards.add(e["slug"])
        for f in e["fights"]:
            row = rec_row(e, f)
            if not row:
                continue
            old = have.get((row["es"], row["n"]))
            if old is None:
                added.append(row)
            elif old["won"] != row["won"] or old["pick"] != row["pick"]:
                drift.append(f"{row['d']} {row['pick']}: model.json says won={old['won']}, event file says won={row['won']}")
    recs = sorted(list(M["recs"]) + added, key=lambda x: (x["d"], x["n"]), reverse=True)
    w = sum(1 for x in recs if x["won"])
    print(f"since June: kept {len(M['recs'])}, added {len(added)} -> {w}-{len(recs) - w}, {sum(x['pnl'] or 0 for x in recs):+.2f}u; "
          f"graded model cards through {through} ({len(cards)} cards)")
    for r in added:
        print(f"  + {r['d']} {r['pick']} ({r['ml']}) vs {r['opp']}: {'W' if r['won'] else 'L'} {r['pnl']:+.2f}u")
    if drift:
        print("RESULT DRIFT (run the full build):\n  " + "\n  ".join(drift)); return 1
    if not a.check:
        M["recs"] = recs
        M["splits"] = {"Favorites": split([x for x in recs if (x["ml"] or 0) < 0]), "Underdogs": split([x for x in recs if (x["ml"] or 0) > 0])}
        M["recs_through"] = through
        M["recs_cards"] = len(cards)
        M["recs_refreshed"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        json.dump(M, open(mp, "w", encoding="utf-8"), separators=(",", ":"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
