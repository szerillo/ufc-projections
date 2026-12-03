# Dec 5 go-live branch (2026-11-28, branch dec5-golive, on main 14680204; DRAFT card until UFC.com confirms)

What is on it: dec5-spread-dryrun merged onto main (pre-card Markov inputs, BFO odds draft and D-code check, spread-lock dry run,
cards.yml entry fn_adesanya_magomedov, data/official/2026-12-05.DRAFT.txt). dec5-odds-feed-guard is left out: main already has
the newer, merged guard (14680204). One script fix: rehearse_go_live.sh now refuses with a plain message when the card has no
sheet export yet (it raised a Python traceback).

Rehearsal 2026-11-28 (scripts/rehearse_go_live.sh with CARD/SLUG/EVENT for Dec 5): REFUSED at the first step, as designed:
"no sheet export for fn_adesanya_magomedov on main yet". Nothing after that step can run before Sean publishes. The Friday
refresh dry run (same day) already showed steps 0, 1 and 1b green on the live feed, stopping at 2b for the same reason.
On this branch: odds guard tests 23/23, card guard PASS.

Friday order once Sean has published (Kirk):
**Tue/Wed before Friday (C4):** the Markov card 11 run follows C4's runbook on c4/dec5-card11-staging 074a5c70, `audits/dec5/markov_engine/RUNBOOK_TUE_WED.md`. Plan about 2 hours: there is no generic builder for the analysis doc, raw CSV, flags or sheet inputs.

**Friday sheet step, before Sean pastes the Markov inputs and enters the D codes in Calculator K (C1 runs it, Sean reads it):**
`python3 -I audits/dec5/golive/compare_dcode_vetoes.py audits/dec5/odds_draft/fn_adesanya_magomedov_odds_dcode.DRAFT.txt <C4's Tue/Wed *_sheet_inputs.csv>`
- It compares C4's Tue/Wed D-code veto list (C4 picks the dog per bout from the market price) with the Nov 27 list. On Nov 27 the vetoes were Amosov, Chokheli, Gnizditskiy, Osmanli, Rodrigues and Sosa.
- **Exit 0 SAME:** paste as planned.
- **Exit 1 FLIP:** a veto was added or dropped, or a dog switched sides. Show Sean each flagged line before the paste. The likeliest flips are the near pick'em bouts, Osmanli vs Andrusca (fight 11) and Gnizditskiy vs Satybaldiev (fight 9). If either one becomes the favorite, his veto falls away and the opponent (a minor feeder) may carry it. A veto only ever means no bet; it is never a reason to bet the other side.
- **Exit 2:** the two files don't name the same 14 bouts. Fix the input first; never paste over it.
- Amosov stays a veto under the letter of the rule unless Sean rules on the spirit (checklist item 20).
- The tests are in `test_compare_dcode_vetoes.py` (T1 to T5).

**The rename keeps all 14 lines byte-identical:** use `git mv` only. C4's official.txt is the same 14 lines, and any difference shows up as a FAIL in engine_keys and card_check.

1. UFC.com check, then `git mv data/official/2026-12-05.DRAFT.txt data/official/2026-12-05.txt` (the card guard needs that name).
   The DRAFT already follows UFC.com order as read Nov 29 (main event first). On the recheck, compare the order as well as the pairs, because the card guard matches pairs only. If it moved, reorder the list and rebuild the odds/D-code draft with the list as the 5th argument (audits/dec5/odds_draft/README.DRAFT.md). After Sean publishes, the site card must show the same order (ufc-site-card-sync ORDER step: reorder `fights`, never renumber `n`).
2. Confirm first_fight_utc / main_event_utc in cards.yml against UFC.com.
3. Round-18 served-set check + re-pin, then BR=dec5-golive SLUG=fn_adesanya_magomedov scripts/merge_main.sh.
4. CARD=... SLUG=fn_adesanya_magomedov EVENT=form/data/events/2026-12-05-<card>.json scripts/rehearse_go_live.sh
5. Spread lock preflight and lock (audits/forward_scoring/README.md section 1), before the first bout.
