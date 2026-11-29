# Dec 5 Markov Tue/Wed rehearsal: pass rules (written before any run, Nov 29 ~11:15 ET)

Purpose: run the C4 Tue/Wed chain end to end today, on today's inputs, in a sandbox, so Tue/Wed is only a re-run.
Nothing here is published, sent to the sheet, committed into data/cards, or quoted as a model number. Every output is
labelled REHEARSAL. The engine stays out of the public repo.

Inputs: the staged sim file (engine logic untouched), Oddsbreaker rows pulled Nov 29 from the app's Dec 5 tab (9 of 14
matchups posted), SYN rows for the other 5 (built from the staged UFCStats blocks, labelled SYN), the BFO draft
(c4/dec5-card11-staging via origin/dec5-odds-draft) for market_odds, momentum 0.0 (BFO L5 not pulled yet), official
list in UFC.com order (audits/dec5/ufccom_check_2026-11-29.md).

R1 fights_raw keys = the 14 official bouts, exact names; engine_keys `check --official` PASS before the run.
R2 engine_keys `fill` from the BFO draft: 14/14, no FAIL.
R3 Engine runs seeded (PYTHONHASHSEED=0, without -I), 14 fight blocks, a CARD SUMMARY and 14 ARCHIVE lines whose
   names match the fights_raw keys; a second seeded run is byte-identical.
R4 Engine logic byte-identical to the staged file outside the five data literals.
R5 Whatever step after the run cannot be done generically today is listed as a Tue/Wed gap, not faked.
