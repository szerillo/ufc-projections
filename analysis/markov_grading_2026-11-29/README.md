# Markov grading window, cards 1-10, and the official closing-line basis (C4, Nov 27-29 2026)

These files back the numbers in the card 10 grading doc. That covers win % on three close bases (official US books plus a sharp reference book, US books only, all books), P(dec) vs market GTD, the D-code shadow and the k lock interim. Locking them here makes those numbers quotable under the reproducibility rule.

## Files
- **grade_window.py (v3):** the grader. v1 and v2 numbers are unchanged inside v3; v3 only adds columns.
- **out.json:** the grader output. Two runs were byte-identical.
- **build_close_official.py:** the official pre-start close.
  - Per fight it is the median no-vig across FanDuel, DraftKings, BetMGM, Caesars and the reference book, with 2+ books needed.
  - Cards 1-7 come from the Odds API archive; cards 8-10 from the odds bot's per-book history plus reference-book quotes.
  - The reference book's identity comes from a private config, `book_ref.env`, which is not committed. Its sha256 is listed in MANIFEST.txt.
- **close_official.json:** that builder's output. No book names in the file; the reference book shows as `REF`.
- **attach_official_close.py:** writes `fights[].close_official` into the site's card files (grading page branch).
- **arch/:** ARCHIVE lines and market GTD for cards 1-4 and 6, transcribed from the project copies of the weekly card docs.
- **UFC_FN_Prochazka_vs_Stirling_V41b_Output.md:** C4's final card 10 doc. Its market GTD includes Thursday's pre-card Lorenz-Nurgozhay re-scrape.

## Inputs (pinned, not copied)
| Input | Pin |
|---|---|
| szerillo/ufc-projections (results in form/data/events, card docs in markov/, odds-bot history in data/*_odds.json) | origin/main 14680204 |
| US-only close | analysis/model_review_2026-11-24/close.json on this branch, sha256 aa0cdcfaf7af802b... |
| szerillo/sharp-tracker (data/oddsapi/mma, data/mma/live, data/mma/ticks, data/mma/schedule.json) | commit 9871f02c |
| book_ref.env (private) | sha256 in MANIFEST.txt |

## Rerun
```
set -a; . book_ref.env; set +a
python3 -I build_close_official.py <ufc-projections> <sharp-tracker> close_official.json
python3 -I grade_window.py <ufc-projections> arch UFC_FN_Prochazka_vs_Stirling_V41b_Output.md ../model_review_2026-11-24/close.json out.json close_official.json
```
