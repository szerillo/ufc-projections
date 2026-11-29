# Post-card rebuild dry run, card 10 (Nov 29)

The steps of `.github/workflows/post_card.yml` (branch c4/grading-page-patch 62efe16e) were run in order on a sandbox
copy of the repo, starting from card 10 as it stood on the morning of Nov 22. Pushes went to a local origin only;
nothing reached GitHub. Rules were written before the run: PREREG.md (sha256 dd0b3828...). Logs: run*.log.

| Run | Setup | Result |
|---|---|---|
| A | scheduled run, secret set | Flip, guard and status commit OK. Official close **failed loud (exit 2)** on bout 4, Almabayev vs Horiguchi (two odds-bot spellings, known gap). Status commit had already landed. |
| B | manual dispatch, allow_missing reason | Official close wrote 11 of 12 bouts, logged the override, committed. |
| C | rerun after B | No commit (idempotent). |
| D | start state, secret unset | Official close exit 2, names the card; status commit landed. |
| E | rerun after B, timed | No commit; full run 8 s locally (job timeout 5 min). |

## Against the rules
- R1 (every step exits 0): **FAIL as written.** Run A stops at the official close on the known gap. This is the designed fail-loud, but the rule did not allow for it. Not changed after the run.
- R2 (flip): PASS. Event awaiting_results, out of index upcoming, manifest graded, no G1 line.
- R3 (values): PASS. All 12 bouts' close_official equal the branch (p_a, n_books, ref_book, mins_before); bout 4 blank in both. Status differs only in run date and the override text typed at dispatch.
- R4 (idempotent): PASS.
- R5 (no secret): PASS.

## Findings for the runbook
1. Any card with one unquoted bout turns the scheduled run red **every day** until someone dispatches it with allow_missing. On G6 day that reads as a red workflow. Runbook line: after a red official-close run, check the named bouts, then dispatch with a reason.
2. Without results the event stays awaiting_results until the next full build. This is by design.
3. Cosmetic: in the sandbox, manifest.json ended without a trailing newline after the flip; it may come from the start-state script. No fix made (C1's script).

To rerun: `BOOK_REF_ENV=<private config> ./run_sim.sh <sandbox> <label> [noset]` after building the sandbox origin with make_start.py.
