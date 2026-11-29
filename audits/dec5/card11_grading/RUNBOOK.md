# Card 11 (Dec 5, Adesanya vs Magomedov) grading runbook (C4, Nov 29)

Goal: grading card 11 after the card is mechanical. The locked 10-card grade never moves. Card 11 appears only in the
grading page's "After the window" section. Every step below has a command and a pass line.

Expected card file slug: `ufc-fight-night-adesanya-vs-magomedov` (the title-style slug cards 1-10 use; the cards.yml
slug `fn_adesanya_magomedov` is the odds-bot name). Use whatever slug C4's Markov build actually writes.

## Setup (every step)
Two checkouts: `TOOLS` = this branch (c4/card11-grading-runbook: preflight, card_state_check, the after-window
check, the G3 check), `MAIN` = a fresh clone of main, the data being checked. jsdom on NODE_PATH for the node checks.
```
git clone -q --branch c4/card11-grading-runbook https://github.com/szerillo/ufc-projections.git TOOLS
git clone -q https://github.com/szerillo/ufc-projections.git MAIN
```

## 0. Before the card (Tue Dec 1 to Fri Dec 4)

| # | Must be true | Owner | Check |
|---|---|---|---|
| 0.1 | c4/grading-launch merged at its tip, 4895e847 or later (step 4 of the merge order, app.js v43) | C1 on Sean's go | live index.html loads `form/app.js?v=43` |
| 0.2 | audit-locks fast-forwarded to the combined lock (out.json sha256 b3b3e083...) | Kirk | `git show origin/audit-locks:analysis/markov_grading_2026-11-29/out.json \| sha256sum` starts b3b3e083 |
| 0.3 | Odds bot collecting Dec 5 (dec5-cards-entry / cards.yml on main) | Kirk go, C1 merges | `data/fn_adesanya_magomedov_odds.json` exists on main |
| 0.4 | Repository secret BOOK_REF_VENUE set | Sean | the official-close step is not red for "BOOK_REF_VENUE is not set" |
| 0.5 | Card 11 card file built from the Markov trio, **with no grading_window_index** (the flags.json must not carry one) | C4 | `card_state_check.py` S2 ok (run it once the card file exists; S1/S3/S4 fail until after the card, as expected) |
| 0.6 | Official-close preflight READY on the confirmed list | C4 | see below |

Preflight (rerun after the bot's first Dec 5 pull, then Friday after the DRAFT list is renamed):
```
BOOK_REF_VENUE=<secret> python3 -I TOOLS/scripts/official_close_preflight.py --list MAIN/data/official/2026-12-05.txt \
  --date 2026-12-05 --sharp <sharp-tracker checkout> --repo MAIN --ref origin/main
```
Pass: `READY`. A `FIX` line means a name to settle before the card (add a grader alias); do not wait for the morning after.

**Name spellings (found Nov 29):** the odds bot's feed spells two fighters differently from the card: Sergey Spivak
(card: Serghei Spivac) and Elves Brenner (card: Elves Brener). The official-close join missed both, which would have
failed Spivac vs Pinto and Rebecki vs Brener on Dec 6. Fixed with two aliases on c4/grading-launch 4895e847 (cards 8-10
unchanged). The preflight on a stand-in bot file with the live spellings flags exactly those two bouts without the fix
and is READY with it. The other feed spellings (Ian Garry, Sharaputdin Magomedov, Mehemmedeli Osmanli, Matthieu Letho
Duclos, Jun Yong Park) already join. **The fix ships only if c4/grading-launch is merged at 4895e847 or later.**

## 1. The card (Sat Dec 5)
Prelims about 15:00Z; main card about 18:00Z; main event about 21:00Z (the reference schedule and cards.yml agree on 15:00Z).
Nothing to run.

## 2. Morning after (Sun Dec 6)

**2.1 Post-card workflow, 15:41Z (automatic).** It moves card 11 out of upcoming (event awaiting_results, manifest graded),
then writes the official close into the card file.
- Green: go to 2.2.
- Red at "Official close": the log names each bout without a quote. Compare with the Friday preflight. If the gap is
  real (no quote existed), rerun the workflow by hand with `allow_missing` = a one-line reason. That writes the rest
  and logs the reason in audits/official_close/overrides.log. Never edit close values by hand.

**2.2 Results (C1).** Pull the UFCStats results and run `python3 -I scripts/post_card_rebuild.py --results <file>`,
as on Nov 25 (audits/post_card/results_ufcstats_<date>.txt). The event goes final. Until this lands, the grading page
shows no card 11 rows at all (no result, no row). That is expected, not a failure.

**2.3 Card state (C4).** Pull MAIN first (`git -C MAIN pull -q`):
```
python3 -I TOOLS/audits/dec5/card11_grading/card_state_check.py --slug ufc-fight-night-adesanya-vs-magomedov --repo MAIN
```
Pass: `READY` (S1 graded, S2 outside the window, S3 official close ran and every bout is closed or listed missing with
a reason, S4 event final and every bout has a result). The last line gives the count of bouts with an official close.

**2.4 G3, the locked 15 (C4 or Kirk).**
```
git -C MAIN show origin/audit-locks:analysis/markov_grading_2026-11-29/out.json > /tmp/locked_out.json
node TOOLS/audits/launch/grading_page_check.js --locked /tmp/locked_out.json --url https://szerillo.github.io/ufc-projections/
```
Pass: `PASS: page = locked out.json, 0 mismatches`. A FAIL here with card 11 present means card 11 leaked into the
window (most likely a grading_window_index of 1-10 on its card file): fix the card file, never the lock.

**2.5 After-window section (C4).**
```
node TOOLS/audits/launch/after_window/check_after_window.js --locked /tmp/locked_out.json --root MAIN
```
Pass: `PASS: after-window section is separate, counted, neutral, and the locked 15 hold`. That covers:
- A: G3 passes with card 11 present;
- B: the section renders apart from the window tiles;
- C: every tile states its fights (or flags or dogs) and cards;
- D: below 100 fights, no colour and the small-sample note.

**2.6 Record.** Save the outputs of 2.3 to 2.5 as `audits/dec5/card11_grading/run_2026-12-06.txt` on a C4 branch,
with the main commit they ran on. Do not merge it.

## 3. What the page shows at about 11 fights
- Heading: "After the window · 1 card since the 10-card grade", and a line saying it is kept out of the window tiles.
- Nine tiles, each with its count and cards:
  - cards graded (n fights);
  - win % Brier shrunk and official close (n fights, 1 card);
  - P(dec) and market GTD Brier (n fights, 1 card);
  - flags W-L and result (n flags, 1 card);
  - D-code vetoes W-L and shadow result (n dogs, 1 card).
- No green or red anywhere in the section, and no wording that the model is better or worse than the close.
- Note: "n fights over 1 card: too few to judge alone. No colour and no better-or-worse reading against the close until
  100 fights with an official close (set in advance: about the size of the 10-card window, which could not separate
  the model from the close either)."
- A table of card 11's bouts under it. The window tiles and table above are unchanged.

## 4. Quoting card 11 numbers
The page computes the after-window values itself; no locked script does yet. Per the reproducibility rule, card 11
Briers, flag results and veto results are **NOT REPRODUCIBLE** in any doc, post or pod until a script and its output
are locked on audit-locks with sha256 lines in MANIFEST. Counts (bouts, closes, results) from card_state_check.py may
be quoted. **Open for Kirk:** either (a) C4 adds an after-window mode to grade_window.py, locks it and its output
before card 11 is quoted, and adds a page-vs-lock check like G3; or (b) the after-window section stays display-only and
its numbers are never quoted. C4 recommends (a) if card 11 numbers are wanted for the Dec 6 to 8 posts or pods.

## 5. If something is off

| Symptom | Likely cause | Action |
|---|---|---|
| Post-card run red: BOOK_REF_VENUE not set | secret missing (0.4) | Sean adds it; rerun the workflow |
| Post-card run red: bouts without a quote | name split or no quote (as Almabayev on card 10) | check the preflight; dispatch with allow_missing and a reason |
| card_state S3: no close_official_status | post-card step has not run since the card file landed, or the card file was rebuilt after it ran (a rebuild drops the close) | wait for the next 15:41Z run or dispatch it; the recompute is deterministic |
| card_state S4: event not final | results step 2.2 not done | C1 runs it |
| G3 FAIL after card 11 | card 11 counted in the window | check grading_window_index on its card file; must be absent or above 10 |
| check_after_window B fails | no card 11 rows yet (no results) or the page is not v43 | finish 2.2; check 0.1 |
| check_after_window D fails | colour or note changed | do not publish; C4 fixes the page |

## Tools on this branch
- `card_state_check.py` (new). Synthetic card 11: READY. Card 10: fails S2 (it is window card 10). No official close:
  fails S3. No results: fails S4 (event awaiting_results, 0/12). No card file: NOT READY.
- Also on this branch: `scripts/official_close_preflight.py` + tests 6/6 (merged in from c4/dec5-close-preflight) and
  `audits/launch/after_window/` (check_after_window.js, make_c11.sh), from c4/grading-launch, which this branch is based on.
  None of these needs to be on main; they run from TOOLS against MAIN.

## Dry run of this runbook (Nov 29)
Run as written from TOOLS (this branch). MAIN was a stand-in for main after Dec 6: the c4/grading-launch tree plus a
synthetic card 11 (card 10 under a new slug, no window index). Step 2.4 used `--root MAIN` instead of `--url`.

| Step | Result |
|---|---|
| 0.6 preflight, real Dec 5 DRAFT list | NOT READY on one item only: no Dec 5 odds-bot file yet (item 0.3). All 14 bouts join to the reference book with quotes |
| 2.3 card_state_check | READY (11 bouts with an official close, 12/12 results) |
| 2.4 G3 | PASS, 0 mismatches |
| 2.5 check_after_window | PASS |
