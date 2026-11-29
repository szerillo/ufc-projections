# Tuesday Dec 1 full build (launch gate G2): runbook

This build ships the fighter-disambig fix (Bruno Silva split, shared-name bios such as Jean Silva's DOB) and fills the Mitchell vs Yousaf links. It is a full `scripts/build_form.py` run, so it needs the private sheet ID.

## Before you start
- **Sean's OK on the public label "Bruno Silva (MW)"** (Needs Sean 4).
- **`UFC_SHEET_ID` set in the environment that runs the build:** Sean's machine, or an environment secret Sean adds himself. Never paste it into chat, a file, a commit or a page.
- **Run it before the Dec 5 card goes into the upcoming slot.** A full build rebuilds event files from the odds feed, and card guard G3 then has to pass on the merge tree.

## Steps
1. **Clean tree on main, then merge the fix:**
   `git fetch origin && git switch -c full-build-2026-12-01 origin/main && git merge --no-ff origin/fighter-disambig`
2. **Build with fresh downloads** (no `--no-download`; the UFCStats and odds caches must be current):
   `UFC_SHEET_ID=... python3 scripts/build_form.py --cache /tmp/fb_cache` (the ID comes from the environment, never typed into a shared place)
3. **Check the build against main.** Have a clean main checkout at `<main>`, then:
   `python3 -I audits/launch/full_build_check.py --old <main> --new .`
   - It must end with `FULL BUILD OK TO CONTINUE`. Any FAIL means stop and don't commit.
   - **C1 FAIL means the build ran without the sheet ID.** That build drops the sheet/model blocks on the Sep 19, Sep 26 and Nov 21 cards (34 fights in the Nov 29 dry run).
4. **Commit on the branch,** then do the usual merge path:
   - round-18 served-set check on the final head, plus the MAIN_AT_CHECK re-pin;
   - `BR=full-build-2026-12-01 SLUG=fn_prochazka_stirling bash scripts/merge_main.sh` from that worktree;
   - push only on Kirk's go;
   - `post_merge_check.py --wait 600`.
5. **Live checks:**
   `python3 -I audits/launch/check_gate_g2.py --base https://szerillo.github.io/ufc-projections` must print GATE G2 PASS. `gonogo.py` G1 must still pass.

## What changes, expected
- **Form Figure refit:** every fighter's figure moves by about 0.1 to 0.3, so the diff touches about 2,470 files. This is normal for a full build.
- **One new fighter file:** bruno-silva-mw.json. His 11 MW bouts move off bruno-silva.json and show as "Bruno Silva (MW)".
- **index.json "built" stamp:** moves from Nov 10 to the build time.

## Checker tests (Nov 29)
`test_full_build_check.py`: 5 of 5 as expected.

| Case | Expected |
|---|---|
| A build without the sheet ID | REFUSED on C1 |
| The same build with main's sheet, model and odds blocks carried back (what a real build keeps) | OK |
| A flipped result | REFUSED on C3 |
| A deleted fighter file | REFUSED on C4 |
| An old build stamp | REFUSED on C5 |

The positive case is a simulation. The real build with the ID is Tuesday's first true run of this check.
