# GO PUBLIC CHECKLIST: UFC Fight Form, before the Dec 5 card

Written Nov 29 2026, 05:40 ET, by C1 for Kirk and Sean; updated 06:45 ET to C4's new heads 07:20 ET with step 1b (pages-exclude) 07:45 ET with C4's card-notes rewording 08:00 ET with C4's Dec 5 dry-run fixes 14:50 ET: every merge and push is on Sean's explicit go (steps 1 and 1b are Sean's list item 1); 13:15 ET: slot 7 = 2e2b01fa (C4 rebuilt chain), runbook branch 94bd48df; 13:00 ET final: step 6 = ca4d12ef, staging 4dd529a5, scope cut to POST_LAUNCH_BACKLOG.md, final dry run DRYRUN_FINAL_2026-11-29.md; 13:40 ET with step 6 = ea6595b2 (final tree 7fe17c1d) and the pre-push hook exception (hook-config fc6fbc4b), 12:10 ET with the n/window wording fixes on prepublic-qa (b631073c, final tree 9e995af5), 10:50 ET with C4's name-join fix (step 6 c4/grading-launch d528be90), the slot-7 lock 8c4ed501 and the Dec 5 UFC.com order (step 9 dec5-golive 6f609282). Runbook branch 4494ba17 optional. One-screen summary for Kirk and Sean: claude/GO_PUBLIC.md (project). Main is 6e2d8a25 (live). Nothing below is merged yet unless it says done. LAUNCH_WEEK.md has the background; this is the to-do list.

## 1. Final order: history rewrite first, then merges (each step's cache line)
Replayed again Nov 29 ~11:45Z on a scratch copy of main 6e2d8a25, with the rewrite dry run applied, in exactly this order, using the heads in the table. Nothing was pushed.

**Rule:** every merge that changes form/app.js gets the next version number, so phones never keep an old app.js. After C4's unit the version is **app.js?v=43 / style.css?v=27** (C4's README). Step 7 is not a main merge, so it stays v43. Step 8 (prepublic-qa) changes app.js and takes **v44**. Final: **app.js?v=44 / style.css?v=27**. Only mobile-fixes changes style.css.

| Step | What | Head used in the replay | Conflict | app.js / css after | Needs |
|---|---|---|---|---|---|
| 0 | **History rewrite of 35607e60** (HISTORY_REWRITE_35607e60.md): methodology-page squashed to one commit (tree = a8681c6f); public-claims rebased on top (same trees) | dry-run refs mp-clean 4ac130be (tree = a8681c6f), pc-clean ef51ff3c (tree = local 159b5190) | n/a | n/a | Sean decides; Kirk runs (force-push) |
| 1 | dec5-cards-entry | 9cc4e721 | none | v38 / v26 | **Sean's go** (Sean's list item 1, rec: go today; polling only, publishes nothing); Kirk merges |
| 1b | **pages-exclude** (local): `_config.yml` exclude list so Pages stops publishing audits/, scripts/, tests/, markov/, data/official/, cards.yml and every .md (internal_notes/README.md); post_merge_check checks excluded paths for 404; test_pages_exclude.py; main_guard.served_scan (G7) follows the real served set and scans code; Jekyll 3's default excludes repeated (C4 point 2) | 8f7459d5 | none | v38 / v26 (no app.js or css change) | **Sean's go** (Sean's list item 1, rec: go today; publishes nothing, closes a live exposure); Kirk pushes and merges. Merge early: the exposure is live now (offshore book names in served scripts/*.py; raw .md with no noindex). Placed before launch-week so the launch audit docs are never published |
| 2 | launch-week | local head (remote 40dd07bc + launch docs only; replay used 39c9d8df) | none | v38 / v26 | Go |
| 3 | mobile-fixes | 96ab9963 | none | **v39 / v27** | Go |
| 4 | methodology-page (rewritten) | 4ac130be | index.html: **keep v40** | **v40** / v27 | Sean's wording OK (G4) |
| 5 | public-claims (rewritten) | ef51ff3c (= remote bbbd9af0 + local 159b5190) | none; app.js changes, so **set v41** | **v41** / v27 | Sean's wording OK |
| 6 | c4/grading-launch (C4's single unit: page-patch + after-window + short-labels; don't merge those separately) | **ca4d12ef** (fast-forward chain: 12794280 raw_csv; 43ecb0e7 card-notes rewording; f96f8eff Dec 5 dry-run fixes: official close retries the card's own names on after-window cards, preflight uses the same join, post_card_rebuild writes results into "awaiting_results" events; d528be90 live-price name join in app.js: both fighters, or one only when unique, never surname alone; Dec 5 14/14 priced, past cards 215/218; ea6595b2 the 7 em-dash strings in two card files (moicano-vs-nolan, vegas-124); ca4d12ef the four markov/*.md docs and one pattern in markov_md_to_json.py, served card files unchanged; app.js stays v43) | index.html: **keep v43** | **v43** / v27 | audit-locks fast-forward to **8c4ed501** first (step 7); BOOK_REF_VENUE secret before Dec 6 |
| 7 | **C4's locked after-window grader mode: no main merge.** The locked grader (grade_after_window.py + its check script, sha256 3b8de647... / 7d0df411...) lives on audit-locks; this step is the staged push of audit-locks to **2e2b01fa** (item 5; C4's rebuilt chain, which replaces 8c4ed501 with the same locked file contents), done before step 6. **C1's call: 8c4ed501, not 268ac808.** It is a fast-forward of 268ac808 that only adds 13 files and appends MANIFEST lines (0 deletions; the window out.json b3b3e083 and the after-window grader files are unchanged), so G3 and the after-window check read the same locked numbers. It also locks window_spelling_check.py, the source of the "two spelling bouts" figure in C4's draft disclosure line, which would otherwise be unreproducible if Sean publishes it. C4's runbook branch c4/card11-grading-runbook 4494ba17 is optional for main (C4's call): it also merges clean after step 6 with no version change, and every check below passes either way | n/a | n/a | v43 / v27 | Kirk pushes audit-locks one commit at a time (4b483497 up to 2e2b01fa); after step 6, rerun G3 and the locked check_after_window.js with `--after-json` |
| 8 | prepublic-qa (local; pre-public QA fixes, plus the 12:10 ET n/window wording fixes: D-code glossary entry, sample sizes on six Labs log ROI rows) | b631073c | none | **v44** / v27 (set v44 on the branch before merging; the replay bumped it) | Sean's go, Kirk runs; push needed first (local only) |
| 9 | dec5-golive (contains dec5-cards-entry, so no cards.yml conflict) | **6a78b96a** (local; Friday D-code comparison added, audits/ only; DRAFT list and odds/D-code draft in UFC.com order; golive README points to C4's Tue/Wed Markov runbook) | none | unchanged | Tue/Wed UFC.com recheck, then the DRAFT rename; Fri |
| 10 | noindex-flip-prep (local): allow list for noindex.py, ships empty, so no served page changes | fa85fec2 | none (dry-merged onto the final tree) | unchanged | Sean's go, Kirk runs; push first. Can go any time |
| 11 | The flip itself (option A: index.html + form/corrections.html), its own commit | built Thu from noindex_flip_runbook.md | n/a | unchanged (no app.js change) | Sean's yes + option; after step 0 and steps 1 to 9; Thu Dec 3 |

**Each real merge:**
- merge origin/main into the branch first;
- round-18 served-set check and MAIN_AT_CHECK re-pin;
- `merge_main.sh` from the branch worktree;
- push on Kirk's go;
- `post_merge_check.py`.

**Order inside step 0 and step 5:**
- 159b5190 (two more post-hoc labels, see section 2) is local and unpushed. If Sean approves it, push it to public-claims **before** the rewrite and use its SHA in the force-with-lease line. Otherwise drop it and keep bbbd9af0.
- The rewrite must happen before steps 4 and 5. After either one merges, main's history would need rewriting too.

## 2. Replay results (final tree 6b7de090; da92b66a after the 11:15 ET doc-only commits, same served output; rerun 13:40 ET on **7fe17c1d** with step 6 = ea6595b2 (also through the real per-step flow in a sandbox, flow_rehearsal/): pages build, G3 default/short/reference-name, locked after-window A to E, visual check (final and card 11 copy), tape check R4, scan 0 hits, served_scan 0 of 3,732, noindex 59/59, card guard, 13/13 + 2 Python tests, overlay 9/9, R1/R3 (517 paths 404), phone check 36/36, 0 served card files with an em dash; earlier rerun 12:10 ET on 9e995af5 with prepublic-qa b631073c: same conflicts and versions, and G3 incl. the reference-name check, the locked after-window check A to E, scan 0 hits, served_scan 0 of 3,732, noindex 59/59, card guard, 13 + 2 Python tests, overlay 9/9, R1/R3 (509 paths 404) and the phone check 36/36 all pass; scratch, Nov 29 ~15:50Z; steps 0 to 10 incl. 1b, step 7 being audit-locks only, locked numbers from 8c4ed501)

| Check | Result |
|---|---|
| Conflicts | Only the index.html cache line, at steps 4 and 6 (1b and 10 merge clean) |
| Final versions | app.js?v=44, style.css?v=27 |
| Rewrite effect | 35607e60 not in the merged history; the stake figure appears 0 times in origin/main..HEAD |
| G3 grading page vs the lock (8c4ed501; window out.json b3b3e083, unchanged since fa86146a) | PASS, exit 0: 0 mismatches; wording present; reference book not named |
| Locked check_after_window.js from 8c4ed501 (same file as 268ac808), A to E (synthetic card 11 via make_c11.sh, `--after-json` from the locked grader) | PASS, exit 0: locked 15 hold; section separate; counted; neutral below 100 fights; page = locked grader (9 tiles + counts) |
| Locked grade_after_window.py (sha256 3b8de647..., same on 268ac808 and 8c4ed501) | Synthetic card 11: output equals the locked out_test_site_card11.json. Real tree: 0 cards, 0 fights |
| C4 grading_page_visual_check.py, 390 px + desktop | PASS, exit 0, on the final tree (V1 to V4) and on the synthetic card 11 copy (V1 to V7) |
| C4 raw_csv/tape_check.py, 390 + 1280 px, with prepublic-qa's real rule | R4 PASS, exit 0: card 8 shows the CSV link and it loads; the other 9 show none |
| Local GitHub Pages build (github-pages 233), with vs without step 1b | R1: only the planned internal files disappear, every other output byte-identical; R3: 509 excluded paths 404 on a local serve, public sample 200; all 12 data/cards files and data/manifest.json 200; _audit/locks_history.json and the tracked .pyc files 404. G3, the after-window check A to E, the visual check and the tape check also PASS on the built output |
| scan_public.py vs origin/main | exit 0; 365 files, 0 hits (final tree incl. 1b and 10) |
| Served files naming an offshore book (main_guard.served_scan, now exclude-aware and scanning code too; step 1b) | 0 of 3,732 on the final tree. The same scan finds 5 on main today (served scripts/*.py), which the old scan skipped |
| Same order with the runbook branch 4494ba17 merged after step 6 (tree cf1a355d) | same versions; every check above passes; scan 330 files, 0 hits; 11 of 11 test files |
| noindex-flip-prep (step 10) on top | merges clean; noindex 59/59, list empty |
| noindex.py --check | exit 0; 59/59 |
| Card guard --require-official | exit 0; PASS |
| G5 phone check + QA crawl on the built final site (final_build_check_2026-11-29.md; rerun on 6b7de090) | G5 PASS 36/36 at 390 px; crawl of 242 page loads: 0 sideways scroll, 0 failed requests, 0 broken images, 0 stake or stub text; 272 site-file links all resolve; only the known cosmetic items remain |
| Repo tests | 14 of 14 Python test files pass on the final tree (incl. test_pages_exclude.py, test_noindex.py, and C4's test_official_close_preflight.py and test_post_card_rebuild.py), plus C4's scripts/test_overlay_live.js 9/9 (the live-price join). audits/round29/test_guard.js still not run (needs the Apps Script loader file, which isn't in the repo) |

**Wording re-scan of the merged app.js** (edge words plus hard-coded figures in static text):
- **Fixed on public-claims locally (159b5190):**
  - the price board's "2% edges broke even in the backtest here", now labelled post hoc;
  - the Markov discipline layer's "Rules learned from the five-year data", now "drawn from five years of past data (post hoc, not pre-registered)".
- **Left as is, descriptive or rule settings, no edge implied:**
  - the bet-rule thresholds;
  - the 15% Markov pull;
  - the corrections record (+5.17u to +4.68u);
  - "Beat the closing line", which is a CLV count with its n;
  - the Labs judging trend ("about 2% since 2024", under the post hoc Labs header);
  - the Research robustness line ("0.1% of fights", under the post hoc Research header).
- **Remaining "edge" words** are either negations ("not a tested edge", "not a proven edge") or per-fight model edge columns, which are model opinions rather than record claims.

## 2b. Pre-public QA (Nov 29, local launch build; report prepublic_qa_2026-11-29.md on local prepublic-qa)
- **Scope:** 121 pages at 390 px and at 1280 px; 2,349 links checked against the router and the data files.
- **Clean:** 0 sideways scroll, 0 failed requests, 0 broken images, 0 stake figures, 0 stub or placeholder text, 0 dead-end links after the fixes.
- **Fixed on prepublic-qa:**
  - dead CSV links on 9 tape pages (the link now needs `raw_csv: true` in the card file; **C4: set it on card 8**);
  - 5 judge links that opened a bare banner;
  - wrong browser titles on 4 legacy widget pages.
- **Left, cosmetic:**
  - ~~two clipped "%" labels in the per-fight embeds at 390 px~~: rechecked 11:40 ET, a false positive (screen-reader-only text inside a 1 px hidden box; no sideways scroll);
  - favicon 404 when standalone iframe pages are opened directly;
  - judges.json is 1.1 MB raw (217 KB gzipped).

## 3. Cleared vs still Sean's call
**Cleared (no Sean needed):**
- Merge order and versions are fixed and replayed, final v44/v27.
- The rewrite dry run removes the stake figure and keeps every tree identical.
- G3, the after-window check, the public scan, the offshore-name scan, noindex, card guard and repo tests pass on the final tree.
- The phone check passes on 37 pages.
- The dec5-golive cards.yml conflict is pre-resolved.
- G2 full-build checker and runbook are ready.
- The go/no-go runner is ready.
- The pre-public QA crawl is clean after the prepublic-qa fixes.
- The noindex flip is prepped (steps 10 and 11): one commit on Thursday, dry run green.
- The internal-files exposure has a fix (step 1b), checked on a local Pages build: public output byte-identical, internal files 404.

**Still Sean's call (one line each):**
- Run the history rewrite (step 0), or don't.
- Approve the methodology wording (#/how, Markov page; G4).
- Approve the public-claims wording, including local commit 159b5190 and the n/window fixes on prepublic-qa b631073c (Public_Claims_n_Window_Pass_2026-11-29.md).
- Small-sample note outside the grading page (Model sheet-tracker sub-tables with 5 to 19 fights, Model "Underdogs 6-14", Labs title fights 98): **C1 rec: yes, one standing sentence under the Model and Labs headers ("Groups under 100 fights are too small to judge alone"), added on prepublic-qa, no new version.**
- Close wording: "US books plus one sharp reference book"; fight pages US-only (G8).
- Footer "prototype" and the sheet tables / ARCHIVE block on Duration pages. (The 3 internal card notes: Kirk picked option 2; C4 reworded them on step 6.)
- Merge go for steps 1 to 3 (1 today).
- "Bruno Silva (MW)" label and the sheet-ID full build (G2), Tue.
- BOOK_REF_VENUE repository secret before Dec 6.
- noindex decision (G10): option A, B or C in noindex_flip_runbook.md (A recommended); repo private flip (G11).
- Spread-tracker guard diff; T1/T2 addendum; Amosov D-code veto (letter vs spirit).
- **Sean (item 1 on his list): go for steps 1 and 1b** (dec5-cards-entry, pages-exclude; rec: go today, publishes nothing, closes a live exposure). Kirk merges or pushes only on Sean's explicit go.
- **Kirk, after Sean's go:** fast-forward audit-locks to **8c4ed501** (it contains 268ac808 and fa86146a, and is a fast-forward of audit-locks 4b483497) before step 6; push the local prepublic-qa branch (now **b631073c**) when you want it in the order.
- **C4:** done: `raw_csv: true` on card 8 and in both converters (12794280), the card-notes rewording (43ecb0e7), the Dec 5 dry-run fixes (f96f8eff), the live-price name join (d528be90), the em-dash cleanup (ea6595b2), the name-join lock (8c4ed501) and the UFC.com read of Dec 5; every check passes on the merged tree 6b7de090.

## 4. Items still needed (detail)

| # | Item | Owner | Status | Evidence | Deadline |
|---|---|---|---|---|---|
| 1 | Merge dec5-cards-entry (odds bot starts Dec 5 prices) | Sean's go, Kirk runs | Ready | MERGE READY locally; feed = DRAFT 14 bouts, odds-feed guard PASS | Today, Nov 29 |
| 2 | Merge launch-week (price-freshness fix) | Sean go | Ready | Tested on 3 cases; G6 is red until this lands | Mon Nov 30 |
| 3 | Merge mobile-fixes | Sean go | Ready | 36 pages clean at 390 px; desktop unchanged | Mon Nov 30 |
| 4 | Full build with the sheet ID + "Bruno Silva (MW)" label (G2) | Sean (ID, label); C1 runs the checks | Prep done | full_build_runbook.md; full_build_check.py tests 7/7 (new C7: no status regression after a card; gate-g2-prep 75b47798, local); dry run passes G2. Rule: after a card, no full build until the results dataset has it | Tue Dec 1, before Dec 5 goes upcoming |
| 5 | audit-locks: slot 7 = C4's rebuilt chain, tip **2e2b01fa** (268ac808, 504ae5bc PUBLIC_OK-only, 02591372, 2e2b01fa; replaces 8c4ed501; d52a2241 superseded) | Kirk | Ready on C4's side, local until Kirk pushes. Hook check (sandbox, installed hook, stand-ins built to C4's description): one commit per push, all 7 pass (b7c293a1, fa86146a, b372064b, 268ac808, 504ae5bc, 02591372, 2e2b01fa); allowlisting files before they arrive is fine (the hook only checks that pushed files are listed). The whole range as ONE push is blocked (13 lines), so never push the tip alone. A blocked push changes nothing: if any step blocks, stop | c4/audit-locks rebuilt chain; flow_rehearsal/HOOK_EXCEPTION.md | Before G3, Wed Dec 2 |
| 6 | Grading page merge (step 6, c4/grading-launch ca4d12ef, incl. the card-notes rewording, the Dec 5 dry-run fixes and the live-price name join; runbook branch 4494ba17 optional, C4's call) | C4 builds; C1 merges on go | Ready on branch | G3, check_after_window A to E and the visual check PASS on the combined tree | Wed Dec 2 |
| 7 | Repository secret BOOK_REF_VENUE (for the post-card official close) | Sean | Not set | G6_official_close_secret doc: without it the first post-merge card fails loud | Before Dec 6 (day after the card) |
| 8 | Methodology wording approval: #/how and the Markov page (G4) | Sean | Draft | methodology_review_2026-11-29.md (5 wording calls) | Wed Dec 2 |
| 9 | Public-claims wording approval | Sean | Draft | public_claims_2026-11-29.md | Wed Dec 2 |
| 10 | Public close wording ("US books plus one sharp reference book") and the US-only fight-page line (G8) | Sean | Queued | Needs Sean 7 and 8 | Wed Dec 2 |
| 11 | Footer "prototype", sheet tables / ARCHIVE block on Duration card pages, internal card notes still in served JSON | Sean decides (footer, ARCHIVE block); C4 owns the card JSON | Card notes done: Kirk picked option 2, C4 reworded the 3 notes on c4/grading-launch 43ecb0e7 (Card_Notes_Reworded_2026-11-29.md; old wording 0 times in the served files on the final tree). Footer and ARCHIVE block still open | methodology_review open items 2 to 4 | Wed Dec 2 |
| 12 | Go/no-go run | Kirk runs `gonogo.py --mobile` | Runner ready; G7 fixed (gate-g2-prep 75b47798, local; push to use it) | gonogo_runbook.md; G6 known-gap line included; G7 now checks the real served set and live 404s (NO-GO on live until step 1b; PASS on the fixed build served locally) | Wed Dec 2 |
| 13 | noindex decision (G10), flip if yes | Sean decides; C1 flips | Prep done (noindex-flip-prep fa85fec2, local) | noindex_flip_runbook.md: options A/B/C, dry run on the launch tree passes, 14/14 tests | Decide Wed; flip Thu Dec 3 |
| 14 | History rewrite for 35607e60 (stake figure on two branches) | Sean decides; Kirk runs | Prepped, not run | HISTORY_REWRITE_35607e60.md | Before noindex comes off |
| 15 | Repo private flip (G11) | Sean | Open | LAUNCH_WEEK row 9 (Actions minutes) | Sean's call |
| 16 | Dec 5 card: UFC.com check, rename the DRAFT list, confirm times, merge dec5-golive | C4 read UFC.com in Chrome; C1 applies; Sean's go, Kirk runs | UFC.com read Nov 29: same 14 pairs, corners, 6/8 split and times; order differed twice and is now applied on local dec5-golive 6f609282 (DRAFT list + odds/D-code draft, D1-D3 PASS) | ufccom_check_2026-11-29.md (c4/dec5-card11-staging 21a23b32); precheck update | Recheck on UFC.com Tue/Wed (pairs and order) before the rename; merge Fri Dec 4 |
| 17 | Card 11 Markov run and site card | C4 | Inputs staged | c4/dec5-card11-staging | Thu Dec 3 |
| 18 | Sean loads Dec 5 in the sheet and publishes; Friday refresh; rehearsal; spread lock. **Before the paste, C1 runs compare_dcode_vetoes.py** (C4's Tue/Wed sheet_inputs vs the Nov 27 veto list; exit 1 = flip to show Sean, exit 2 = bouts don't match) | Sean, Kirk; C1 runs | Waiting; comparison script and tests T1-T5 ready on dec5-golive 6a78b96a | dec5-golive README (Friday order) | Fri Dec 4 |
| 19 | Spread-tracker guard diff + re-lock before the spread lock | Sean | Open | Needs Sean 3 | Thu Dec 3 |
| 20 | Amosov D-code veto (letter vs spirit) | Sean | In the morning brief; rule left as written | precheck_2026-11-29.md | Before Dec 5 bets |
| 21 | T1/T2 addendum vs the Nov 24 registration | Sean | Open | Needs Sean 5 | Before card 11 is scored |
| 22 | Stop publishing internal files (step 1b, pages-exclude) | Sean's go, Kirk runs; C1 merges | Ready on local branch | internal_notes/README.md: inventory worst first, R1 to R6 PASS on main and the launch tree | Today or Mon Nov 30, before launch-week |
