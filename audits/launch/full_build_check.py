"""Tuesday full-build check (launch gate G2 prep, Nov 29 2026). Compares the site data of a fresh full build_form.py run
(--new, a checkout after the build) with main (--old) and refuses anything a bad build would do. Read-only.
PASS needs every check:
  C1 sheet/model kept: every fight with a sheet, model or proj_src block on main still has it (a build without the sheet
     ID drops these silently; this is the main risk)
  C2 odds kept: every fight with an odds block on main still has one
  C3 results unchanged: winner, method and round equal for every fight graded on main (matched by fighter-name pair)
  C4 nothing lost: no event or fighter file removed; the upcoming list unchanged
  C5 build stamp: index.json "built" is newer than main's
  C6 identities: check_gate_g2.py --dir <new> passes (Bruno Silva split, Jean Silva DOB, Mitchell vs Yousaf links)
Usage: python3 -I audits/launch/full_build_check.py --old <main checkout> --new <build checkout>"""
import argparse, glob, json, os, subprocess, sys, unicodedata
ap = argparse.ArgumentParser(); ap.add_argument("--old", required=True); ap.add_argument("--new", required=True); a = ap.parse_args()
import re
# names match across builds; a disambiguation label such as "Bruno Silva (MW)" matches the old merged name
norm = lambda s: re.sub(r"\s*\([^)]*\)\s*$", "", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()).strip()
def events(root):
    out = {}
    for p in glob.glob(f"{root}/form/data/events/*.json"):
        e = json.load(open(p, encoding="utf-8"))
        for f in e["fights"]:
            out[(e["slug"], frozenset((norm(f["a"]["name"]), norm(f["b"]["name"]))))] = (f, norm(f["a"]["name"]))
    return out
O, N = events(a.old), events(a.new)
res = []
def chk(name, bad, detail): res.append((name, not bad, detail))
miss = lambda keys: [k for k, (f, _) in O.items() if any(f.get(x) is not None for x in keys) and not (k in N and any(N[k][0].get(x) is not None for x in keys))]
m1 = miss(("sheet", "model", "proj_src"))
chk("C1 sheet/model kept", m1, f"{len(m1)} fights lost their sheet/model block" + (f" on cards {sorted({k[0] for k in m1})}" if m1 else ""))
m2 = miss(("odds",))
chk("C2 odds kept", m2, f"{len(m2)} fights lost their odds block")
def res3(f, first, ref_first):
    r = f.get("result") or {}; w = r.get("winner")
    if w in ("a", "b") and first != ref_first: w = {"a": "b", "b": "a"}[w]
    return (w, r.get("method"), str(r.get("round")))
diff = [k for k, (f, fa) in O.items() if (f.get("result") or {}).get("winner") is not None and k in N and res3(N[k][0], N[k][1], fa) != res3(f, fa, fa)]
gone = [k for k in O if k not in N]
chk("C3 results unchanged", diff, f"{len(diff)} graded fights changed result; {len(gone)} fights not found in the new build" + (f", e.g. {[(k[0], sorted(k[1])) for k in (diff + gone)[:3]]}" if diff or gone else ""))
ls = lambda r, d: {os.path.basename(p) for p in glob.glob(f"{r}/form/data/{d}/*.json")}
lost_e, lost_f = ls(a.old, "events") - ls(a.new, "events"), ls(a.old, "fighters") - ls(a.new, "fighters")
io, inew = json.load(open(f"{a.old}/form/data/index.json")), json.load(open(f"{a.new}/form/data/index.json"))
up = lambda i: sorted(x["slug"] for x in (i.get("upcoming") or []))
chk("C4 nothing lost", lost_e or lost_f or up(io) != up(inew) or gone,
    f"events removed {len(lost_e)}, fighter files removed {len(lost_f)} {sorted(lost_f)[:5]}, upcoming {up(io)} -> {up(inew)}")
chk("C5 build stamp", not inew["built"] > io["built"], f"built {io['built']} -> {inew['built']}")
g = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_gate_g2.py"), "--dir", a.new], capture_output=True, text=True)
chk("C6 identities (G2)", g.returncode != 0, " | ".join(l for l in g.stdout.splitlines() if l.startswith(("PASS", "FAIL"))))
added = ls(a.new, "fighters") - ls(a.old, "fighters")
print(f"Full-build check: old {a.old} vs new {a.new}\nnew fighter files: {len(added)} {sorted(added)[:6]}\n")
for n, ok, d in res: print(f"{'PASS' if ok else 'FAIL'}  {n}: {d}")
ok = all(r[1] for r in res); print("\nFULL BUILD", "OK TO CONTINUE (round-18 check + merge_main.sh next)" if ok else "REFUSED: do not commit this build")
sys.exit(0 if ok else 1)
