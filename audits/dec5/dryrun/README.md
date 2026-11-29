# Dec 5 card 11 readiness: end-to-end dry run (C4, Nov 29)

The card 11 path was run the way Dec 6 will run, on a local sandbox, with "today" set to 2026-12-06:
1. pre-card preflight;
2. the daily post-card flip;
3. the official close;
4. C1's results step;
5. card state;
6. G3;
7. the locked after-window grader and page checks;
8. a rerun.

Inputs:
- a synthetic card 11 with the 14 DRAFT bouts (placeholder model numbers);
- a stand-in odds-bot file with the live feed's spellings (Sergey Spivak, Elves Brenner and 5 others);
- the real reference-book quotes and schedule;
- a synthetic results file with one draw.

Rules (PREREG.md) were written before run 1. Run 1 found two bugs; the fixes were written to an addendum before any
edit, and run 2 repeated everything from scratch.

## Run 1 (before fixes)
| Step | Result |
|---|---|
| D3 official close | **FAIL on #1 Rebecki vs Brener and #12 Spivac vs Pinto, as predicted in the rules.** The step joins the reference schedule with the odds bot's spellings and a strict matcher, so "Sergey Spivak" and "Elves Brenner" find no schedule bout and lose their reference quote. Nothing was written, and the daily run would have stayed red |
| D1 preflight | not run in run 1 (driver error). Run on run 1's sandbox afterwards: the old preflight said READY, a false pass, because it joined the schedule with the list names, not the step's join |
| D4 results | **FAIL, not predicted: 0 results written.** post_card_rebuild.py wrote results only while flipping an event from "upcoming". After the 15:41Z job has flipped it to "awaiting_results", the runbook's results step (2.2) did nothing. Card 11 would never have graded until a full build |

## Fixes (c4/grading-launch)
- **official_close_card.py:** when the bot's names find no reference-schedule bout, retry with the card's official names
  and turn the result back to the bot's fighter_a. **This applies only to cards outside the locked window.** An
  unrestricted fallback moved 2 of 39 closes on cards 8-10, so the window keeps the locked builder's join exactly
  (0 of 39 move). Tests 22/22, with two new cases: the fallback gives the same close as clean names, and a window card
  still fails loud.
- **official_close_preflight.py:** now also runs the step's own join (`close_for`), so it can't pass a card the step
  would fail. On run 1's sandbox, with the fallback switched off, it flags exactly the two bouts; with the fix it is
  READY. Tests 6/6; the fixture's bot file now carries prices.
- **post_card_rebuild.py:**
  - fought events in "awaiting_results" now take results;
  - "final" events and events dated today or later are never touched;
  - an event with nothing new is not rewritten.
  
  Replaying the real Nov 25 results run reproduces commit ac92dff5 byte for byte, with old and new code alike. New
  scripts/test_post_card_rebuild.py: 8/8; the old script fails it.

## Run 2 (with fixes, from scratch)
| Rule | Result |
|---|---|
| D1 preflight | READY, 14/14 |
| D2 flip | Dec 5 out of upcoming in event, index and manifest; guard clean |
| D3 official close | 14/14 closed, 5 books each, reference book on every bout, nothing missing. Santos bouts each match their own prices: M. Santos -300 gives 0.718, Riley +200 gives 0.319 |
| D4 results | 14/14 written, event final, every winner on the right bout including both Santos fights; the draw grades as void |
| D5 card_state_check | READY |
| D6 G3 | PASS, locked 15 unchanged with card 11 present |
| D7 | locked after-window grader: 1 card, 13 graded fights; check_after_window A-E PASS; visual check PASS at 390 and 1280 |
| D8 rerun | no file changes |

All scripts/test_*.py pass; public scan exit 0.

## Finding on the locked window (no change made)
Two window bouts graded without a reference quote only because of spelling: Alatengheili vs Juan Diaz (card 9) and
Gabriel Lorenco vs Thomas Petersen (card 8). The locked grade stands as registered; this is noted for the record.

## Still needed for Dec 6 (not fixed here)
- Dec 5 odds-bot entry on main (dec5-cards-entry);
- the BOOK_REF_VENUE secret (Sean);
- card 11's real card file from C4's Markov run (Tue/Wed odds);
- c4/grading-launch merged at this tip.

Rerun: `REPO_SRC=... BOOK_REF_ENV=... SHARP=... AW_LOCK=... DRY=... ./run_dryrun.sh <work dir>`.
