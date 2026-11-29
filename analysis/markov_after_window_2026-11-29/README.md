# After-window grader (C4, Nov 29 2026)

Grades every Markov card after the locked 10-card window, so card 11 (Dec 5) and later cards can be quoted from a
locked script. The window grade itself (../markov_grading_2026-11-29/, out.json b3b3e083) is unchanged and is not
recomputed here. Kirk's go (Nov 29): build and lock it. Whether card 11 numbers are quoted stays Sean's call.

## Files
| File | What |
|---|---|
| grade_after_window.py | the grader. Reads data/manifest.json, data/cards/*.json and Fight Form event results; grades cards with no grading_window_index (or one above 10). Refuses a tree that does not carry exactly 10 window tags |
| grade_after_window_v1_preguard.py | the same grader before the tag-count guard was added (kept so the registered L4 run reproduces) |
| PREREG.md | pass rules, written before the script (sha256 a7898b85...) |
| check_after_window.js | page check A to E; E compares the page's after-window tiles with this grader's output (`--after-json`) |
| make_c11.sh | builds the test site: a copy of the repo with card 10 under slug zz-synthetic-card-11 and no window index |
| out_test_site_card11.json | grader output on the test site (built from c4/grading-launch 4895e847) |
| out_grading_launch_4895e847.json | grader output on the merge unit itself: 0 cards after the window |
| run.txt | every command and result below |

## Rules and results
| Rule | Result |
|---|---|
| L1 real tree, no card after the window: 0 cards, exit 0 | PASS on c4/grading-launch 4895e847 |
| L2 test site: grader equals the page's after-window tiles | PASS (check E: 9 tiles + fight counts) |
| L3 test site: the five Briers and their n equal card 10 in the locked out.json | PASS 7/7: shrunk 0.2189, close 0.2378, raw 0.2080 (n=11); P(dec) 0.2957, market GTD 0.2445 (n=11) |
| L4 window cards never included | PASS with v1, as registered: synthetic card tagged 10 gives 0 cards; tags removed from cards 1-9 gives exactly those 9 cards plus the synthetic one, without card 10. The final grader refuses both inputs, which is stricter (exactly 10 window tags required) |
| L5 E fails on a mismatch | PASS (grader output edited to shrunk 0.2201 and vetoes 3-1: E names both) |
| L6 lock on a branch off the staged lock fa86146a, audit-locks untouched | this commit |

Extra observation (not a registered rule): in L4b the grader, written independently of the window grader, reproduces
the locked window headline from the card files: 125 graded fights, 109 with an official close, shrunk 0.2496 vs close
0.2393.

## Changes after the rules were written (all recorded in run.txt)
1. **Rounding.** P(dec) Brier on the test site is exactly 0.29565. A plain Python float sum lands at 0.2956499... and
   rounded down to 0.2956, while the page and the window grader print 0.2957. The grader now rounds half-up after a
   10-place round. No rule changed.
2. **Tag-count guard.** The first L1 run used main 6e2d8a25, which has no window tags yet (they arrive with
   c4/grading-launch). There the grader counted 2 graded cards as after-window. The grader now refuses any tree
   without exactly 10 window tags (exit 2), and L1 was run on c4/grading-launch. v1 is kept for the L4 record.

## Use (card 11, Dec 6)
```
python3 -I grade_after_window.py --repo <main checkout after results> --out card11_out.json
node check_after_window.js --locked <window out.json> --root <main checkout> --after-json card11_out.json --g3 <grading_page_check.js>
```
Card 11 numbers come from card11_out.json, and only after that file is itself locked (new MANIFEST line), with E
passing. The small-sample rule applies: below 100 fights with an official close, no better-or-worse reading against
the close.
