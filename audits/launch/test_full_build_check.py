"""Tests for full_build_check.py (Nov 29). Needs --old (main checkout) and --new (a sheet-less scratch build of
main + fighter-disambig). Builds temp copies of form/data and checks each case gives the expected verdict.
  T1 sheet-less build as is                    -> REFUSED (C1)
  T2 same build with main's sheet/model/odds blocks carried back (what a build with the sheet ID keeps) -> OK
  T3 T2 plus one graded result changed          -> REFUSED (C3)
  T4 T2 plus one fighter file deleted           -> REFUSED (C4)
  T5 T2 with the old index "built" stamp        -> REFUSED (C5)
Usage: python3 -I audits/launch/test_full_build_check.py --old <main> --new <scratch build>"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile
ap = argparse.ArgumentParser(); ap.add_argument("--old", required=True); ap.add_argument("--new", required=True); a = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); CHK = os.path.join(HERE, "full_build_check.py")
sys.argv = ["x", "--old", a.old, "--new", a.new]; src = open(CHK).read()
ns = {}; exec(compile(src.split("O, N = events")[0], "chk", "exec"), ns)   # reuse norm/events helpers only
def copy_tree(src_root):
    d = tempfile.mkdtemp(); shutil.copytree(f"{src_root}/form/data", f"{d}/form/data"); return d
def run(new): return subprocess.run([sys.executable, "-I", CHK, "--old", a.old, "--new", new], capture_output=True, text=True)
def carry(root):   # put main's sheet/model/proj_src/odds blocks back on the matching fights
    O = ns["events"](a.old)
    for p in glob.glob(f"{root}/form/data/events/*.json"):
        e = json.load(open(p, encoding="utf-8")); ch = 0
        for f in e["fights"]:
            k = (e["slug"], frozenset((ns["norm"](f["a"]["name"]), ns["norm"](f["b"]["name"]))))
            if k in O:
                for x in ("sheet", "model", "proj_src", "odds"):
                    if O[k][0].get(x) is not None and f.get(x) is None: f[x] = O[k][0][x]; ch = 1
        if ch: json.dump(e, open(p, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
cases = []
t1 = copy_tree(a.new); cases.append(("T1 sheet-less build", run(t1), 1, "FAIL  C1"))
t2 = copy_tree(a.new); carry(t2); cases.append(("T2 sheet blocks kept", run(t2), 0, "OK TO CONTINUE"))
t3 = copy_tree(t2)
p = sorted(glob.glob(f"{t3}/form/data/events/2026-11-21-*.json"))[0]; e = json.load(open(p)); f = e["fights"][0]
f["result"]["winner"] = {"a": "b", "b": "a"}[f["result"]["winner"]]; json.dump(e, open(p, "w"))
cases.append(("T3 one result flipped", run(t3), 1, "FAIL  C3"))
t4 = copy_tree(t2); os.remove(f"{t4}/form/data/fighters/jiri-prochazka.json"); cases.append(("T4 fighter file deleted", run(t4), 1, "FAIL  C4"))
t5 = copy_tree(t2); i = json.load(open(f"{t5}/form/data/index.json")); i["built"] = json.load(open(f"{a.old}/form/data/index.json"))["built"]
json.dump(i, open(f"{t5}/form/data/index.json", "w")); cases.append(("T5 old build stamp", run(t5), 1, "FAIL  C5"))
ok = 0
for n, p, code, needle in cases:
    good = p.returncode == code and needle in p.stdout; ok += good
    print(f"{'ok ' if good else 'BAD'} {n}: exit {p.returncode} (want {code}), '{needle}' {'found' if needle in p.stdout else 'MISSING'}")
for d in (t1, t2, t3, t4, t5): shutil.rmtree(d, ignore_errors=True)
print(f"{ok}/{len(cases)} as expected"); sys.exit(0 if ok == len(cases) else 1)
