# Engine name-key guard (C4, Nov 29)

The V4.1b engine reads every data block by exact name with a default (`ufc_stats.get(name, {})`,
`market_odds.get(fight, {})`, ...). A spelling that differs between blocks therefore does not fail. That fighter runs
on division means, or the bout loses its market comparison and any 8+ point flag.

On Dec 5 the BFO draft writes "Junyong Park" while the staged blocks use the UFCStats "JunYong Park".

Tue/Wed, before the engine run:
1. `python3 -I audits/dec5/markov_engine/engine_keys.py fill <bfo_odds.txt> <sim.py> --official data/official/2026-12-05.txt`
   writes market_odds keyed by the engine's own fight keys. Matching is exact name, then case/space-free, then the fuzzy
   matcher. Zero matches, two matches, or a BFO bout that lands nowhere fail loud, and nothing is written. Only the
   market_odds literal changes.
2. After pasting the Oddsbreaker fights_raw: `python3 -I audits/dec5/markov_engine/engine_keys.py check <sim.py> --official ...`.
   It fails on any name that is not an exact key in ufc_stats, kd_stats and career_context, and on any market_odds key
   the engine would never read.

3. `order` moves every block's entries into the official order and renumbers `# bout N`. The staged block is in UFC.com
   order since Nov 29.

Tests: `python3 -I audits/dec5/markov_engine/test_engine_keys.py` (17/17). Today's BFO draft fills 14/14.
