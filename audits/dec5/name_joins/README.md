# Dec 5 name-join audit (C4, Nov 29)

Every place in the remaining Dec 5 pipeline that joins fighters by name, run on the 14 bouts with today's spellings
from each source. The pass rules (PREREG.md) were written before the first run.

Sources:
- the official DRAFT list;
- the odds bot (BettingPros), live pull 12:53Z, saved here;
- the reference-book schedule;
- the BestFightOdds draft;
- the site's fighter files;
- the Markov input keys.

The feed spells 7 fighters differently from the list: Sergey Spivak, Elves Brenner, Ian Garry, Sharaputdin Magomedov,
Mehemmedeli Osmanli, Matthieu Letho Duclos and Jun Yong Park. The reference schedule writes Rębecki with an accent.

## Results (run_joins.tsv; overlay_dec5.txt)
| Join | Where | Dec 5 result |
|---|---|---|
| J1 | Official close: odds bot to card | 14/14 |
| J2 | Official close: reference schedule | 12/14 direct, 2/14 via the card-name fallback (Spivac, Brener), as designed in f96f8eff |
| J3 | Preflight | Same joins as J1/J2 (runs `close_for` itself) |
| J4 | build_form: feed name to site fighter | 28/28 (2 debuts with no file, Gnizditskiy and Rodrigues, keep the feed name, as expected) |
| J5 | build_form: feed moneyline labels | 28/28 |
| J6 | build_form: Markov row attach | 14/14 |
| J7 | markov_blocks: site files, Sherdog/context, market_for | 28/28, 28/28, 14/14 |
| J8 | post_card_rebuild: results to bouts | 14/14 |
| J9 | Card guard: official list to event | 14/14 |
| J10 | card_overrides / check_site_projections | 56/56 |
| **J11** | **Dec 5 Markov build: market_odds keys** | **SILENT DROP, 1 bout**: BFO writes "Junyong Park", the engine key is "JunYong Park". The engine reads `market_odds.get(fight, {})`, so that bout would lose its market comparison (and with it any 8+ point flag) without an error. The same exact `.get()` holds for ufc_stats, kd_stats and career_context against the Tue/Wed Oddsbreaker names. Fixed on c4/dec5-card11-staging (below) |
| **J12** | **Site live-odds overlay (form/app.js `overlayLive`)** | **SILENT DROP, 3 bouts** with the names build_form bakes: Spivac vs Pinto, Rebecki vs Brener, Riley vs Gabriel Santos. The bout was found on one fighter's surname alone, then priced by surname, so a spelling difference gave no price. Riley vs G. Santos was taken by the Mairon Santos bout first. The embed kept the baked odds, with no error. Fixed here |

Same-surname note: the official-close matcher `gsame` treats Mairon and Gabriel Santos as the same name. It is only
used on pairs (both fighters must match), so J1 is still 14/14. It is left unchanged, because cards 1 to 10 were joined with it.

## Fix 1: overlayLive (form/app.js, this branch)
A fighter now matches on:
- the full name, with spaces and word order ignored, or the longer name keeping every word of the shorter one; or
- the same first initial and a surname at most one letter off.

A surname alone never matches.

A card bout takes the feed bout that matches both fighters. A one-fighter match (late replacement, renamed fighter)
counts only when it is the one feed bout pointing at that card bout. Prices come from the bout's own label first.

- Dec 5: 14/14 under both name sets (before: 13/14 with feed names, 11/14 with baked names).
- Past cards (overlay_regress.txt): every feed file paired with its event, 17 cards and 218 bouts. 215 priced (before:
  198), 0 lost, 7 changed. All 7 changes fix the old code taking a stray alternate label: Cody Gibson priced at
  "Chase Gibson", Yana Santos at Luana's -340 on both sides, Karol Rosa vs Luana Santos at "Leonardo Santos".
- Tests: scripts/test_overlay_live.js, 9/9.
- G3 PASS, and after-window check A to E PASS on the card 11 test site.
- The overlay only runs for upcoming events, so no graded number moves.

## Fix 2: engine key guard (c4/dec5-card11-staging, audits/dec5/markov_engine/engine_keys.py)
- `fill` writes market_odds from the BFO file, keyed by the engine's own fight keys. Matching goes exact name, then
  case/space-free, then the fuzzy matcher. Zero or two matches fail loud, and so does a BFO bout that lands nowhere.
- `check` fails if any fights_raw name is not an exact key in ufc_stats, kd_stats and career_context, or if any
  market_odds key is not a fights_raw key.
- Engine logic is untouched; only the market_odds literal is written.
- Tests: 13/13.
- On today's BFO draft: 14/14, with Park keyed correctly.

Tue/Wed use: run `fill` after the BFO pull and `check` after the Oddsbreaker fights_raw is pasted, before the run.
