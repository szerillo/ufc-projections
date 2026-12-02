"""Pages publishing guard (C1, Nov 29 2026; audits/launch/internal_notes/PREREG.md).
Fails when a tracked file outside the public set would be published by GitHub Pages, i.e. is not covered by
_config.yml's exclude list. Public set: root *.html pages, form/, data/ (except data/official/), embeds/.
Also unit-tests the exclude matching that post_merge_check.py uses.
  python3 -I scripts/test_pages_exclude.py"""
import pathlib, subprocess, sys
REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from post_merge_check import exclude_patterns, pages_excluded  # noqa: E402

fails = 0
def check(name, cond, detail=""):
    global fails
    print(("ok   " if cond else "FAIL ") + name + (f" ({detail})" if detail and not cond else "")); fails += not cond


def public(p):
    if "/" not in p: return p.endswith(".html")
    if p.startswith("data/official/"): return False
    return p.startswith(("form/", "data/", "embeds/"))


# 1 the matcher, on fixed examples (Jekyll 3.10: fnmatch without FNM_PATHNAME, or a prefix)
P = exclude_patterns('# c\ntitle: x\nexclude:\n  - "*.md"\n  - audits/\n  - data/official/\n  - cards.yml\nother:\n  - nope/\n')
check("exclude_patterns reads only the exclude list", P == ["*.md", "audits/", "data/official/", "cards.yml"], P)
for path, want in [("SHEET_MAP.md", True), ("markov/x/UFC_334.md", True), ("audits/round13/a.txt", True), ("data/official/2026-12-05.txt", True),
                   ("cards.yml", True), ("index.html", False), ("form/app.js", False), ("data/cards/ufc-334.csv", False),
                   ("embeds/ufc_334/card.html", False), ("nope/a.txt", False), ("audits_public.html", False)]:
    check(f"pages_excluded({path}) == {want}", pages_excluded(path, P) == want)

# 2 the real repo: config present, no .nojekyll (it would turn Jekyll off: _ folders published, exclude ignored)
cfg = REPO / "_config.yml"
check("_config.yml exists", cfg.exists())
check(".nojekyll absent", not (REPO / ".nojekyll").exists())
pats = exclude_patterns(cfg.read_text() if cfg.exists() else "")
files = subprocess.check_output(["git", "ls-files"], cwd=REPO, text=True).split()
files = [f for f in files if not any(s.startswith(("_", ".")) for s in f.split("/")) and (REPO / f).exists()]
leak = [f for f in files if not pages_excluded(f, pats) and not public(f)]
check("every published tracked file is in the public set", not leak, f"{len(leak)}: {leak[:8]}")
hidden_public = [f for f in files if pages_excluded(f, pats) and public(f)]
check("no public file is excluded", not hidden_public, f"{hidden_public[:8]}")
DEFAULTS = ["Gemfile", "Gemfile.lock", "node_modules", "vendor/bundle/", "vendor/cache/", "vendor/gems/", "vendor/ruby/"]
check("Jekyll 3 default excludes are repeated (a user list replaces them)", all(d in pats for d in DEFAULTS), [d for d in DEFAULTS if d not in pats])
md = [f for f in files if f.endswith(".md") and not pages_excluded(f, pats)]
check("no .md is published", not md, f"{md[:8]}")

print("PASS" if not fails else f"FAIL: {fails}")
sys.exit(1 if fails else 0)
