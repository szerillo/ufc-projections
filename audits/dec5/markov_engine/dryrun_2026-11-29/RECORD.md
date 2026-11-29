# Timed dry run of RUNBOOK_TUE_WED.md (Nov 29 2026, 11:45 to 12:05 ET)

Rules in PREREG.md, written before any run. Fresh checkouts were c4/dec5-card11-staging f480d7b8 (tools) and
c4/grading-launch d528be90 (card build, the version C1 merges). The web steps reused the Nov 29 pulls. Outputs
were kept off the repo, the card file was built in a throwaway checkout and reset after, and no number here is quotable.

| Step | Result | Time |
|---|---|---|
| 0 copy engine + `order` | old-order project copy moved into the UFC.com order, values unchanged | 0.06 s |
| 1 official.txt | from audits/dec5/ufccom_check_2026-11-29.md | 0.02 s |
| 2 fill | 14 bouts, PASS | 0.06 s |
| 3 fights_raw | 9 Oddsbreaker + 5 SYN | 0.06 s |
| 4 check | PASS (14 fights_raw, 28 fighters, 14 market_odds) | 0.06 s |
| 5 run x2 | 76.0 s + 78.9 s; byte-identical; 14 ARCHIVE, 14 market comparisons, 1 card summary; logic identical | 155 s |
| 6 parse + skeleton | parse_out sums true on 14; trio_skeleton.py writes MD / CSV / flags (prose = FILL IN) | 0.1 s |
| 7 card build + card_check | 14 bouts, partial; T4 and T5 all PASS (10 of 10) | 0.5 s |

- **Offline total: 156 s,** almost all of it the two engine runs.
- **Web steps** (from today's pulls): UFC.com about 2 min. Oddsbreaker about 6 min for 9 matchups (5 calls of 2,
  each up to 24 s of change-polling, plus a read-out per matchup because returns cut off past about 1,000
  characters). BFO was not timed today; plan 15 min with the L5 history.
- **Hand work** (the T6 list): about 2 h for flags with mechanisms, vetoes, D-code by price, 5R rule (needs BFO
  GTD/O4.5), props, MANUAL INPUTS carry-over, fight-by-fight prose, market GTD column, and momentum from BFO L5.
- **The engine output equals the earlier rehearsal's byte for byte** (sha 808b8df4), so reordering the data block
  moved no number.
- **Negative checks:**
  - card_check against the old DRAFT order fails on bout order, as it should.
  - Without `--skeleton` it fails on the 1 FILL IN marker that reaches the card (the notes line). The doc's other
    markers stay in the doc, and the public scan catches leftover working notes there.
- **Found and fixed before the run** (f480d7b8): the order check and `order` only knew official-orientation keys;
  dog-first keys (the Nov 21 convention) would have skipped the check.
- **Pitfall:** c4/grading-launch tracks scripts/__pycache__/*.pyc, so `rm -rf scripts/__pycache__` deletes
  tracked files there. Use `git checkout -- .` to restore them.

## BFO pull, timed (Nov 29 16:49:59 to 16:51:10 UTC, read-only; nothing written into the card)
- **71 s end to end** with the skill's snippets: event page ufc-saudi-arabia-4453 (28 moneylines, 28 fighter links,
  0 props posted yet), L5 history for all 28 fighters (11.6 s of fetches), and 8 read-out slices of about 950
  characters each (returns cut off past about 1,000).
- **L5 rows need a hand check before momentum is computed** (check each against UFCStats; plan about 10 min). Of
  the 28 fighters, these 10 need it:
  - **Not real fights:** Adesanya has 3 rows dated Dec 31 2025 (vs Strickland, Du Plessis, Chimaev) and
    Magomedov has 1 dated Dec 30 2025 (vs Tsarukyan). These are hypothetical-matchup lines.
  - **Duplicates:**
    - Gabriel Santos: Sep 7 2024 listed twice (Yizha / Zha Yi);
    - Jafel Filho: Apr 25 2026 listed twice (Durden / Lucas Rocha, a replacement);
    - Abdullaev: Sep 15/16 2026 (Ednilson Barros / Ednilson Santos, one day apart, so the same-date script misses it).
  - **Short or missing history:**
    - Park has 1 row: the "Junyong Park" page looks like a stub, so find his full page;
    - Osmanli has none, because BFO does not list his UFC debut;
    - Rodrigues and Gnizditskiy have none (DWCS / debut), so momentum stays 0.0 unless set by hand.
- **Budget for the step:** about 1.5 min for the pull plus about 10 min of L5 checks (replaces the 15 min guess).
  Props (GTD, O4.5) post later in the week, so re-pull them Thu/Fri.

## Sheet inputs (added to trio_skeleton.py, Nov 29 12:20 ET)
- **Regression:** with the Nov 21 engine output and engine file as input, the generated sheet_inputs matches the
  hand-built Nov 21 file (UFC_FN_Prochazka_vs_Stirling_sheet_inputs.csv, sha 64b42cdc in the Nov 21 RUN_LOG) on
  **204 of 204 numeric cells, exactly.** The notes differ only where Nov 21 had hand notes or its own D-code table.
- **Dec 5 dry-run inputs** with `--dcode MANUAL_INPUTS.md`: the D-code dogs are Amosov, Chokheli, Gnizditskiy,
  Osmanli, Rodrigues and Sosa. That equals C1's Nov 27 odds-draft veto list exactly (made independently).
- **Tests:** test_trio_skeleton.py 10/10, on a synthetic fixture with one B-corner dog and one A-corner dog.
