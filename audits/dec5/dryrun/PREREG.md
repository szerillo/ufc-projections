# Dec 5 card 11 readiness: end-to-end dry run (C4, Nov 29). Pass rules written before the run.
Sandbox: local clone of c4/grading-launch 43ecb0e7; nothing pushed from it. Inputs:
- synthetic card 11 file (slug ufc-fight-night-adesanya-vs-magomedov, date 2026-12-05, no window index) with the 14
  DRAFT bouts, built on card 10's structure; model numbers are placeholders (this tests plumbing, not the model);
- synthetic event file + index entry for Dec 5 (status upcoming), manifest entry (upcoming);
- stand-in odds-bot file data/fn_adesanya_magomedov_odds.json with the live feed spellings (Sergey Spivak, Elves Brenner,
  Ian Garry, Sharaputdin Magomedov, Mehemmedeli Osmanli, Matthieu Letho Duclos, Jun Yong Park), 4 US books per bout,
  bouts 20 min apart from 15:00Z, committed before the start; Mairon Santos and Gabriel Santos bouts priced very
  differently so a cross-join would show;
- the real reference-book quotes and schedule (sharp-tracker, quotes before the start);
- a synthetic results file for post_card_rebuild --results.
Day "today" for the scripts: 2026-12-06.

D1 preflight READY on the sandbox.
D2 post-card flip: Dec 5 out of upcoming in event, index and manifest; card guard clean.
D3 official close: all 14 bouts get close_official with ref_book true and 2+ books; status lists no missing bout;
   the two Santos bouts each match their own prices.
   HYPOTHESIS stated before the run: D3 will FAIL on Spivac vs Pinto and Rebecki vs Brener, because the reference
   schedule join (ref_close) uses the odds-bot names with the strict matcher (no aliases), and D1 will wrongly say
   READY because the preflight joins the schedule with the list names. If so: fix both, rerun everything from scratch.
D4 results: event final, 14/14 results, Santos winners on the right bouts.
D5 card_state_check READY.
D6 G3 PASS against the locked out.json (locked 15 unchanged with card 11 present).
D7 locked after-window grader (hash-checked copy from 268ac808) grades 1 card; check_after_window A-E PASS;
   grading_page_visual_check PASS at 390 and 1280.
D8 rerunning the post-card steps changes nothing.
Any fix must leave cards 8-10's official closes unchanged (recompute, 0 of 39 move) and keep official_close tests passing.

## Addendum after run 1 (written before any fix; run 1 log kept as run1.log)
Run 1: D3 failed as hypothesised (#12 Spivac vs Pinto, #1 Rebecki vs Brener: no reference quote). D1 did not run (the
preflight is not on c4/grading-launch; driver error). New, not hypothesised: D4 wrote 0 results, because
post_card_rebuild.py writes results only while flipping an event from "upcoming"; after the daily job has flipped it to
"awaiting_results", a later --results run does nothing.
Fix A rules (official_close_card.py + preflight):
 A1 strict bot-name schedule join first (unchanged); only when no schedule bout matches, retry with the card's names.
 A2 cards 8-10 recompute: 0 of 39 closes move. official_close tests pass, plus a new case for the fallback.
 A3 the preflight runs the post-card step's own join (close_for) when an odds-bot file exists, so it cannot say READY
    when the step would fail: run 1's sandbox must give NOT READY on exactly #1 and #12 with the old step code.
Fix B rules (post_card_rebuild.py):
 B1 a fought event in "awaiting_results" takes results from --results (final when all bouts have one).
 B2 "final" events and events dated today or later are never touched; an awaiting_results event with no new result is
    not rewritten.
 B3 the Nov 25 run reproduces: replaying audits/post_card/results_ufcstats_2026-11-25.txt on the state before ac92dff5
    gives the same event files as ac92dff5.
 B4 new tests pass; a second run changes nothing.
Then run 2 = the full dry run from scratch with the fixes, D1-D8 as written.
