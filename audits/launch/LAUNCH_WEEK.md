# LAUNCH WEEK: UFC Fight Form public launch (Nov 30 to Dec 4 2026, ahead of the Dec 5 card)

Written 2026-11-29 by C1 for Kirk and Sean. State checked the same day: main 14680204, live site
https://szerillo.github.io/ufc-projections/ (HTTP 200). Updated 03:05 ET with Sean's Nov 29 answers: main is now 6e2d8a25.

## Sean's answers (Nov 29, via Kirk)
- **ufcstats-refresh: GO.** Merged and live (row 2).
- **Read-only reads of the projections sheet: OK.** Reads only, never writes, and the ID still goes in no file, commit or page.
- **Official closing-line basis: US books + Sean's named sharp reference book,** used everywhere (grading page, replays, posts). Per fight it is the median no-vig across DraftKings, FanDuel, BetMGM, Caesars and the reference book, with 2+ books needed. C4's grading branch already uses it.
  - Public files and pages call it "US books plus one sharp reference book" and don't name the book (see Needs Sean 7).
  - The tests already registered (T1/T2, T4, the DK 5R test) keep the close they were registered on. Changing it would change a registration.
- **Book-accuracy backtest: done.** It was registered first (d6020af4), then scored. No candidate beats the official basis, so the basis stands (row 11).

## What exists now (live on main)
- **Fight Form site (single-page app, form/app.js):** home, cards list and card pages (#/cards, #/card/...), fight pages
  (#/fight/...), fighter pages and search (#/fighters, #/fighter/...), compare, rankings, judges, Labs, Research, Model tracker
  (#/model), About, Glossary, Corrections page (form/corrections.html). Data: 798 event files, ~2,785 fighter files, UFCStats
  results via the Greco1899 dataset plus the odds archive. No card is in the "upcoming" slot right now (Dec 5 not published).
- **Duration Model section (Markov V4.1b):** #/duration (cards), #/duration/<card>, #/methodology (how the Markov sim works),
  #/duration-grading (grading page; on main it covers 5 of the 10 window cards).
- **Embeds:** per-fight Fight Form embeds, card / moneylines / props tables for each published card (embeds/<slug>/), built by
  friday_refresh.sh from Sean's sheet export; verifier and negative suite gate every build.
- **Process guards on main:** card guard (stale "upcoming", recent fights, official list), embed gate, main guard + served-set
  check, public scan (secrets, offshore names, unit stakes), noindex check, odds-feed guard (Friday step 1b, merged Nov 28),
  daily post-card rebuild, card-sync check, odds bot (30 min, card-night loop).
- **Search visibility:** every served page carries noindex,nofollow (Sean's Nov 20 call). No robots.txt (a project site cannot
  serve one). The repo is still public (github.com/szerillo/ufc-projections answers 200); the private flip planned for Nov 22
  has not happened.

**Go-public to-do list:** audits/launch/GO_PUBLIC_CHECKLIST.md (22 items with owner, status, evidence and deadline; merge order with the app.js version after each step, final app.js v44 / css v27: C4's c4/grading-launch v43, then prepublic-qa v44). **History rewrite for 35607e60:** prepared, not run, in audits/launch/HISTORY_REWRITE_35607e60.md. **Accuracy pass on public claims:** branch public-claims 044c0269.

## Blockers to a public launch

| # | Blocker | What is needed | Owner | Effort | Lands |
|---|---|---|---|---|---|
| 1 | **Go public: noindex** | Sean's call that "public launch" means indexable. Then: drop noindex from served pages and builders, turn scripts/noindex.py from "must have" into "must not have" (or retire it), add a sitemap if wanted. Search Console request after. **Prep done Nov 29 (noindex-flip-prep fa85fec2, local):** noindex.py takes an allow list that ships empty; the flip is then one commit; audits/launch/noindex_flip_runbook.md has Sean's options (A: site app + corrections page indexable, the rest hidden), Thursday steps, verification and rollback. Two things Sean should know before deciding: hash routes mean search shows one page (the home page), not each fight; and 66 internal .md pages (runbooks, SHEET_MAP, audit notes) are served as pages and stay hidden only through the layout tag, which the list refuses to touch (row 12 takes them off the site entirely). | Sean decides; C1 builds | 30 min Thu | Thu Dec 3 (decision by Wed) |
| 2 | **Data freshness** | **Done Nov 29:** merged to main 6e2d8a25 after the round-18 check, with the pin moved to 14680204, merge_main.sh MERGE READY, and the post-merge check passing on 56 files. **Live data moved:** latest fight on the site went from 2026-11-07 to 2026-11-21 (search.json, 2,785 fighters; Last-Modified 07:53 UTC Nov 29). The index.json "built" stamp still reads Nov 10, because this refresh patched files rather than running a full rebuild. The next full build (row 3) resets it. | C1 | - | Done |
| 3 | **Fighter disambiguation + Bruno Silva (MW) label** | Branch fighter-disambig: splits the two Bruno Silvas; fixes wrong bios (Jean Silva shows DOB 1977, real 1996; Mike Davis, Michael McDonald, Anthony Romero, Victor Valenzuela). Needs Sean's OK on the public label "Bruno Silva (MW)" and a full build_form.py run with the private sheet ID (UFC_SHEET_ID), which only Sean's environment has. **Prep done Nov 29 (gate-g2-prep f855e042):** runbook audits/launch/full_build_runbook.md; full_build_check.py refuses a build that drops sheet/model or odds blocks, changes a graded result, loses a file or keeps the old stamp (tests 5/5; a build without the sheet ID is caught on C1). **Nov 29, after C4's post-card fix (f96f8eff):** a full build after a card, before the results dataset has it, re-emits that card from the odds feed as "upcoming" (or drops it), undoing the post-card flip and results. New check C7 refuses a status regression (tests 7/7, gate-g2-prep 75b47798); runbook rule: no full build after a card until the dataset has it. Tuesday is before Dec 5, so not affected. | Sean (label + ID); C1 builds/merges | 2 h | Tue Dec 1 |
| 4 | **Grading page + audit-locks** | **Built Nov 29:** the grading page is C4's c4/grading-launch d528be90 (step 6), and the lock is built (c4/audit-locks-name-joins-2026-11-29 8c4ed501, which contains fa86146a and 268ac808). Left: Kirk's audit-locks fast-forward (4b483497 to 8c4ed501), then the step 6 merge. | C4 built; Kirk fast-forward; C1 merges | 15 min | Wed Dec 2 |
| 5 | **Odds-feed guard** | Done: merged Nov 28 (14680204), Friday dry run green at steps 0, 1, 1b. Nothing left. | - | - | Done |
| 6 | **Mobile / UX check, whole site** | **Done on branch mobile-fixes 96ab9963 (Nov 29).** Checked 36 pages at 390 px; none scrolled sideways even before the fix. Fixed: header plus nav took 230 px (now 105, one scrolling row), clipped stat values, a squeezed bout column, scroll shadows on wide tables, judges' score spacing, the favicon 404. Rerun clean; desktop unchanged. Report: audits/launch/mobile_check_2026-11-29.md. Needs a merge go. | C1 | done on branch | merge Mon Nov 30 |
| 7 | **Methodology page** | **Drafted on branch methodology-page a8681c6f (Nov 29); Sean approves the wording (G4).** New #/how "How the numbers work" (market line, Form Figure/Elo/Form Line, projection model and v4.9 bet rules, Duration Model, grading, sources). About points to it and no longer names offshore books. Duration "Card notes" are off public pages. Four stale or unlocked claims on #/methodology were fixed. Review doc audits/launch/methodology_review_2026-11-29.md lists 5 wording calls for Sean. | C1 drafts; Sean approves wording | done on branch | Wed Dec 2 |
| 8 | **Price-freshness workflow failing** | Failed every fight-weekend run since Nov 21 for two reasons, both reported as "stale price": numpy not installed (the check imports build_form, which imports form_model), and an IndexError when no card is upcoming. **Fixed on branch launch-week (Nov 29):** numpy installed, clean skip with no upcoming card, and a crash now reports as a crash, never as a stale price. Tested locally on all three cases. Needs a merge go. | C1 | done on branch | merge Mon Nov 30 |
| 9 | **Repo private flip** | Planned Nov 22, not done. Private repo + free Actions minutes: the card-night odds loop used ~1,000 min/week; Pro has 3,000/month with a $0 spending limit, so workflows could stop mid-card. Decide flip timing (after launch) or budget. | Sean | 10 min | Sean's call |
| 10 | **Dec 5 card live** | UFC.com check, rename data/official/2026-12-05.DRAFT.txt, confirm times, merge branch dec5-golive, Sean publishes from the sheet, Friday refresh, rehearsal, spread lock. Nov 29 pre-check from search results: audits/dec5/precheck_2026-11-29.md on dec5-golive d7dd4979. **UFC.com read Nov 29 (C4, in Chrome; c4/dec5-card11-staging 21a23b32):** same 14 pairs, corners, 6/8 split and times, but the order differed twice (Chokheli vs Dulatov 3rd and Spivac vs Pinto 4th; Riley vs G. Santos tops the prelims). Applied on local dec5-golive 6f609282 (DRAFT list and odds/D-code draft; the bet card runs fight 14 up to 1). The Tue/Wed recheck still decides the rename. It flags the two 5R bouts and Amosov's D-code veto by the letter of the rule. **Gap found Nov 29: main's cards.yml has no Dec 5 entry, so the odds bot isn't collecting Dec 5 prices yet** (no price history; the site's Open would be the first pull after the merge). Branch dec5-cards-entry 9cc4e721 carries only that entry, with the round-18 check and re-pin; merge_main.sh MERGE READY locally. Recommend merging it Mon or sooner on Kirk's go. BettingPros feed (structure only) = the same 14 bouts as the DRAFT; odds-feed guard PASS 14/14. | Sean + Kirk; C1 runs | Fri | Fri Dec 4 |
| 11 | **Closing-line basis** | **Done on the data side:** US books + reference book is official. The backtest found no better book: 0 of 7 candidates passed, every gap was under 0.001 nats, and every interval crossed zero. The scripts are locked in C4's combined lock (now 8c4ed501); left to do is Kirk's audit-locks fast-forward, so the grading page and the backtest numbers are reproducible. Sean also needs to settle the public wording and the fight-page line (Needs Sean 7 and 8). | C1/C4; Kirk lock go | 30 min | Wed Dec 2, with row 4 |
| 12 | **Internal files published on Pages** | Found Nov 29: with no `_config.yml`, Pages publishes every tracked file. On main that is 392 internal files (live 200): audits/, scripts/ (incl. the Apps Script loader, and five .py files that name offshore books), markov/, tests/, data/official/, cards.yml, and every .md twice (raw text, which can't carry noindex, plus a rendered page). No sheet ID, reference-book value, token or real stake in any of them; no public page links to them. **Fixed on local branch pages-exclude 8f7459d5:** `_config.yml` exclude list, post_merge_check 404 check, test_pages_exclude.py, and G7's served scan now follows the real served set and scans code (it read 0 on main while five served scripts named offshore books). Local Pages build: public output byte-identical, internal files 404. Report audits/launch/internal_notes/README.md | Kirk go; C1 merges | done on branch | Today or Mon, step 1b |

**Merge rehearsal (Nov 29, scratch tree, nothing pushed):** launch-week, mobile-fixes, methodology-page and c4/grading-page-patch merge together on main 6e2d8a25. The only conflict is the app.js cache line, resolved to v42. On the combined tree G3 (vs the staged lock), G5, G7, G8, noindex, the public scan and every repo test pass. Report: audits/launch/merge_rehearsal_2026-11-29.md (gate-g2-prep 939f20ad).

**Order:** 2 done; dec5-cards-entry (Mon or sooner, so the bot starts Dec 5 prices); 12 right after it (pages-exclude); 8 and 6 merge (Mon, both done on branch), 3 (Tue after the ID), 4 and 7 (Wed), 1 (Thu, after Sean's decision), 10 (Fri).

## Wednesday Dec 2 go/no-go (proposed; Kirk and Sean set the time and decide on any NO-GO)

**Runner:** `python3 -I audits/launch/gonogo.py --mobile` (branch gate-g2-prep f20637fe) checks G1 to G8 against live in one table; G4 and G9 to G11 print as MANUAL.
- **Nov 29 dry run:** G1 PASS. G7 read PASS but that was a false pass (it skipped .py and ignored what Pages publishes). **G7 fixed on gate-g2-prep 75b47798 (local):** it now scans the real served set, code included, and checks live that internal paths answer 404. Live today: NO-GO (5 served scripts name offshore books; SHEET_MAP and others answer 200), as expected until step 1b merges. A locally served build of the fixed launch tree passes.
- **NO-GO, each already on the plan:** G2 (Tuesday build), G5 (favicon, fixed by mobile-fixes), G6 (price freshness, fixed by launch-week), G8 (wording merges).
- **NOT RUN:** G3, until C4's check script and the lock land.
- **G5 on the final launch build (Nov 29, Pages output of tree 6b7de090 served locally; first run on 35a1c4f5):** PASS, 36 of 36 pages at 390 px; the QA crawl (242 page loads) finds 0 failed requests and 0 missing link targets, so the exclude list breaks nothing. Report audits/launch/final_build_check_2026-11-29.md.

| # | Gate | How it is checked | Pass | Blocks launch? |
|---|---|---|---|---|
| G1 | Data current | Newest fight date in live search.json | Nov 21 (now true) | Yes |
| G2 | Fighter identities | `audits/launch/check_gate_g2.py --base <site>` (branch gate-g2-prep): Bruno Silva split, Jean Silva DOB 1996, Mitchell/Yousaf links | GATE G2 PASS. Live today: NO-GO, as expected. A dry run of Tuesday's build (main + fighter-disambig, no sheet ID, not shipped) passes all three | Yes |
| G3 | Grading page | Grading page shows the 10-card window on the official basis; its numbers locked on audit-locks (C4's combined lock) | Page = locked out.json, 0 mismatches | Yes |
| G4 | Methodology page | "How the numbers work" draft approved by Sean | Sean's OK in writing | Yes |
| G5 | Mobile | mobile_check.py on live main | 0 overflow, 0 console errors, 36 pages | Yes |
| G6 | Workflows green | Price freshness, odds bot, post-card rebuild, card sync: last run of each. If a card has a bout with no official-close quote, the scheduled run goes red: check the named bouts, then rerun by hand with a reason (allow_missing) | All green, no false "stale price" | Yes |
| G7 | Public hygiene | scan_public.py; served set of main (its _config.yml exclude list, code included) scanned for offshore names; live sample of internal paths (SHEET_MAP, scripts/build_form.py, audits/MAIN_AT_CHECK.txt, cards.yml, _audit) | 0 hits; every internal sample 404; no sheet ID | Yes |
| G8 | Close wording | Pages and posts say "US books plus one sharp reference book"; fight pages show a US-only current line | Matches Sean's answer to Needs Sean 7/8 | Yes |
| G9 | Dec 5 card ready | Official list confirmed on UFC.com (first read Nov 29, order applied; recheck Tue/Wed); DRAFT renamed; times in cards.yml | Card guard PASS on the dec5-golive merge tree | No, the site can launch with "no upcoming card"; it blocks Friday |
| G10 | Search visibility | Sean's noindex decision | Decision recorded by Wed; flip Thu | No, launch can go out still unindexed |
| G11 | Repo private flip | Sean's call | Decision recorded | No |

If G1 to G8 pass Wednesday, Thursday is the noindex flip (if Sean wants it) and Friday is the Dec 5 card go-live.

## Needs Sean (one line each, so a yes is enough)
1. ~~Read-only sheet reads~~: answered OK, Nov 29.
2. ~~ufcstats-refresh merge~~: answered GO; merged Nov 29.
3. **Spread-tracker guard diff:** yes. Apply it and re-lock spread_track.py on audit-locks (new MANIFEST line) before the Dec 4 spread lock, so test rows can never reach a real lock file.
4. **Fighter disambiguation:** yes to the label "Bruno Silva (MW)", and run the full build with the sheet ID (or set UFC_SHEET_ID as an environment secret) on Tue Dec 1.
5. **T1/T2 addendum:** let the Nov 24 registration win. If the walkout snapshot misses a card, score it on the registered fallback (bot close + sheet rows, labelled); a dated correction note records that the addendum's "not counted" line was stricter than the bars allow.
6. **noindex (go public):** decide by Wed: A (site app + corrections page indexable, everything else hidden; recommended), B (A plus legacy widget pages) or C (stay hidden). Prep is done; the flip is a 30-minute commit Thu.
7. **Public wording for the close:** yes to "US books plus one sharp reference book" on pages and posts, without naming the book. That fits the standing rule against naming offshore books; say so if you want it named instead.
8. **Fight-page "current line":** keep it US books only, so the price shown is one a US bettor can actually get, and grade every result on the official basis. The alternative is the official basis on fight pages too.
9. ~~Lock go~~: Kirk, Nov 29. C4 makes one combined audit-locks commit covering its grading scripts and book-accuracy-prereg (565f2690, whose README lists every hash).
