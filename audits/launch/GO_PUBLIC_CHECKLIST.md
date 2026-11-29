# GO PUBLIC CHECKLIST: UFC Fight Form, before the Dec 5 card

Written Nov 29 2026, 05:40 ET, by C1 for Kirk and Sean. Main is 6e2d8a25 (live). Nothing below is merged yet unless it says done. LAUNCH_WEEK.md has the background; this is the to-do list.

## 1. Final order: history rewrite first, then merges (each step's cache line)
Replayed Nov 29 ~11:40Z on a scratch copy of main 6e2d8a25, with the rewrite dry run applied, in exactly this order. Nothing was pushed.

**Rule:** every merge that changes form/app.js gets the next version number, so phones never keep an old app.js. After C4's unit the version is **app.js?v=43 / style.css?v=27** (C4's README). The two steps added after it each take the next number when they change app.js, so the final is **v44 or v45**; style.css stays v27.

| Step | What | Head used in the replay | Conflict | app.js / css after | Needs |
|---|---|---|---|---|---|
| 0 | **History rewrite of 35607e60** (HISTORY_REWRITE_35607e60.md): methodology-page squashed to one commit (tree = a8681c6f); public-claims rebased on top (same trees) | dry-run refs mp-clean 4ac130be, pc-clean 393374b2 (local) | n/a | n/a | Sean decides; Kirk runs (force-push) |
| 1 | dec5-cards-entry | 9cc4e721 | none | v38 / v26 | Go; merge today (polling only) |
| 2 | launch-week | 40dd07bc | none | v38 / v26 | Go |
| 3 | mobile-fixes | 96ab9963 | none | **v39 / v27** | Go |
| 4 | methodology-page (rewritten) | 4ac130be | index.html: **keep v40** | **v40** / v27 | Sean's wording OK (G4) |
| 5 | public-claims (rewritten) | 393374b2 (= remote bbbd9af0 + local 159b5190) | none; app.js changes, so **set v41** | **v41** / v27 | Sean's wording OK |
| 6 | c4/grading-launch (C4's single unit: page-patch + after-window + short-labels; don't merge those separately) | 075268dc in the replay; 4895e847 in the QA build (C4 added name aliases) | index.html: **keep v43** | **v43** / v27 | audit-locks fast-forward first; BOOK_REF_VENUE secret before Dec 6 |
| 7 | **Slot: C4's locked after-window grader mode** (branch to come) | n/a | expected index.html only | next number if it changes app.js (**v44**), otherwise unchanged | C4 builds; rerun G3 + check_after_window.js after it |
| 8 | prepublic-qa (local; pre-public QA fixes) | head at QA: 42a7e0c5 | none expected (the replay merged it cleanly on top of step 6) | next number: **v44**, or **v45** if step 7 changed app.js | Kirk go; push needed first (local only) |
| 9 | dec5-golive (contains dec5-cards-entry, so no cards.yml conflict) | 5fadde27 | none | unchanged | UFC.com check, DRAFT renamed; Fri |

**Each real merge:**
- merge origin/main into the branch first;
- round-18 served-set check and MAIN_AT_CHECK re-pin;
- `merge_main.sh` from the branch worktree;
- push on Kirk's go;
- `post_merge_check.py`.

**Order inside step 0 and step 5:**
- 159b5190 (two more post-hoc labels, see section 2) is local and unpushed. If Sean approves it, push it to public-claims **before** the rewrite and use its SHA in the force-with-lease line. Otherwise drop it and keep bbbd9af0.
- The rewrite must happen before steps 4 and 5. After either one merges, main's history would need rewriting too.

## 2. Replay results (final tree 451d0a4f, scratch, Nov 29)

| Check | Result |
|---|---|
| Conflicts | Only the index.html cache line, at steps 4 and 6 |
| Final versions | app.js?v=43, style.css?v=27 |
| Rewrite effect | 35607e60 not in the merged history; the stake figure appears 0 times in origin/main..HEAD |
| G3 grading page vs staged lock (fa86146a, out.json b3b3e083) | PASS, 0 mismatches (default and short labels); wording present; reference book not named |
| C4 check_after_window.js (synthetic card 11 via make_c11.sh) | PASS: locked 15 hold, section separate, counted, neutral below 100 fights |
| G3 with synthetic card 11 | PASS |
| scan_public.py vs origin/main | 312 files, 0 hits |
| Served files naming an offshore book | 0 of 4,129 |
| noindex.py | 59/59 |
| Card guard | PASS |
| Repo tests | scripts/test_*.py 9/9 files pass; tests/ 2 passed. audits/round29/test_guard.js needs the Apps Script loader file, which isn't in the repo, so not run; no branch in the order touches apps_script |
| Phone check | 37 pages at 390 px: no sideways scroll, nothing sticking out, no console errors |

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
  - two clipped "%" labels in the per-fight embeds at 390 px (embed builder);
  - favicon 404 when standalone iframe pages are opened directly;
  - judges.json is 1.1 MB raw (217 KB gzipped).

## 3. Cleared vs still Sean's call
**Cleared (no Sean needed):**
- Merge order and versions are fixed and replayed, final v43/v27.
- The rewrite dry run removes the stake figure and keeps every tree identical.
- G3, the after-window check, the public scan, the offshore-name scan, noindex, card guard and repo tests pass on the final tree.
- The phone check passes on 37 pages.
- The dec5-golive cards.yml conflict is pre-resolved.
- G2 full-build checker and runbook are ready.
- The go/no-go runner is ready.
- The pre-public QA crawl is clean after the prepublic-qa fixes.

**Still Sean's call (one line each):**
- Run the history rewrite (step 0), or don't.
- Approve the methodology wording (#/how, Markov page; G4).
- Approve the public-claims wording, including local commit 159b5190.
- Close wording: "US books plus one sharp reference book"; fight pages US-only (G8).
- Footer "prototype", the sheet tables / ARCHIVE block on Duration pages, internal card notes in the served JSON.
- Merge go for steps 1 to 3 (1 today).
- "Bruno Silva (MW)" label and the sheet-ID full build (G2), Tue.
- BOOK_REF_VENUE repository secret before Dec 6.
- noindex decision (G10); repo private flip (G11).
- Spread-tracker guard diff; T1/T2 addendum; Amosov D-code veto (letter vs spirit).
- **Kirk:** fast-forward audit-locks to the combined lock before step 6; push the local prepublic-qa branch when you want it in the order.
- **C4:** `raw_csv: true` on card 8 (and in markov_md_to_json.py), and the after-window grader mode for slot 7.

## 4. Items still needed (detail)

| # | Item | Owner | Status | Evidence | Deadline |
|---|---|---|---|---|---|
| 1 | Merge dec5-cards-entry (odds bot starts Dec 5 prices) | Kirk go | Ready | MERGE READY locally; feed = DRAFT 14 bouts, odds-feed guard PASS | Today, Nov 29 |
| 2 | Merge launch-week (price-freshness fix) | Sean go | Ready | Tested on 3 cases; G6 is red until this lands | Mon Nov 30 |
| 3 | Merge mobile-fixes | Sean go | Ready | 36 pages clean at 390 px; desktop unchanged | Mon Nov 30 |
| 4 | Full build with the sheet ID + "Bruno Silva (MW)" label (G2) | Sean (ID, label); C1 runs the checks | Prep done | full_build_runbook.md; full_build_check.py tests 5/5; dry run passes G2 | Tue Dec 1, before Dec 5 goes upcoming |
| 5 | audit-locks fast-forward to the combined lock (C4 grading + book accuracy) | Kirk | Staged | c4/audit-locks-lock-2026-11-29 fa86146a; out.json b3b3e083 | Before G3, Wed Dec 2 |
| 6 | Grading page merge (step 6, c4/grading-launch) | C4 builds; C1 merges on go | Ready on branch | G3 PASS on the combined tree | Wed Dec 2 |
| 7 | Repository secret BOOK_REF_VENUE (for the post-card official close) | Sean | Not set | G6_official_close_secret doc: without it the first post-merge card fails loud | Before Dec 6 (day after the card) |
| 8 | Methodology wording approval: #/how and the Markov page (G4) | Sean | Draft | methodology_review_2026-11-29.md (5 wording calls) | Wed Dec 2 |
| 9 | Public-claims wording approval | Sean | Draft | public_claims_2026-11-29.md | Wed Dec 2 |
| 10 | Public close wording ("US books plus one sharp reference book") and the US-only fight-page line (G8) | Sean | Queued | Needs Sean 7 and 8 | Wed Dec 2 |
| 11 | Footer "prototype", sheet tables / ARCHIVE block on Duration card pages, internal card notes still in served JSON | Sean decides; C4 owns the card JSON | Open | methodology_review open items 2 to 4 | Wed Dec 2 |
| 12 | Go/no-go run | Kirk runs `gonogo.py --mobile` | Runner ready | gonogo_runbook.md; G6 known-gap line included | Wed Dec 2 |
| 13 | noindex decision (G10), flip if yes | Sean decides; C1 flips | Open | LAUNCH_WEEK row 1 | Decide Wed; flip Thu Dec 3 |
| 14 | History rewrite for 35607e60 (stake figure on two branches) | Sean decides; Kirk runs | Prepped, not run | HISTORY_REWRITE_35607e60.md | Before noindex comes off |
| 15 | Repo private flip (G11) | Sean | Open | LAUNCH_WEEK row 9 (Actions minutes) | Sean's call |
| 16 | Dec 5 card: UFC.com check, rename the DRAFT list, confirm times, merge dec5-golive | C1 (UFC.com fetch needs approval or Sean's browser), Kirk go | Pre-check done | precheck_2026-11-29.md: main event, 5R co-main, main card order match | UFC.com Tue/Wed; merge Fri Dec 4 |
| 17 | Card 11 Markov run and site card | C4 | Inputs staged | c4/dec5-card11-staging | Thu Dec 3 |
| 18 | Sean loads Dec 5 in the sheet and publishes; Friday refresh; rehearsal; spread lock | Sean, Kirk; C1 runs | Waiting | dec5-golive README (Friday order) | Fri Dec 4 |
| 19 | Spread-tracker guard diff + re-lock before the spread lock | Sean | Open | Needs Sean 3 | Thu Dec 3 |
| 20 | Amosov D-code veto (letter vs spirit) | Sean | In the morning brief; rule left as written | precheck_2026-11-29.md | Before Dec 5 bets |
| 21 | T1/T2 addendum vs the Nov 24 registration | Sean | Open | Needs Sean 5 | Before card 11 is scored |
