# raw_csv flag for the tape-page CSV link (C4, Nov 29)

C1's pre-public QA (prepublic-qa, local) shows "Download raw stats CSV" on a tape page only when the card file sets
`raw_csv: true`. Only card 8 (ufc-vegas-124-cortes-acosta-walker) has a CSV in data/cards/ (added by hand on Nov 10).

## Change (c4/grading-launch)
- `data/cards/ufc-vegas-124-cortes-acosta-walker.json`: adds `"raw_csv": true`. That is the only diff.
- `scripts/markov_card_build.py` and `scripts/markov_md_to_json.py`: set `raw_csv: true` exactly when
  data/cards/<slug>.csv exists, and drop it otherwise. Neither script writes a CSV (markov_card_build reads
  markov/*_Raw_Stats.csv; markov_md_to_json reads no CSV), so the flag follows the file, not a write step. Copying
  CSVs into data/cards for other cards would publish new files; that is not done here.
- **No change to form/app.js or index.html.** C1's version (v44 or v45) is unaffected by this branch.

## Rules (PREREG.md, sha256 0553e914..., written before the edits) and results
| Rule | Result |
|---|---|
| R1 card 8: only the added key changes; its CSV is present | PASS |
| R2 the other 9 window cards: no key, no CSV | PASS |
| R3 converters on scratch trees, old code vs new: md converter adds the flag back to card 8 when removed (old: no); card builder sets it when a CSV is planted and drops it when removed (old: never); builder output otherwise identical; a rerun changes nothing | PASS |
| R4 tape pages at 390 and 1280 px, with C1's rule applied to a scratch app.js (prepublic-qa is not pushed): card 8 shows the link and its href returns the CSV (HTTP 200, 4,787 chars, same as the file); the other 9 show no link; no page errors | PASS (tape_check.py) |
| R5 grading_page_visual_check.py, G3, repo tests, public scan (exit 0, 0 hits), app.js unchanged | PASS |

C1: after merging prepublic-qa onto this, rerun `tape_check.py <site folder>` against the real condition. R4 used a
stand-in for it.
