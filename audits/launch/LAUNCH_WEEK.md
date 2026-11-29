# LAUNCH WEEK: UFC Fight Form public launch (Nov 30 to Dec 4 2026, ahead of the Dec 5 card)

Written 2026-11-29 by C1 for Kirk and Sean. State checked the same day: main 14680204, live site
https://szerillo.github.io/ufc-projections/ (HTTP 200).

## What exists now (live on main)
- **Fight Form site (single-page app, form/app.js):** home, cards list and card pages (#/cards, #/card/...), fight pages
  (#/fight/...), fighter pages and search (#/fighters, #/fighter/...), compare, rankings, judges, Labs, Research, Model tracker
  (#/model), About, Glossary, Corrections page (form/corrections.html). Data: 798 event files, ~2,785 fighter files, UFCStats
  results via the Greco1899 dataset plus the odds archive. No card is in the "upcoming" slot right now (Dec 5 not published).
- **Duration Model section (Markov V4.1b):** #/duration (cards), #/duration/<card>, #/methodology (how the Markov sim works),
  #/duration-grading (grading page; on main it covers 5 of the 10 window cards).
- **Embeds:** per-fight Fight Form embeds, card / moneylines / props tables for each published card (embeds/<slug>/), built by
  friday_refresh.sh from Sean's sheet export; verifier and negative suite gate every build.
- **Process guards on main:** card guard (stale "upcoming", recent fights, official list), embed gate, main guard + served-set
  check, public scan (secrets, offshore names, unit stakes), noindex check, odds-feed guard (Friday step 1b, merged Nov 28),
  daily post-card rebuild, card-sync check, odds bot (30 min, card-night loop).
- **Search visibility:** every served page carries noindex,nofollow (Sean's Nov 20 call). No robots.txt (a project site cannot
  serve one). The repo is still public (github.com/szerillo/ufc-projections answers 200); the private flip planned for Nov 22
  has not happened.

## Blockers to a public launch

| # | Blocker | What is needed | Owner | Effort | Lands |
|---|---|---|---|---|---|
| 1 | **Go public: noindex** | Sean's call that "public launch" means indexable. Then: drop noindex from served pages and builders, turn scripts/noindex.py from "must have" into "must not have" (or retire it), add a sitemap if wanted. Search Console request after. | Sean decides; C1 builds | 1-2 h | Thu Dec 3 (decision by Wed) |
| 2 | **Data freshness** | Merge branch ufcstats-refresh-2026-11-27 (Nov 14 + Nov 21 fights into 50 fighter files, search, event stats; UFCStats only, no sheet fields). Rebase on main, round-18 check, merge_main. | Kirk/Sean go; C1 merges | 1 h | Mon Nov 30 |
| 3 | **Fighter disambiguation + Bruno Silva (MW) label** | Branch fighter-disambig: splits the two Bruno Silvas; fixes wrong bios (Jean Silva shows DOB 1977, real 1996; Mike Davis, Michael McDonald, Anthony Romero, Victor Valenzuela). Needs Sean's OK on the public label "Bruno Silva (MW)" and a full build_form.py run with the private sheet ID (UFC_SHEET_ID), which only Sean's environment has. | Sean (label + ID); C1 builds/merges | 2 h | Tue Dec 1 |
| 4 | **Grading page + audit-locks** | C4 branch c4/grading-page-patch (full 10-card window, pre-start close as market; updated Nov 29). The published Brier/record numbers should be reproducible: lock C4's grade_window.py + out.json on audit-locks (new allowlist path) before the page goes public. | C4 builds; Kirk allowlist go; C1 merges | 2 h | Wed Dec 2 |
| 5 | **Odds-feed guard** | Done: merged Nov 28 (14680204), Friday dry run green at steps 0, 1, 1b. Nothing left. | - | - | Done |
| 6 | **Mobile / UX check, whole site** | Embeds were checked at 390 px; the site pages were not. Check home, cards, card, fight, fighter, search, Model, Duration, grading, Labs, About, Corrections at 390 px; fix layout bugs (CSS-only where possible). | C1 | half day | Mon Nov 30 to Tue Dec 1 |
| 7 | **Methodology page** | #/methodology covers only the Markov sim; About carries the sheet model and bet rules (current through v4.9). A launch needs one public "How the numbers work" covering Form Figure / Form Line, the sheet model (B42 fixed offset, 80%+ floor), grading and sources, with nothing from the private sheet. | C1 drafts; Sean approves wording | half day | Wed Dec 2 |
| 8 | **Price-freshness workflow failing** | Failed every fight-weekend run since Nov 21 for two reasons, both reported as "stale price": numpy not installed (the check imports build_form, which imports form_model), and an IndexError when no card is upcoming. **Fixed on branch launch-week (Nov 29):** numpy installed, clean skip with no upcoming card, and a crash now reports as a crash, never as a stale price. Tested locally on all three cases. Needs a merge go. | C1 | done on branch | merge Mon Nov 30 |
| 9 | **Repo private flip** | Planned Nov 22, not done. Private repo + free Actions minutes: the card-night odds loop used ~1,000 min/week; Pro has 3,000/month with a $0 spending limit, so workflows could stop mid-card. Decide flip timing (after launch) or budget. | Sean | 10 min | Sean's call |
| 10 | **Dec 5 card live** | UFC.com check, rename data/official/2026-12-05.DRAFT.txt, confirm times, merge branch dec5-golive, Sean publishes from the sheet, Friday refresh, rehearsal, spread lock. | Sean + Kirk; C1 runs | Fri | Fri Dec 4 |

**Order:** 8 and 6 (Mon), 2 (Mon after the go), 3 (Tue after the ID), 4 and 7 (Wed), 1 (Thu, after Sean's decision), 10 (Fri).

## Needs Sean (one line each, so a yes is enough)
1. **Read-only sheet reads:** yes. Allow read-only Sheets reads (no writes, ID never written anywhere) so grading and replays use live data instead of the Nov 24 export.
2. **ufcstats-refresh merge:** yes. Merge after the round-18 check; it carries UFCStats data only and touches no sheet field.
3. **Spread-tracker guard diff:** yes. Apply it and re-lock spread_track.py on audit-locks (new MANIFEST line) before the Dec 4 spread lock, so test rows can never reach a real lock file.
4. **Fighter disambiguation:** yes to the label "Bruno Silva (MW)", and run the full build with the sheet ID (or set UFC_SHEET_ID as an environment secret) on Tue Dec 1.
5. **T1/T2 addendum:** let the Nov 24 registration win. If the walkout snapshot misses a card, score it on the registered fallback (bot close + sheet rows, labelled); a dated correction note records that the addendum's "not counted" line was stricter than the bars allow.
6. **noindex (go public):** decide by Wed whether launch means indexable by search; C1 needs a day to flip it safely.
