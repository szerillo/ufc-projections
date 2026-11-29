"""Wednesday Dec 2 go/no-go runner (LAUNCH_WEEK.md gates). Runs every gate that a script can check and prints one table;
G4 (Sean's methodology OK), G9-G11 are decisions and print as MANUAL. Read-only: fetches the live site, reads GitHub
Actions run status with gh, scans origin/main's served tree. Writes nothing to the repo.
Usage (from a checkout of this repo, after git fetch):
  python3 -I audits/launch/gonogo.py [--base https://szerillo.github.io/ufc-projections] [--mobile] [--dm-slug <duration card>]
Exit 0 only if every automated blocking gate (G1 G2 G3 G5 G6 G7 G8) passes; MANUAL gates never make it pass on their own."""
import argparse, datetime as dt, json, os, subprocess, sys, tempfile, time, urllib.request
ap = argparse.ArgumentParser()
ap.add_argument("--base", default="https://szerillo.github.io/ufc-projections")
ap.add_argument("--mobile", action="store_true", help="run the 36-page phone check (about 2 minutes, needs playwright + Chrome)")
ap.add_argument("--dm-slug", default="ufc-fight-night-prochazka-vs-stirling")
a = ap.parse_args(); R = os.getcwd(); HERE = os.path.dirname(os.path.abspath(__file__)); B = a.base.rstrip("/")
def get(rel, js=True):
    with urllib.request.urlopen(f"{B}/{rel}{'&' if '?' in rel else '?'}t={int(time.time())}", timeout=60) as r:
        b = r.read(); return json.loads(b) if js else b.decode("utf-8", "replace")
def run(cmd, **k): return subprocess.run(cmd, capture_output=True, text=True, **k)
rows = []
def gate(g, name, fn, blocks=True):
    try: ok, why = fn()
    except Exception as e: ok, why = False, f"check failed to run: {e}"
    rows.append((g, name, "PASS" if ok is True else ("MANUAL" if ok is None else ("NOT RUN" if ok == "skip" else "NO-GO")), why, blocks))
def g1():
    idx, srch = get("form/data/index.json"), get("form/data/search.json")
    today = dt.date.today().isoformat()
    last_ev = max(e["date"] for e in idx["events"] if e["date"] < today)
    last_fight = max(x[2] for x in srch if x[2])
    return last_fight >= last_ev, f"newest fight in search.json {last_fight}; newest completed card {last_ev}"
def g2():
    p = run([sys.executable, "-I", f"{HERE}/check_gate_g2.py", "--base", B])
    return p.returncode == 0, " | ".join(l for l in p.stdout.splitlines() if l.startswith(("PASS", "FAIL")))
def g3():
    js = f"{HERE}/grading_page_check.js"
    if not os.path.exists(js): return "skip", "grading_page_check.js not on this checkout (it comes with C4's grading branch)"
    lk = run(["git", "-C", R, "show", "origin/audit-locks:analysis/markov_grading_2026-11-29/out.json"])
    if lk.returncode: return "skip", "locked out.json not on origin/audit-locks yet"
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); f.write(lk.stdout); f.close()
    p = run(["node", js, "--locked", f.name, "--url", B + "/"])
    return p.returncode == 0, (p.stdout.strip().splitlines() or ["no output"])[-1]
def g5():
    if not a.mobile: return "skip", "pass --mobile to run the 36-page phone check"
    out = tempfile.mkdtemp(); p = run([sys.executable, f"{HERE}/mobile_check.py", B, out, a.dm_slug], timeout=1200)
    res = json.load(open(f"{out}/mobile_check.json"))
    bad = [h for h, m in res.items() if m["sw"] > 391 or m["nover"] or m["errors"]]
    return not bad and len(res) >= 36, f"{len(res)} pages; problems: {bad[:5] or 'none'}"
WF = ["Price freshness check (fight weekend, report only)", "Pull UFC odds", "Pull UFC odds (card-night loop)", "Post-card rebuild", "Card sync check", "pages-build-deployment"]
def g6():
    p = run(["gh", "run", "list", "-R", "szerillo/ufc-projections", "-L", "100", "--json", "workflowName,status,conclusion,createdAt"])
    last = {}
    for r in json.loads(p.stdout):
        if r["status"] == "completed" and r["workflowName"] not in last: last[r["workflowName"]] = r
    bad = [f"{w}: {last[w]['conclusion']} {last[w]['createdAt'][:16]}" if w in last else f"{w}: no completed run" for w in WF
           if w not in last or last[w]["conclusion"] not in ("success", "skipped")]
    return not bad, "all green" if not bad else "; ".join(bad)
def g7():
    sys.path.insert(0, R + "/scripts"); import main_guard as G
    n, hits = G.served_scan("origin/main")
    return not hits, f"{n} served files on origin/main; files naming an offshore book: {len(hits)} {list(hits)[:3]}"
def g8():
    app = get("form/app.js", js=False)
    has = "US books plus one sharp reference book" in app
    return has, ("public wording present in live app.js" if has else "wording not live yet (comes with the methodology / grading merges)") + "; Sean's answer to Needs Sean 7/8 is still the deciding check"
gate("G1", "Data current", g1); gate("G2", "Fighter identities", g2); gate("G3", "Grading page = locked numbers", g3)
gate("G4", "Methodology page approved", lambda: (None, "Sean's OK in writing"))
gate("G5", "Mobile", g5); gate("G6", "Workflows green", g6); gate("G7", "Public hygiene (served tree)", g7); gate("G8", "Close wording", g8)
gate("G9", "Dec 5 card ready", lambda: (None, "UFC.com check + card guard on the dec5-golive merge tree (blocks Friday, not launch)"), blocks=False)
gate("G10", "Search visibility", lambda: (None, "Sean's noindex decision"), blocks=False)
gate("G11", "Repo private flip", lambda: (None, "Sean's call"), blocks=False)
print(f"Go/no-go run {dt.datetime.now(dt.timezone.utc).isoformat(timespec='minutes')} against {B}\n")
print(f"{'Gate':5} {'Result':8} {'Blocks':6} Check / detail")
for g, n, s, why, bl in rows: print(f"{g:5} {s:8} {'yes' if bl else 'no':6} {n}: {why}")
auto = [r for r in rows if r[4] and r[2] != "MANUAL"]
ok = all(r[2] == "PASS" for r in auto)
print("\nAUTOMATED BLOCKING GATES:", "ALL PASS (manual gates still need their sign-off)" if ok else "NOT READY")
sys.exit(0 if ok else 1)
