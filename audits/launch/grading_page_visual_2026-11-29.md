# Grading page at 390 px and desktop (C4, Nov 29)

Tool: `audits/launch/grading_page_visual_check.py`, on c4/grading-launch b9dc28f9. It uses headless Chrome with the site
read from a folder through request interception, so no web server is needed. The rules were set in the script header
before the first run:
- V1 no sideways scroll;
- V2 no console errors;
- V3 no offshore book named, in the page text or in any file the page fetched;
- V4 no unit stake;
- V5 no better or worse wording in the after-window section;
- V6 counts on every after-window tile, the small-sample note shown, no colour;
- V7 no stub card in the after-window section.

## Results
| Tree | 390 px | 1280 px |
|---|---|---|
| c4/grading-launch, no card 11 | PASS | PASS |
| c4/grading-launch + synthetic card 11 | PASS | PASS |
| same, `?labels=short` | PASS | PASS |
| combined tree in C1's order (launch-week, mobile-fixes, methodology-page, c4/grading-launch b9dc28f9) on main 6e2d8a25, no card 11 | PASS | PASS |
| combined tree + synthetic card 11 | PASS | PASS |
| combined tree + card 11, `?labels=short` | PASS | PASS |

On the combined tree, the final cache versions are app.js v43 and css v27. G3 passes (0 mismatches). The
after-window check A to E passes against the locked grader (268ac808). Every repo test passes. No small tap targets.

## Found and fixed
1. **Wording (V5).** The small-sample note read "no better-or-worse reading against the close". It now reads
   "no reading of the model against the close" (0253cddf). The locked grader's output and check E are unaffected,
   because E compares tile values, not the note.
2. **Book names in the check itself.** The first version copied scan_public's offshore regex, so the check named the
   books, and 0253cddf was pushed with 8 public-scan hits: the scan's failing exit code was hidden by a pipe. Fixed in
   b9dc28f9: the patterns are read from scripts/scan_public.py at run time. Public scan 0 hits. V3 still fails on a
   planted name. The regex remains in branch history at 0253cddf. The same list is already on main inside
   scan_public.py; a history rewrite would need Kirk's go.

## Left as is (waiting on Sean)
- The window table's note names the stub cards ("Cards 1-4 and 6 are grading stubs..."), per "keep the stub cards
  as-is until Sean answers".
- The window tiles keep their colour (-4.64u, +4.52u) and the line "Brier score: lower is better". The small-sample
  rule covers only the after-window section.
