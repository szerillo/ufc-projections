# Dec 5 name-join audit: pass rules (written before any run or edit, Nov 29)

Scope: every place in the remaining Dec 5 pipeline that joins fighters by name, run on the 14 bouts with the spellings
each source uses today. Branch only.

## Sources (one spelling per fighter per source)
- OFF: the official list (data/official DRAFT, the card file's names; UFCStats spellings).
- FEED: the odds bot (BettingPros), live pull 2026-11-29 12:53Z, saved here as feed_bettingpros_2026-11-29T1253Z.json.
- REF: the reference-book schedule (sharp-tracker data/mma/schedule.json, fetched 12:44Z).
- BFO: the BestFightOdds draft pull (audits/dec5/odds_draft), which fills the Markov market_odds block on Tue/Wed.
- DB: the site's fighter files (form/data/fighters/*.json), what build_form resolves a feed name to.
- MK: the Markov input keys (UFCStats names), which become the Markov card file's names.

## Joins under test
J1 official close, odds bot to card (official_close_card.close_for, gsame + ALIAS)
J2 official close, reference schedule (strict same, card-name fallback after the window)
J3 preflight (official_close_preflight, same joins as J1/J2)
J4 build_form upcoming: feed name to site fighter (resolve), then fighter file by slug
J5 build_form upcoming: feed moneyline labels (bp_ml + name_match)
J6 build_form upcoming: Markov archive row attach (pair_match_sq, score 2 or more)
J7 markov_blocks: fighter file by slug of the event name; market_for (feed) ; sherdog/context by same()
J8 post_card_rebuild: results to event bouts (guard_card_status.same)
J9 guard_card_status: official list to event bouts
J10 card_overrides.same / check_site_projections.same (sheet rows to event bouts)
J11 Dec 5 Markov build: market_odds keys from BFO names to the engine's fight keys (exact dict lookup)

## Rules
- PASS: the join returns the intended fighter or bout, exactly once, in the right orientation.
- SILENT DROP: no match and the code carries on without an error or a report line. Must be fixed on the branch, with a test.
- LOUD MISS: no match, but the step fails or lists it in its report. Flagged; fixed only if it would block the card.
- WRONG MATCH: matches a different fighter (same surname trap: two Santos, Magomed/Magomedov). Must be fixed, with a test.
- A fix may not change any locked-window (cards 1 to 10) output. Checked by rerunning the 22 official-close tests and the
  after-window grader check.
- Debut fighters with no site file are expected misses in J4/J7 site data (the code falls back to the feed name and
  reports no_site_data); they count as PASS only if the fallback name still makes J6 attach.
