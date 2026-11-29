# Dec 5 Tue/Wed Markov runbook: timed dry run (written before any run, Nov 29 ~11:45 ET)

Follow RUNBOOK_TUE_WED.md as written, on fresh checkouts: c4/dec5-card11-staging f480d7b8 (tools) and
c4/grading-launch d528be90 (card build, the version C1 merges). Web steps (UFC.com, BFO, Oddsbreaker) reuse the
Nov 29 pulls; their times are taken from the Nov 29 live pulls. Every output is labelled DRYRUN, kept off the repo
and data/cards of any pushed branch, never quoted.

T1 Each step has a wall time; the total offline time and the web-step estimate are reported.
T2 Steps 0-5 pass as in the runbook (order, fill 14/14, check PASS, seeded run twice byte-identical, logic identical).
T3 Step 6: a skeleton trio built from parse_out JSON only (numbers from the engine output; every prose section
   marked FILL IN) loads in markov_card_build without error.
T4 Step 7 card file: 14 bouts, order 1-14 = the UFC.com order, names = official names, no grading_window_index,
   raw_csv only if the CSV is next to it, rounds 5 on bouts 1-2 only, ARCHIVE numbers equal the engine output.
T5 The card file passes the card guard's official-list join and the official-close preflight join.
T6 Anything the skeleton cannot fill (prose, flags, vetoes, D-code, props) is listed as the hand-work budget.
