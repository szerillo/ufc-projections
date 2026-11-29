# Wednesday go/no-go runner (Nov 29 2026)

`audits/launch/gonogo.py` runs every LAUNCH_WEEK gate that can be checked automatically and prints one table.
- **Read-only:** it reads the live site, gh run status and origin/main's served tree.
- **G4, G9, G10 and G11 print as MANUAL.** The script cannot pass them.

```
git fetch origin
python3 -I audits/launch/gonogo.py --mobile          # about 3 minutes with --mobile
```
Exit 0 only when G1, G2, G3, G5, G6, G7 and G8 all PASS.

| Gate | What the script does |
|---|---|
| G1 | Newest fight date in live search.json is on or after the newest completed card in index.json |
| G2 | Runs check_gate_g2.py against live |
| G3 | Runs C4's grading_page_check.js against live, using the locked out.json from origin/audit-locks. NOT RUN until both exist on this checkout and on audit-locks |
| G5 | Runs mobile_check.py (36 pages at 390 px) against live: no sideways scroll, nothing sticking out, no console errors |
| G6 | Last completed run of: price freshness, odds bot, card-night loop, post-card rebuild, card sync, Pages deploy. Each must be success or skipped. **If a card has a bout with no official-close quote, the scheduled post-card run goes red (by design; C4).** Check the named bouts, then rerun the workflow by hand with a reason (`allow_missing`). This keeps G6 from reading red on go/no-go day for a known gap |
| G7 | main_guard.served_scan on origin/main: 0 served files naming an offshore book |
| G8 | Live app.js carries "US books plus one sharp reference book". Sean's answer to Needs Sean 7/8 still decides |

## Dry run, Nov 29 08:48Z (live = main 6e2d8a25)

| Gate | Result | Why |
|---|---|---|
| G1 | PASS | Nov 21 = Nov 21 |
| G2 | NO-GO, as expected | Needs Tuesday's build. A dry run of that build passes (gate_g2_prep_2026-11-29.md) |
| G3 | NOT RUN | C4's check script and the lock are not merged yet |
| G5 | NO-GO, as expected | The home page favicon 404. Fixed on mobile-fixes |
| G6 | NO-GO, as expected | Price freshness failed Nov 29 00:43Z. Fixed on launch-week |
| G7 | PASS | 4,081 served files, 0 naming an offshore book |
| G8 | NO-GO, as expected | The wording arrives with the methodology and grading merges |

Every NO-GO today maps to a branch or step already on the plan. None is a new problem.
