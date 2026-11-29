# PREREG: stop publishing internal files on GitHub Pages (C1, Nov 29 2026)

Written and committed before any edit. Kirk's ask: fix the internal-notes exposure so it can ship with the launch merges.

## Problem (measured on a local GitHub Pages build, github-pages 233 / Jekyll 3.10, the version Pages runs)
- With no `_config.yml` and no `.nojekyll`, Pages publishes every tracked file outside `_` and `.` folders.
- On main that means 392 internal files (on the launch tree, 459), all answering 200 live:
  - audits/;
  - scripts/, including the Apps Script loader;
  - tests/;
  - markov/;
  - data/official/;
  - cards.yml;
  - the root runbooks.
- Every .md is served twice: as raw text, which can't carry noindex, and as a rendered .html page.
- Served scripts name offshore books (scripts/*.py, up to 21 times in one file). main_guard.served_scan skips .py, so G7 never saw it.
- No served file holds a sheet ID, the reference book's value, an email, a token or a real stake.
- No public page links to any internal file.

## Planned fix (smallest)
1. **A `_config.yml` with an `exclude:` list:** `*.md`, `audits/`, `scripts/`, `tests/`, `markov/`, `analysis/`, `data/official/`, `cards.yml`. Files stay in the repo; Pages stops publishing them.
2. **post_merge_check.py skips paths the exclude list covers.** Otherwise the first merge that touches audits/*.txt would fail, because the file 404s live by design. It also checks up to 5 excluded changed paths for a 404, so the exclusion is proven live.
3. **scripts/test_pages_exclude.py:** every tracked file Pages would still publish must sit in the public set. That set is the root *.html pages, form/, data/ (not data/official/), embeds/, and theme assets. A new internal folder then fails the tests until it is excluded or approved.

## Pass rules (all must hold; checked on main 6e2d8a25 and on the final launch tree with the branch merged)
- **R1 Public output unchanged.** Local Pages build before vs after:
  - every output file outside the planned internal set is byte-identical;
  - the files that disappear are exactly the planned internal set, nothing else;
  - no public file is lost.
- **R2 App renders the same,** run on the built output folder:
  - G3 grading_page_check.js vs the lock (out.json b3b3e083) PASS;
  - C4 grading_page_visual_check.py PASS;
  - raw_csv tape_check.py PASS (launch tree only; it needs prepublic-qa).
- **R3 Internal files 404 on a local build.** The built folder is served on 127.0.0.1:
  - every planned-internal path, including each .md's rendered .html, returns 404;
  - a sample of public paths returns 200: index.html, form/app.js, a data JSON, an embed page, a root widget, data/cards CSV.
- **R4** scan_public.py passes by its own exit code (0).
- **R5** noindex.py exit 0, 59/59.
- **R6** repo tests pass, including test_pages_exclude.py; post_merge_check's path filter is unit-tested (excluded vs public paths).

## Not in scope
- Removing files from the repo.
- History rewrites.
- Changing what the public site shows.

The repo itself stays public until G11, so these files remain readable on github.com.

## Addendum A (Nov 29, written before the edit): G7's served scan follows the real served set
**Problem.** `main_guard.served_scan` is used by merge_main.sh, the round-18 served-set check and gonogo G7. It treats every tracked file outside `_`/`.` folders as served, and it skips .py. So it reported 0 offshore names while five served scripts named offshore books.

**Change.** served_scan reads the tree's own `_config.yml` exclude list (same matcher as post_merge_check). It scans every published text file, code included; binary images and archives are still skipped.

**Pass rules:**
- **G-R1:** on main 6e2d8a25 (no `_config.yml`) the new scan reports the five scripts. The old one reported 0, so the gap is real and now caught.
- **G-R2:** on main + this branch, and on the final launch tree with this branch, it reports 0 hits. Its served set equals the tracked source files present in the local Pages build output, as a set.
- **G-R3:** the round-18 served_set_check, scan_public (own exit code), noindex and every repo test still pass on both trees.
