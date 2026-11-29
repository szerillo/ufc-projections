"""Go/no-go gate G2 (fighter identities), Nov 29. Reads the site data either live (--base URL) or from a checkout (--dir).
PASS needs all three: (1) the MW Bruno Silva has his own file and the main Bruno Silva file holds none of his fights;
(2) Jean Silva's DOB is in 1996; (3) Mitchell vs Yousaf (Nov 21) has both fighter slugs and both files exist.
Usage: python3 -I check_gate_g2.py --base https://szerillo.github.io/ufc-projections   |   --dir <repo checkout>"""
import argparse, json, sys, time, urllib.request
ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
g.add_argument("--base"); g.add_argument("--dir"); a = ap.parse_args()
def get(rel):
    try:
        if a.dir: return json.load(open(f"{a.dir}/{rel}", encoding="utf-8"))
        with urllib.request.urlopen(f"{a.base}/{rel}?t={int(time.time())}", timeout=30) as r: return json.load(r)
    except Exception: return None
MW_ID = "12ebd7d157e91701"   # UFCStats fighter-details id of the middleweight Bruno Silva (data/fighter_disambig.json)
EV = "form/data/events/2026-11-21-ufc-fight-night-prochazka-vs-stirling.json"
res = []
mw, main_ = get("form/data/fighters/bruno-silva-mw.json"), get("form/data/fighters/bruno-silva.json")
leak = main_ and MW_ID in json.dumps(main_.get("bio", {}))
res.append(("Bruno Silva split", bool(mw) and bool(main_) and not leak,
            f"bruno-silva-mw.json {'present' if mw else 'MISSING'}; main file bio {'is the MW fighter' if leak else 'ok'}"))
js = get("form/data/fighters/jean-silva.json"); dob = ((js or {}).get("bio") or {}).get("dob")
res.append(("Jean Silva DOB", bool(dob) and dob.startswith("1996"), f"dob {dob}"))
ev = get(EV); f = next((x for x in (ev or {}).get("fights", []) if {x["a"]["name"], x["b"]["name"]} == {"John Mitchell", "Shoaib Yousaf"}), None)
sl = [f[s].get("slug") for s in "ab"] if f else [None, None]
ok3 = all(sl) and all(get(f"form/data/fighters/{s}.json") for s in sl)
res.append(("Mitchell vs Yousaf links", ok3, f"slugs {sl}"))
for n, ok, why in res: print(f"{'PASS' if ok else 'FAIL'}  {n}: {why}")
print("GATE G2", "PASS" if all(r[1] for r in res) else "NO-GO"); sys.exit(0 if all(r[1] for r in res) else 1)
