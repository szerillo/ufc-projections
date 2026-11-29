# GO PUBLIC CHECKLIST: UFC Fight Form, before the Dec 5 card

Written Nov 29 2026, 05:40 ET, by C1 for Kirk and Sean. Main is 6e2d8a25 (live). Nothing below is merged yet unless it says done. LAUNCH_WEEK.md has the background; this is the to-do list.

## 1. Branch merge order and the app.js version after each step
Rehearsed Nov 29 in a scratch tree in this exact order (nothing pushed). The only conflict is the cache-version line in index.html.

**Rule:** every merge that changes form/app.js gets the next version number, even when there is no conflict, so phones never keep an old app.js. That supersedes "the last merge keeps v42". With public-claims in the order and C4's combined grading branch, the final number is **v43**, the same final version C4's README gives.

| Step | Branch (head) | What it ships | Conflict | app.js / css after | Needs |
|---|---|---|---|---|---|
| 1 | dec5-cards-entry (9cc4e721) | Dec 5 cards.yml entry: the odds bot starts polling | none | v38 / v26 | Go (merge today; polling only) |
| 2 | launch-week (latest head; docs only after 4abd9478) | Price-freshness workflow fix, launch docs | none | v38 / v26 | Go |
| 3 | mobile-fixes (96ab9963) | Phone header/nav, stat wrap, scroll shadows, favicon | none | **v39 / v27** | Go |
| 4 | methodology-page (a8681c6f) | #/how page, About slimmed, card notes off public pages | index.html, set to v40 | **v40** / v27 | Sean's wording OK (G4) |
| 5 | public-claims (bbbd9af0) | Post hoc / forward / in-sample labels; edge claims reworded | none | **v41** / v27 | Sean's wording OK |
| 6 | c4/grading-launch (075268dc) = C4's merge unit: grading-page-patch + grading-after-window + grading-short-labels | 10-card grading page on the official close (window fixed, later cards in their own section), short-label option, post-card official close step | index.html, set to v43 | **v43** / v27 | audit-locks fast-forward (combined lock) before it goes public; BOOK_REF_VENUE secret before Dec 6. **Do not merge the three C4 branches separately** |
| 7 | dec5-golive (5fadde27) | Dec 5 card files, DRAFT list, spread dry run | none (cards.yml pre-resolved Nov 29) | v43 / v27 | UFC.com check, DRAFT renamed, Fri |

**Each step:**
- merge origin/main into the branch first (the C4 branches are based on 7cf625ba);
- round-18 served-set check and MAIN_AT_CHECK re-pin;
- `merge_main.sh` from that branch's worktree;
- push on Kirk's go;
- `post_merge_check.py`.

**Combined-tree checks after step 7 (rehearsal, Nov 29 ~11:00Z, from main 6e2d8a25):**
- G3 grading page vs the staged lock passes (0 mismatches; reference book not named);
- C4's after-window check passes A (locked 15 unchanged). B fails only because no card 11 exists yet; it needs C4's synthetic card 11 (after_window/README.md);
- noindex 59/59;
- 0 of 4,129 served files name an offshore book;
- every scripts/test_*.py passes;
- the phone check passes on 37 pages.

## 2. Items still needed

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
