# Internal files on GitHub Pages: inventory and fix (C1, Nov 29 2026)

Branch pages-exclude, local, not pushed. Pass rules were committed first: PREREG.md (2c19c0ad, sha256 94c303fe...).

## What was served (local Pages build, github-pages 233 / Jekyll 3.10, the version Pages runs; checked against live)
- **Main 6e2d8a25:** 392 internal files are published, all answering HTTP 200 live:
  - audits/ 280, scripts/ 86, markov/ 15;
  - the root runbooks (7 .md, 6 rendered .html);
  - cards.yml, data/official/, tests/.
- **The full launch tree:** 459 internal files, 63 of them .md.
- **Every .md is served twice:** as raw text, which can't carry noindex, and as a rendered .html page.
- **Public links:** no public page links to any of them. Some public files name one in comments, text or data fields; none of those is rendered as a link:
  - app.js says "kept in the repo as LABS_LOG.md";
  - the Markov card JSONs carry `source_doc` / `source_csv` paths that app.js never reads;
  - labs_review.json, angle_stats.json, card_overrides.json and two projections JSONs cite audits/ or scripts/ files as their source;
  - HTML comments in embed.html and ufc_334_fight_form.html name the build scripts.

## Flags, worst first (categories and counts only; no private value is copied here)
1. **Offshore book names in served code.** Five files: scripts/build_form.py (21), verify_fight_embeds.py (10), scan_public.py (8, its own patterns), build_line_history.py (4), form_model.py (3). All are live. `main_guard.served_scan` skips .py, so G7 never counted them.
2. **Raw .md served as plain text, with no noindex possible.** 45 on main, 63 on the launch tree:
   - decision records naming Sean and Kirk (35 and 26 files);
   - bet-rule and grading internals;
   - the history-rewrite runbook;
   - LAUNCH_WEEK and GO_PUBLIC_CHECKLIST.
3. **Sheet structure and the loader source.** SHEET_MAP (.md and .html), scripts/apps_script/*.gs (the Apps Script loader), and sheet_v47.py and its test (cell references). The sheet ID is not in any of them.
4. **Working paths and local endpoints in runbooks.** /tmp paths (100), 127.0.0.1 and localhost in FRIDAY_RUNBOOK, audits/round34 and round35.
5. **Ops files:** cards.yml, data/official (the Dec 5 DRAFT list), audit outputs, audits/MAIN_AT_CHECK.txt.

**Checked and clear:**
- No sheet ID: the one 44-character match is a heading slug in audits/card_tables_2026-11-13/round4.
- No reference-book value (official_close_card.py shows `BOOK_REF_VENUE=...`).
- No email, token or key.
- No real stake: the three stake-word hits explain the unit rule.
- "Pinn" in audits/round36/MM1_PREREG.md is the word "Pinned".

## Fix
- **`_config.yml`** with `exclude: "*.md", audits/, analysis/, scripts/, tests/, markov/, data/official/, cards.yml`.
  - Files stay in the repo; Pages stops publishing them. `*.md` matches across folders, so every .md is covered, now and later.
  - Setting exclude replaces Jekyll's default list (Gemfile, node_modules, vendor/); none of those exist here.
- **scripts/post_merge_check.py** skips excluded paths when comparing a merge with live. It checks up to 5 of them for a 404 once the deploy is current. Without this, the first merge touching an audits .txt/.json/.html would fail, because the file 404s by design.
- **scripts/test_pages_exclude.py:**
  - fails if a tracked file outside the public set would be published;
  - fails if a public file is excluded, if any .md is published, or if a .nojekyll appears;
  - unit-tests the matcher.
  The public set is root *.html, form/, data/ minus data/official/, and embeds/.

## Results (pass rules R1 to R6; all pass)
| Rule | Main 6e2d8a25 + branch | Launch tree 65f1c7ba + branch |
|---|---|---|
| R1 only the planned internal files disappear; every other output byte-identical; nothing new | PASS: 4,126 to 3,728 files, 398 gone = planned | PASS: 4,198 to 3,733, 465 gone = planned |
| R2 app renders the same (run on the built output) | n/a (unchanged bytes) | G3 PASS vs lock b3b3e083; C4 visual check PASS; tape_check R4 PASS |
| R3 local serve: excluded paths 404, public sample 200 | PASS: 400 paths 404; 9 public 200 | PASS: 468 paths 404; 9 public 200 |
| R4 scan_public.py exit 0 | 0 hits | 0 hits |
| R5 noindex.py | exit 0, 59/59 | exit 0, 59/59 |
| R6 tests | 10 of 10 files (incl. test_pages_exclude.py) | 11 of 11 |
| post_merge_check against both builds, served locally | new build: PASS (3 excluded files 404) | old build: FAIL, naming SHEET_MAP.md, audits/MAIN_AT_CHECK.txt and scripts/build_form.py as "should be 404" |
| round-18 served_set_check | 0 orphans | 0 orphans |

**Reproduce:** build each tree with `github-pages` 233 (`require "github-pages"`, `JEKYLL_ENV=production`, UTF-8 locale), then run:
`python3 -I audits/launch/internal_notes/pages_build_check.py --src <tree> --before <old build> --after <new build>`

**After the merge (live):**
- `curl -s -o /dev/null -w '%{http_code}' https://szerillo.github.io/ufc-projections/SHEET_MAP.md` returns 404; scripts/build_form.py and audits/MAIN_AT_CHECK.txt also return 404.
- index.html, form/app.js and an embed return 200.
- post_merge_check.py does the 404 part itself.

**Not fixed here:**
- While the repo is public (G11), all of these files stay readable on github.com.
- The book names in scripts/*.py remain in the repo and its history.
- Old copies may stay in search caches until recrawl.

## Every served .md on the launch tree (63)
| Served .md | Flags (category: count) | Public page that mentions it |
|---|---|---|
| DEPLOY.md | - | none |
| FORM.md | - | none |
| FRIDAY_RUNBOOK.md | internal url 4 | none |
| LABS_LOG.md | - | form/app.js (named only, not a link) |
| PUBLISH.md | - | none |
| README.md | - | none |
| SHEET_MAP.md | - | none |
| audits/ACTIONS_LOG.md | - | none |
| audits/POST_334_BACKLOG.md | - | none |
| audits/card_tables_2026-11-13/README.md | - | none |
| audits/card_tables_2026-11-13/round2/README.md | - | none |
| audits/card_tables_2026-11-13/round3/README.md | - | none |
| audits/card_tables_2026-11-13/round4/README.md | - | none |
| audits/card_tables_2026-11-13/round5/README.md | - | none |
| audits/card_tables_2026-11-13/round6/README.md | - | none |
| audits/card_tables_2026-11-13/round7/README.md | - | none |
| audits/dec5/card_check_2026-11-27.md | - | none |
| audits/dec5/golive/README.md | - | none |
| audits/dec5/odds_draft/README.DRAFT.md | - | none |
| audits/dec5/precheck_2026-11-29.md | - | none |
| audits/dec5/spread_dryrun/README.md | bet card / stake words 1, internal url 1 | none |
| audits/launch/GO_PUBLIC_CHECKLIST.md | - | none |
| audits/launch/HISTORY_REWRITE_35607e60.md | internal url 2 | none |
| audits/launch/LAUNCH_WEEK.md | - | none |
| audits/launch/after_window/PREREG.md | - | none |
| audits/launch/after_window/README.md | - | none |
| audits/launch/grading_page_check.md | internal url 2 | none |
| audits/launch/grading_short_labels_2026-11-29.md | - | none |
| audits/launch/methodology_review_2026-11-29.md | - | none |
| audits/launch/mobile_check_2026-11-29.md | - | none |
| audits/launch/prepublic_qa_2026-11-29.md | - | none |
| audits/launch/public_claims_2026-11-29.md | - | none |
| audits/launch/raw_csv/PREREG.md | - | none |
| audits/launch/raw_csv/README.md | - | none |
| audits/odds_guard/README.md | - | none |
| audits/round13/Earlier_Start_PREREG.md | - | none |
| audits/round13/Embeds_Kirk_Checks_Round13_2026-11-12.md | - | none |
| audits/round21/Southpaw_Box_v2_PREREG_2026-11-12.md | - | none |
| audits/round23/Bio_Fill_PREREG_2026-11-12.md | - | none |
| audits/round24/Drift_Box_PREREG_2026-11-12.md | - | none |
| audits/round25/Missing_Reach_Bias_PREREG_2026-11-12.md | - | none |
| audits/round27/Bio_Refresh_PREREG_post334.md | - | none |
| audits/round28/Embeds_Kirk_Checks_Round28_2026-11-12.md | - | none |
| audits/round29/Embeds_Kirk_Checks_Round29_2026-11-12.md | - | none |
| audits/round29/README.md | - | none |
| audits/round30/Embeds_Kirk_Checks_Round30_2026-11-12.md | - | none |
| audits/round31/LOADER_DECISION.md | - | none |
| audits/round33/README.md | - | none |
| audits/round34/README.md | - | none |
| audits/round35/README.md | internal url 1 | none |
| audits/round36/MM1_PREREG.md | - | none |
| audits/round36/README.md | - | none |
| audits/round36/report_0609Z_as_published.md | - | none |
| audits/round36/report_0609Z_prices_fresh_sim.md | - | none |
| audits/ufcstats_refresh/README_2026-11-27.md | - | none |
| data/official/README.md | - | none |
| markov/UFC_334_Gane_vs_Hokit_V41b_Output.md | - | data/cards/ufc-334-gane-vs-hokit.json (named only, not a link) |
| markov/UFC_FN_Buckley_vs_Malott_V41b_Output.md | - | data/cards/ufc-fight-night-buckley-vs-malott.json (named only, not a link) |
| markov/UFC_FN_CortesAcosta_vs_Walker_V41b_Output.md | - | data/cards/ufc-vegas-124-cortes-acosta-walker.json (named only, not a link) |
| markov/UFC_FN_Moicano_vs_Nolan_V41b_Output.md | - | data/cards/ufc-fight-night-moicano-vs-nolan.json (named only, not a link) |
| markov/UFC_FN_Prochazka_vs_Stirling_V41b_Output.md | - | data/cards/ufc-fight-night-prochazka-vs-stirling.json (named only, not a link) |
| scripts/apps_script/stale_input_guard_HOOKS.md | - | none |
| scripts/collect/README.md | - | none |

## Addendum A results: G7's served scan (main_guard.served_scan) follows the real served set
| Rule | Result |
|---|---|
| G-R1 main 6e2d8a25, no `_config.yml` | Old scan: 4,081 served, 0 hits. New scan: 4,081 served, 5 hits (the five scripts above). The gap is real and now caught |
| G-R2 main + this branch | 3,727 served, 0 hits; the served set equals the tracked files in the local Pages build, as a set |
| G-R2 launch tree + this branch (beea524b) | 3,732 served, 0 hits; same set equality |
| G-R3 | served_set_check exit 0 (it now also reports main's five scripts as "still present unchanged" until this merges; report only); scan_public exit 0; noindex 59/59; tests 10/10 (branch) and 12/12 (final tree a23918b8) |

merge_main.sh runs main_guard from the branch being merged. Merging this branch therefore scans a tree that already has the exclude list, and every later merge does too.

## C4's relay (claude/C4_Served_Files_For_C1_2026-11-29.md), checked against this branch (Nov 29)
| C4 point | Result |
|---|---|
| 1 no `.nojekyll` anywhere | PASS: none on this branch, main, or any launch or c4/* branch. test_pages_exclude.py fails if one appears. On the built site `_audit/locks_history.json` and `scripts/__pycache__/*.pyc` (2 tracked) return 404 |
| 2 Jekyll 3 replaces the default exclude list | **Was missing; fixed in 0b57cfa0.** Gemfile, Gemfile.lock, node_modules, vendor/bundle/, vendor/cache/, vendor/gems/ and vendor/ruby/ are now in the list, and the test checks them. None exists in the repo today. GitHub Pages' own default is `["CNAME"]`, which it re-adds itself. Rebuilt: R1/R3 still PASS on main (398 gone, 402 paths 404) |
| 3 markov/ and audits/ excluded; data/ card files and the manifest still served | PASS on the final launch tree 4b0184d6: all 12 data/cards files and data/manifest.json return 200. markov/UFC_334_sheet_inputs.csv, the markov output .md and its .html return 404. C4 found no inbound links into markov/ or audits/ (site, 119 Action Network articles back to Aug, web search) |
