# audits/book_accuracy: book-accuracy backtest (Nov 29 2026)

- **Registration:** PREREG_book_accuracy_2026-11-29.md, commit d6020af4 (02:56 ET), made before any scoring.
- **Results:** RESULTS_book_accuracy_2026-11-29.md, commit 9d020972.
- **Status:** NOT REPRODUCIBLE until C4's combined audit-locks commit adds these files to MANIFEST.
- **Rerun:**
  `BOOK_REF_KEY=<key from the private project note> python3 -I score_book_accuracy.py <compact.jsonl.gz> <sharp-tracker data/oddsapi/mma> ufc_fight_results.csv ufc_event_details.csv out.json`
  Two runs produced byte-identical output.

## File hashes (sha256)

| File | sha256 |
|---|---|
| PREREG_book_accuracy_2026-11-29.md | 190c3ee6bcc87ee8710426e02e577cf6b4450bc09150bca5e013fc154a223d26 |
| RESULTS_book_accuracy_2026-11-29.md | fecab5ffe94f3144b42c92fe182257dc5682a91a5bc8ea54564c8c0cf9e8ee98 |
| score_book_accuracy.py | 343f8663fd64bfee6a8635aa581cc52e6933245ec594f659f6f20e2ee861a036 |
| out.json | b1439ceb2d52376348be3fabf60cf30cce335dad092fcb2718b9631ceedf62ea |
| run.txt | 97bdc730e8f4badb914e9b5320a8d09e199fad9955f1b8a02d06cf662592d277 |
| coverage.py | 1c9787e901c4da186be43b2e50cddd9aa3486088e9405317283f39129f89ff9b |

## Inputs (not in the repo)

| Input | Pin |
|---|---|
| oddsapi/compact/mma.jsonl.gz (2022 to 2025) | sha256 1bca4d099df8a80eaec7d18cb1ae12ca035076eda1abf6055d8f391d5f35447d |
| sharp-tracker data/oddsapi/mma/*.json.gz (2026) | commit c820f11 |
| ufc_fight_results.csv | sha256 b99d94a82984f07ec34d9f04423fd7edd67ea28c365621a144e05aec64f3a840 |
| ufc_event_details.csv | sha256 07355c6e414bb5932a7a0f97e4088388ff7391876b7a9ab792433c83f5285841 |
