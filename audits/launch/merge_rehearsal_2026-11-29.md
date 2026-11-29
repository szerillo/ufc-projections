# Launch merge rehearsal (Nov 29 2026, 09:30Z)

This tests whether every launch branch merges into main together, and whether the combined site passes the gates. It ran in a local scratch tree that was never pushed; main is untouched. The merges themselves are Sean's call.

## Inputs
| Branch | Head |
|---|---|
| main | 6e2d8a25 |
| launch-week (price-freshness fix, LAUNCH_WEEK.md) | 436d807f |
| mobile-fixes | 96ab9963 |
| methodology-page (draft wording) | a8681c6f |
| c4/grading-page-patch | 62efe16e |
| Lock used for G3: c4/audit-locks-lock-2026-11-29 (staged, not yet on audit-locks) | fa86146a, out.json sha256 b3b3e083... |

## Merge order and conflicts
- **Order:** launch-week (fast-forward), mobile-fixes (clean), methodology-page, then c4/grading-page-patch.
- **The only conflict is the app.js cache line in index.html:** v39 vs v40, then v40 vs v41.
  - Resolved to **v42**, per Kirk's rule that the last merge takes the highest number.
  - css v27 and the favicon link (from mobile-fixes) came through without conflict.
- **form/app.js merged automatically.** The combined file parses and contains all three changes: #/how, public_notes, and C4's grading wording.

## Gates on the combined tree

| Check | Result |
|---|---|
| G3, grading page vs the staged lock (`grading_page_check.js --root`) | **PASS, 0 mismatches.** Wording present; the reference book is not named (name check run with the env variable set locally, not written anywhere) |
| G5, mobile_check.py at 390 px (36 pages plus #/how) | **PASS:** no sideways scroll, nothing sticking out, no console errors on any page. Home has no favicon 404 any more |
| G7, served tree | 4,099 served files; 0 naming an offshore book |
| G8, wording in app.js | Present (#/how and the grading page) |
| noindex.py | 59 served pages, 0 missing |
| scan_public.py vs origin/main | 280 files, 0 hits |
| Repo tests (scripts/test_*.py) | All pass: card guards 14/14, embed gate 5/5, fighter names 61/61, card status 5/5, manual method 7/7, manual price 8/8, odds-feed guard 23/23, official close 19/19, sheet_v47 25 PASS / 0 FAIL |

## Not covered here
- **G2** needs Tuesday's full build with the sheet ID; its dry run passes (gate_g2_prep_2026-11-29.md).
- **G6** is the live Actions history, so it can only pass after the merge.
- **Round-18 served-set check and merge_main.sh** run on the real merge, against whatever main is at that moment.

## Notes for the real merge
- **The grading page's stat labels are long on phones** ("WIN % BRIER · OFFICIAL CLOSE: US BOOKS PLUS ONE SHARP REFERENCE BOOK (SAME 109 FIGHTS)"). They fit, but read heavy. Shortening them is a wording call for C4 and Sean.
- **Branch hygiene, fixed today:** launch-week and dec5-golive tracked origin/main, so a plain `git push` from them was refused with the error hidden by `-q`.
  - Commits after 4abd9478 (launch-week) and d7dd4979 (dec5-golive) were only local until now.
  - Both were pushed by explicit refspec at 09:2xZ, and their upstreams now point at their own branches.
  - main was never touched.
