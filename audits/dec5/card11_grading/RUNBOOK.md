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
| 0.1 | c4/grading-launch merged at its tip, **f96f8eff or later** (app.js v43): it carries the Dec 5 dry-run fixes (reference join for feed spellings; results after the daily flip) | C1 on Sean's go | live index.html loads `form/app.js?v=43` |
| 0.2 | audit-locks fast-forwarded to **268ac808** (c4/audit-locks-after-window-2026-11-29: the window lock fa86146a plus the after-window grader) | Kirk | `git show origin/audit-locks:analysis/markov_grading_2026-11-29/out.json \| sha256sum` starts b3b3e083, and `analysis/markov_after_window_2026-11-29/` exists |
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
Duclos, Jun Yong Park) already join. **The fix ships only if c4/grading-launch is merged at 4895e847 or later (now b9dc28f9).**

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

**2.2 Results (C1).** Works after the daily flip only with c4/grading-launch f96f8eff or later (before that, post_card_rebuild ignored "awaiting_results" events; found in the Dec 5 dry run). Pull the UFCStats results and run `python3 -I scripts/post_card_rebuild.py --results <file>`,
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

**2.6 Grade card 11 with the locked grader (C4).** Take the grader from audit-locks and check its hash before running it:
```
mkdir -p /tmp/aw && cd /tmp/aw && for f in grade_after_window.py check_after_window.js; do
  git -C MAIN show origin/audit-locks:analysis/markov_after_window_2026-11-29/$f > $f; done
git -C MAIN show origin/audit-locks:analysis/MANIFEST.txt | grep 'markov_after_window_2026-11-29/\(grade_after_window.py\|check_after_window.js\)$' \
  | sed 's#markov_after_window_2026-11-29/##' | sha256sum -c
python3 -I grade_after_window.py --repo MAIN --out card11_out.json
```
Pass: both hashes `OK`; the grader prints 1 card and its counts match 2.3. It refuses a tree without exactly 10 window
tags (exit 2): that means c4/grading-launch is not merged or a card file lost its tag. Fix the tree, not the grader.

**2.7 Page equals the locked grader (check E).**
```
node /tmp/aw/check_after_window.js --locked /tmp/locked_out.json --root MAIN --after-json /tmp/aw/card11_out.json --g3 TOOLS/audits/launch/grading_page_check.js
```
Pass: A to E all ok; E reads "page equals the locked after-window grader (9 tiles + counts)".

**2.8 Lock card 11's output (Kirk's go for the audit-locks commit).** Add `card11_out.json` and the 2.3 to 2.7 log
under `analysis/markov_after_window_2026-11-29/card11_2026-12-06/` with MANIFEST lines, as in the Nov 29 lock. Only
after that commit can card 11's Briers and unit results be quoted, and quoting them stays Sean's call. Until then the
page section is display-only.

**2.9 Record.** Save the outputs of 2.3 to 2.7 as `audits/dec5/card11_grading/run_2026-12-06.txt` on a C4 branch,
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
- Note: "n fights over 1 card: too few to judge alone. No colour, and no reading of the model against the close, until
  100 fights with an official close (set in advance: about the size of the 10-card window, which could not separate
  the model from the close either)."
- A table of card 11's bouts under it. The window tiles and table above are unchanged.

## 4. Quoting card 11 numbers
- **Locked grader (Nov 29):** analysis/markov_after_window_2026-11-29/grade_after_window.py on branch
  c4/audit-locks-after-window-2026-11-29 **268ac808**, sha256 3b8de647....
  - The rules were written before the script.
  - On the synthetic card 11 it equals the page's after-window tiles (check E), and card 10's entries in the locked
    window out.json (7/7).
  - The window grader and its out.json are unchanged.
- **The order is fixed:** grader output (2.6), then E passes (2.7), then the output is locked (2.8), then numbers may be
  quoted, on Sean's call. Counts from card_state_check.py may be quoted at any time.
- **Small-sample rule:** below 100 fights with an official close, there is no better-or-worse reading against the close,
  in posts as on the page.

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
| grader exit 2 "need 10" | window tags missing (c4/grading-launch not merged, or a card file rebuilt without its tag) | fix the tree; never edit the locked grader |
| check E fails | page and locked grader disagree | do not quote; C4 finds which side is wrong before anything is locked |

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

## Dry run of steps 2.6 and 2.7 (Nov 29, after the grader lock)
The commands were run as written, reading the staged lock branch c4/audit-locks-after-window-2026-11-29 (audit-locks is
not fast-forwarded yet) and using the synthetic card 11 test site as MAIN.

| Step | Result |
|---|---|
| hash check | both files OK against MANIFEST |
| grade | 1 card; output byte-identical to the locked out_test_site_card11.json |
| E | PASS |

## For C1 (GO_PUBLIC_CHECKLIST)
- **Item 5:** the audit-locks fast-forward goes to **268ac808**, not fa86146a. It contains fa86146a plus the after-window
  grader (two commits: PUBLIC_OK, then the lock). It is still a fast-forward of audit-locks 4b483497.
- **Main merge order:** unchanged. c4/grading-launch, at **4895e847** or later, is step 4 and takes app.js v43. The
  after-window grader has no main slot; it lives only on audit-locks.
- **Tools branch** for the Dec 6 steps: c4/card11-grading-runbook. Its sha is in Kirk's hand-off; it is never merged.

## End-to-end dry run (Nov 29, after the fixes)
audits/dec5/dryrun/: the whole path on a synthetic card 11 with the live feed spellings and real reference quotes.
Run 2 passed every step: preflight READY, flip, 14/14 official closes with the reference book, 14/14 results, card state
READY, G3, locked grader, A-E, visual check, idempotent rerun. Run 1 (before the fixes) is kept for the record.
