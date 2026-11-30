# Forward (cards 9-10) and retrospective (cards 1-8) split of the locked 10-card grade (C4, Nov 30 2026)

Why: a leakage check on Nov 30 found that only cards 9 and 10 had their projections committed before the first fight
(card 9: 87 h, card 10: 56 h by GitHub push time). Cards 1-8 entered the repo after their fights (Nov 10, Nov 29). This lock gives the
grading page (option 2 or 3) locked numbers for each group. **No new grading code**: run_forward.py runs the locked
grade_window.py (sha256 225e7147) verbatim, checks it reproduces the locked out.json, then calls its own block() on
cards 9-10 and splits the D-code shadow by card. The retrospective numbers equal out.json `cards1_8`.

Reproduce (from analysis/markov_grading_2026-11-29, site = c4/grading-launch ca4d12ef or any tree with the same card files):
`python3 -I forward_9_10/run_forward.py <ufc-projections> forward_9_10/out_forward.json` (byte-identical on two runs).

| Tile | Forward, cards 9-10 | Retrospective, cards 1-8 |
|---|---|---|
| Graded fights | 24 | 101 |
| Win % Brier, shrunk / official close (n) | 0.2627 / 0.2286 (22) | 0.2462 / 0.2420 (87) |
| Win % Brier, raw / close on raw fights (n) | 0.3050 / 0.2286 (22) | 0.2778 / 0.2384 (75) |
| P(dec) Brier / market GTD (n) | 0.2911 / 0.2843 (23) | 0.2254 / 0.2113 (88) |
| Secondary all-books: shrunk / close (n) | 0.2651 / 0.2250 (24) | 0.2447 / 0.2309 (90) |
| D-code shadow | 2-2, +2.23u | 7-14, +2.29u |

Note: card 10 bout 11 (Lorenz vs Nurgozhay) has a market GTD (17.8) only in the locked card 10 doc, not in a pre-start commit;
without it the forward P(dec) row is 0.3034 / 0.2958 (22).
Small sample: 24 forward fights. No colour and no better/worse reading against the close below 100 forward fights.

**check_after_window_split.js**: the locked markov_after_window_2026-11-29/check_after_window.js (7d0df411) with two edits
only (7 diff lines): it passes `--forward <out_forward.json>` through to G3, and counts window tiles as every `.stats`
block except the after-window one. Needed because the locked copy fails A and B on a two-group page by design (it was
written for one group); its item E passes unchanged. Verified Nov 30 on a card-11 copy of the option-2 tree: A to E PASS.
