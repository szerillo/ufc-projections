# Public claims: n / window / label pass on the final launch tree (Nov 29 2026, 12:10 ET, C1)

**Rule checked (public_claims_2026-11-29.md):** every record, ROI, Brier or edge-type number on the site must show three things:
- its sample size;
- its window;
- whether it is pre-registered, a forward record or post hoc.

**What was checked:** the built Pages output of da92b66a. All 62 SPA routes were rendered at 1280 px, with collapsed sections opened. Every line with betting-performance language (units, ROI, Brier, CLV, edge, win or hit rate, a W-L record next to bets, flags, dogs or favorites) was extracted, 147 unique lines in all. Each line was checked for a nearby label and for n and window, then read by hand.

## Results
| Page | Finding | Action |
|---|---|---|
| Glossary (#/glossary) and the D-CODE badge tooltip (same text) | "historically −36.6% ROI": no n, no window, no label. The methodology page dropped this figure earlier, and the grading page shows the vetoed dogs won money over the first ten cards | **Fixed** (prepublic-qa b631073c): now uses the methodology page's wording ("lost money in a five-year backtest (post hoc); over the first ten graded cards the vetoed dogs won money (see the grading page)") |
| Labs log (#/labs/log) | Six ROI rows had no sample size: layoff, debut, southpaw, 10+ vs 1-3 UFC fights, chin, card slot / title fights | **Fixed** (b631073c): each row now carries the count shown on its linked Labs tab, copied from the rendered tab: 239, 379, 603, 205, 1,095 fights / 425 with lines, 200, 98. LABS_LOG.md synced. Only those 6 rows of labs_log.json change |
| Labs log, two more rows | "Cardio as a pre-fight bet" (-2.4% ROI) and "best-price shopping worth about 1.8 pts of ROI" show no n, and no count for them appears on the linked tab | Left. Both are negative or "no edge" findings, under the post hoc Labs header. A count needs the original run; the next Labs rebuild should print it |
| Labs log, descriptive rows | Win rates and model accuracy with no n (age gap, reach, round model 84%, etc.) | Left: descriptive, not betting claims; post hoc header and "2022 on" footer apply |
| Model (#/model) | Published projections 35-28, -5.47u, CLV 32/57, Brier on 175 fights | Pass: June to November window, n shown, "forward record ... not a pre-registered test" |
| Model, sheet-tracker sub-tables | n is shown, but some groups are 5 to 19 fights | n present (passes the rule). Small-sample note is a **Sean call** (below) |
| Research, Labs tabs | Strategy and angle tables | Pass: n per row, years shown, post hoc header |
| Grading page | 125 fights over 10 cards; tiles carry their n | Pass (locked, G3) |
| Duration card pages | "edge +20.5 pts" per fight | Model opinion vs market, not a record claim; no change |

**Also seen, not a claims issue:** C4's Duration card notes contain em dashes in prose (for example the Cortes Acosta card's "REAL Ko-Turman GTD -110" flag line). Those notes are C4's card files, so this is noted for C4, not changed here.

## Pass rules (written before the edits) and results on the new final tree 9e995af5
- **W1:** the glossary has no -36.6% and uses the methodology wording. **PASS** on the rendered #/glossary.
- **W2:** every added count equals its linked tab's rendered count. **PASS**: all 8 strings render on #/labs/log. The tab data is unchanged; vs da92b66a only app.js (1 line), labs_log.json, LABS_LOG.md and the checklist doc differ.
- **W3:** labs_log.json changes only in those 6 rows. **PASS**: same serializer, same other keys, same row count.
- **W4:** every check still passes on the replay. **PASS**:
  - G3 (default, short, with the reference-name check);
  - the locked after-window check A to E;
  - scan 0 hits (exit 0);
  - served_scan 0 of 3,732;
  - noindex 59/59;
  - card guard;
  - 13 Python test files + tests/ 2 + overlay 9/9;
  - Pages R1/R3 (509 internal paths 404);
  - phone check 36/36.
- **W5:** no version change. **PASS**: app.js?v=44 / style.css?v=27. prepublic-qa stays the v44 step.

**Pitfall:** the locked check_after_window.js copy in /tmp/aw8 looks for grading_page_check.js next to itself. Run it with `--g3 audits/launch/grading_page_check.js`, or check A fails for a reason unrelated to the site.

## Sean calls
- **Approve the n/window wording above** as part of the public-claims approval. **C1 rec: approve.** It matches wording Sean already has in the methodology draft, and every number comes from the site's own tabs.
- **Small-sample note outside the grading page.** **C1 rec: yes,** one standing sentence under the Model and Labs headers ("Groups under 100 fights are too small to judge alone"). It would go on prepublic-qa, with no new version.

Nothing was pushed, merged or published, and noindex is unchanged.
