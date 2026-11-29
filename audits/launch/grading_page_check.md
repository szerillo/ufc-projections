# Launch gate G3: grading page = locked numbers

`grading_page_check.js` renders `#/duration-grading` with the site's own `form/app.js` (jsdom), reads every tile, and compares it with the locked grader output. The locked output is `analysis/markov_grading_2026-11-29/out.json` on audit-locks (sha256 b3b3e083...).

It also checks two things on the rendered page:
- the public wording "US books plus one sharp reference book" is present;
- the reference book is not named. This check runs only when `BOOK_REF_VENUE` is set.

## Wednesday run (after the grading branch merges and audit-locks carries the lock)
```
npm install jsdom
git show origin/audit-locks:analysis/markov_grading_2026-11-29/out.json > /tmp/locked_out.json
node audits/launch/grading_page_check.js --locked /tmp/locked_out.json --url https://szerillo.github.io/ufc-projections/
```
- **PASS** means 0 mismatches.
- **Exit codes:** 1 = mismatch, 2 = the check could not run.
- **Before the merge:** use `--root <checkout>` in place of `--url` to check a branch.

## Results, Nov 29 (C4)

| Run | Result |
|---|---|
| Branch c4/grading-page-patch, against the staged lock (c4/audit-locks-lock-2026-11-29) | PASS, 17 of 17 |
| N1: one card's official close flipped | FAIL (2 tiles) |
| N2: wording changed | FAIL |
| N3: book named on the page | FAIL |
| N4: current main (5-card page, no official close) | FAIL |
| Live site (main, app.js v38) | FAIL, as expected before the merge |

- **Not covered:** the flags tile (it includes cards 5, 7 and 8, whose flags are not in the locked file) and the per-fight table.
