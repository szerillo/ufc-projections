# Grading page after the 10-card window (C4, Nov 29)

**Problem:** the grading page counted every manifest card with results. Once card 11 (Dec 5) is graded it would join
the 10-card tiles: tested on a synthetic card 11, all 15 locked numbers moved (graded fights 125 to 137, shrunk Brier
0.2496 to 0.2468, D-code 9-16 to 11-18). G3 would fail from Dec 6, and the published window grade would no longer
match its lock.

**Change (branch c4/grading-after-window):** the tiles and "Every graded fight" table use only cards with
grading_window_index 1-10. Later cards appear in an "After the window" section with their own tiles (labels start
"After the window:", so the G3 check never reads them) and their own table. Nothing is dropped.

Rules were written before the change (PREREG.md, sha256 03e84794...).
| Rule | Result |
|---|---|
| P1 no card 11: G3 PASS, page HTML byte-identical to c4/grading-page-patch | PASS (56,664 bytes identical) |
| P2 old code + synthetic card 11: G3 FAIL | FAIL as expected, 15 mismatches |
| P3 new code + synthetic card 11: G3 PASS, after-window section equals card 10's own numbers | PASS: 1 card, shrunk 0.2189 vs close 0.2378 on 11 fights, 12 table rows |
| P4 public scan 0 hits, no jsdom errors | PASS |

Merged in a scratch tree with c4/grading-short-labels: no conflict; G3 PASS default and `--short`, with and without card 11.

Rerun: `make_c11.sh <checkout> <out>`, then `node audits/launch/grading_page_check.js --locked <out.json> --root <out>`.

**Kirk's call:** the window is fixed at the locked 10 (conservative). The alternatives were a rolling last-10 or
cumulative tiles; either one needs a new lock after every card.
