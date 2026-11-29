# Dec 5 Markov run (card 11): Tue Dec 1 / Wed Dec 2 runbook (C4)

This branch holds the inputs and tools. The engine itself stays out of the public repo: use the project copy
`claude/C4_Dec5_Card11/fn_adesanya_magomedov_sim_v41b.py`, in a work folder outside the checkout. Every step was
rehearsed on Nov 29 (bottom section).

Branch only. Nothing in this runbook merges, deploys, publishes or touches noindex. Sheet entries (Calculator J,
Main Card / Prelims AP and AQ) are Sean's step.

## 0. Before you start
- Use a c4/dec5-card11-staging checkout at 21a23b32 or later, so it has engine_keys.py, the UFC.com report and this file.
- Copy the project's engine file to `<work>/sim.py`. Never edit engine logic, constants, hazards or clamps.
- The project copy's data blocks are still in the old DRAFT order (Spivac 3rd, Riley 13th). After writing
  `<work>/official.txt` (step 1), run
  `python3 -I audits/dec5/markov_engine/engine_keys.py order <work>/sim.py --official <work>/official.txt`.
  It moves entries into the official order and renumbers the `# bout N` comments; values are unchanged. Rerunning
  build_dec5_engine.py also writes the old order, so run `order` after any rebuild.
- **Run the engine without `-I`.** `python3 -I` ignores PYTHONHASHSEED, which makes the run unseeded and unrepeatable.
  The other scripts here do use `-I`.

## 1. Card check (UFC.com)
- Read the UFC.com event page again. Compare the 14 bouts, corners and order with audits/dec5/ufccom_check_2026-11-29.md.
- Nov 29 order (main event first): Adesanya/Magomedov, Garry/Amosov, Chokheli/Dulatov, Spivac/Pinto, M. Santos/Abdullaev,
  Tuchalov/Cutelaba | prelims: Riley/G. Santos, B. Silva/Filho, Satybaldiev/Gnizditskiy, Tulio/Park, Andrusca/Osmanli,
  Rodrigues/Duclos, Hussein/Sosa, Rebecki/Brener. Bouts 1 and 2 are five rounds.
- Write the 14 lines (UFCStats spellings) to `<work>/official.txt`.
- **A changed or new bout:** pull that fighter's UFCStats/KD/Sherdog rows (skill steps 2 and 4), add them to all three
  blocks, and rerun the name-join harness (c4/grading-launch audits/dec5/name_joins/harness.py) for the new names.

## 2. Moneylines (BFO)
- BFO event "UFC Saudi Arabia" (ufc-saudi-arabia-4453). Use skill step 1 for 4-book medians, GTD and O/U props, and L5
  history. Save in the same pipe format as origin/dec5-odds-draft audits/dec5/odds_draft/*.DRAFT.txt.
- Then fill the market odds:
  `python3 -I audits/dec5/markov_engine/engine_keys.py fill <bfo.txt> <work>/sim.py --official <work>/official.txt`
  - It must print `market_odds written: 14 bouts` and PASS.
  - Any FAIL means a spelling or a missing bout. Nothing is written, so fix the input, not the engine.
  - BFO writes "Junyong Park"; the engine key is "JunYong Park". `fill` handles that.

## 3. Oddsbreaker rows (fights_raw)
- Use the app's "UFC Fight Night: Adesanya vs. Magomedov" tab with skill step 3 (change-polling, at most 2 per call).
- **Nov 29 state:**
  - 9 of 14 matchups were posted. Not posted: M. Santos/Abdullaev, Riley/G. Santos, Satybaldiev/Gnizditskiy,
    Rodrigues/Duclos, Rebecki/Brener.
  - Records looked behind UFCStats for Osmanli (0-1), Dulatov (1-0) and Sosa (1-0). Check whether the app has caught up;
    if not, note it in the MANUAL INPUTS section.
- Matchups still missing get SYN rows from UFCStats, labelled SYN in every output (skill step 1.3).
- Paste fights_raw keyed `"<A> vs <B>"` with the official names, in UFC.com order. Either corner may come first; the
  Nov 21 card keyed the underdog first. Use the weight class from UFC.com
  and `"rounds": 5` for bouts 1 and 2.
- Momentum in career_context comes from the BFO L5 history (skill step 1.2), cleaned first:
  `python3 -I audits/dec5/markov_engine/l5_clean.py <bfo rows> [extra pages] --ufcstats <bouts> --event ufc-saudi-arabia-4453 --date 2026-12-05`.
  The rules are R0 to R4 (header of l5_clean.py). Hand-check only the NONE / MISSING / CHECK flags. Pass Park's full
  page (/fighters/jun-yong-park-9312) as an extra file, because the card links his stub. The Nov 29 pull and
  output are in l5_2026-11-29/.

## 4. Key check (must PASS before the run)
`python3 -I audits/dec5/markov_engine/engine_keys.py check <work>/sim.py --official <work>/official.txt`
- It fails on:
  - any fights_raw name that is not an exact key in ufc_stats, kd_stats and career_context (without this check, the
    engine silently runs that fighter on division means);
  - any market_odds key the engine would never read;
  - any official bout missing from fights_raw.
  - fights_raw not in the official order. The Duration page numbers bouts in this order; `order` fixes it.

## 5. Run
- Run: `cd <work> && PYTHONHASHSEED=0 python3 sim.py > fn_adesanya_magomedov_sim_v41b_output.txt`. It takes about
  70 s for 14 fights.
- Run it a second time and `cmp` the two outputs; they must be byte-identical.
- Check that the output has 14 fight blocks, 14 `ARCHIVE` lines under the official names, a CARD SUMMARY, and
  `market (de-vig)` on all 14.
- Confirm engine logic is untouched: everything outside the five data literals must equal the project copy (the
  rehearsal record has the 8-line check).

## 6. Trio, flags, sheet inputs (hand step, about 2 h)
- `parse_out.py` (copied here; same file as the Nov 21 lock, sha aa6bfa0d) turns the output into JSON. Every fight
  must pass its sum checks.
- `python3 audits/dec5/markov_engine/trio_skeleton.py parsed.json <work>/sim.py UFC_FN_Adesanya_vs_Magomedov "UFC Fight Night: Adesanya vs Magomedov" "Dec 5, 2026 | Riyadh" --dcode audits/dec5/markov_engine/MANUAL_INPUTS.md`
  writes the trio plus `<stem>_sheet_inputs.csv` (Sean's paste: Calculator J dog win % shrunk, Main Card / Prelims AP
  and AQ). Every number comes from the engine output and every prose section is marked FILL IN. The dog is picked
  per bout from the market, whichever corner the key names first (the Nov 21 builder assumed A = dog; copying it
  would swap KO/SUB on every B-corner dog). D-code dogs are noted from the MANUAL_INPUTS feeder table.
  Fill the FILL INs (about 2 h); the market GTD column comes from the BFO props.
- The analysis MD, Raw_Stats CSV, flags JSON and sheet_inputs CSV follow the skill template (step 4). The Nov 21
  build_outputs.py and build_md.py were written for that card only, so the prose (mechanisms, vetoes, D-code, 5R
  rule, MANUAL INPUTS) is written fresh.
- Show dual columns (shrunk and raw) everywhere. Show vetoes, never strip them. Mark THIN SAMPLE / SYN / §1d / D-CODE.
- The flags JSON must not carry grading_window_index. Card 11 is graded after the window by the locked
  after-window grader.

## 7. Card file (for C1)
- Run `python3 -I scripts/markov_card_build.py markov/<Stem>_V41b_Output.md --slug ufc-fight-night-adesanya-vs-magomedov --title "UFC Fight Night: Adesanya vs Magomedov"`
  on a branch.
- Then run `python3 -I audits/dec5/markov_engine/card_check.py <site checkout> ufc-fight-night-adesanya-vs-magomedov <work>/official.txt <work>/<engine output> <odds-feed json>`.
  It must report 0 failed (T6 fails on any em dash or scan_public hit in the card text; T7 does the same for every new or changed markov/ and data/cards/ file, so the MD, CSV and flags are covered too): 14 bouts in the official order with official names, no grading_window_index, raw_csv
  only if the CSV exists, 5 rounds on bouts 1-2 only, ARCHIVE = engine output, and both joins.
- Hand off to C1 with the sha256 of every file, like the Nov 21 RUN_LOG. Sheet values go to Sean.

## Timed dry run, Nov 29 (dryrun_2026-11-29/RECORD.md)
Steps 0-7 ran end to end in 156 s offline (two engine runs about 77 s each). Add the web pulls (UFC.com about
2 min, BFO 71 s measured plus about 10 min of L5 checks, Oddsbreaker about 6 min) and about 2 h of hand work.
L5 traps to check every card: hypothetical-matchup rows, duplicate rows for one bout, stub pages with short
history (see dryrun_2026-11-29/RECORD.md).

## Rehearsal, Nov 29 (sandbox, nothing published or committed into data/cards; numbers not quotable)
- Inputs:
  - the project engine file;
  - Oddsbreaker rows pulled Nov 29 (9 posted; `rehearsal_2026-11-29/ob_2026-11-29.txt`, the same bytes the browser held);
  - 5 SYN rows;
  - the BFO draft;
  - momentum 0.0;
  - the UFC.com order.
- Results:
  - step 4 check PASS before the fill;
  - fill 14/14;
  - check PASS after;
  - engine run 70 s: 14 blocks, 14 ARCHIVE lines, market comparison on 14 of 14 (Park included);
  - second seeded run byte-identical;
  - engine logic identical outside the five literals;
  - parse_out.py: 14 fights, all sum checks true.
- Gap found: step 6 has no generic builder, so plan the 2 hours.
