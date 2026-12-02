#!/usr/bin/env python3
"""R1 and R3 of audits/launch/internal_notes/PREREG.md, on two local GitHub Pages builds (github-pages 233, Jekyll 3.10).

  python3 -I pages_build_check.py --src <checkout with _config.yml> --before <site built without it> --after <site built with it>

R1 every output file whose source is not excluded is byte-identical; the files that disappear are exactly those whose
   source is excluded (an .md's rendered .html counts with its .md); nothing appears.
R3 the after-site, served on 127.0.0.1, answers 404 for every excluded path (and each .md's .html) and 200 for a public
   sample. Exit 0 PASS, 1 FAIL."""
import argparse, functools, hashlib, http.server, os, subprocess, sys, threading, urllib.error, urllib.request
ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True); ap.add_argument("--before", required=True); ap.add_argument("--after", required=True)
a = ap.parse_args()
sys.path.insert(0, os.path.join(a.src, "scripts"))
from post_merge_check import exclude_patterns, pages_excluded  # noqa: E402

pats = exclude_patterns(open(os.path.join(a.src, "_config.yml")).read())
tracked = set(subprocess.check_output(["git", "ls-files"], cwd=a.src, text=True).split())
def tree(d): return {os.path.relpath(os.path.join(r, f), d): hashlib.sha256(open(os.path.join(r, f), "rb").read()).hexdigest() for r, _, fs in os.walk(d) for f in fs}
def source(q):  # the repo path an output file comes from
    if q in tracked: return q
    if q.endswith(".html") and q[:-5] + ".md" in tracked: return q[:-5] + ".md"
    if q.endswith("/index.html") and q[:-10] + "README.md" in tracked: return q[:-10] + "README.md"
    return q   # theme assets etc.
B, A = tree(a.before), tree(a.after)
planned = {q for q in B if pages_excluded(source(q), pats)}
gone, new = set(B) - set(A), set(A) - set(B)
changed = [q for q in set(A) & set(B) if A[q] != B[q]]
fails = 0
def check(name, ok, detail=""):
    global fails; print(("ok   " if ok else "FAIL ") + name + ("" if ok else f"  {detail}")); fails += not ok
print(f"before {len(B)} files, after {len(A)}; planned internal {len(planned)}")
check("R1 files gone == planned internal set", gone == planned, f"gone-not-planned {sorted(gone - planned)[:6]}, planned-not-gone {sorted(planned - gone)[:6]}")
check("R1 no file appears", not new, sorted(new)[:6])
check("R1 every remaining file byte-identical", not changed, sorted(changed)[:6])

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *x): pass
handler = functools.partial(Quiet, directory=a.after)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}/"
def status(p):
    try:
        with urllib.request.urlopen(base + p, timeout=10) as r: r.read(); return r.status
    except urllib.error.HTTPError as e: return e.code
internal = sorted(planned | {p for p in tracked if pages_excluded(p, pats) and not any(s.startswith(("_", ".")) for s in p.split("/"))})
not404 = [p for p in internal if status(p) != 404]
check(f"R3 {len(internal)} excluded paths return 404 (incl. rendered .html of each .md)", not not404, not404[:6])
sample = ["index.html", "form/app.js", "form/style.css", "form/corrections.html", "form/data/index.json", "embed.html"]
sample += sorted(p for p in A if p.startswith("embeds/"))[:1] + sorted(p for p in A if p.startswith("data/cards/") and p.endswith(".csv"))[:1]
sample += sorted(p for p in A if "/" not in p and p.endswith("_fight_form.html"))[:1]
bad = [(p, status(p)) for p in sample if status(p) != 200]
check(f"R3 public sample returns 200 ({len(sample)} paths)", not bad, bad)
srv.shutdown()
print("PASS" if not fails else f"FAIL: {fails}"); sys.exit(1 if fails else 0)
