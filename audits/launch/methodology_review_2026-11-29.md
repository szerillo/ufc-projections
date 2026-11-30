# Launch item 7: methodology review and draft "How the numbers work" page (Nov 29 2026)

Branch methodology-page, built off main 6e2d8a25. **The wording is a DRAFT for Sean to approve.** Nothing is merged.

## What changed on the branch
1. **New page, #/how ("How the numbers work").** It covers five groups:
   - the market line: current/close, Fair, and the close used for grading;
   - Form Figure, the rating, Elo and the Form Line;
   - the projection model: the moves and the v4.9 bet rules, including the 80%+ favorite rule with its -500 floor, the 5R GTD rule and the unit rule;
   - the Duration Model (pointer);
   - grading.
   It also has Sources and "What this is not". It quotes no backtest number; every figure on it is a rule setting.
2. **About** keeps its intro, past performances, tale of the tape and sources. The sections on lines, model, bet rules, distance and grading now point to #/how.
   - This also removes one public sentence that named "offshore books" (standing rule). No served file under form/, index.html, data/cards or markov contains the word now.
3. **Duration card pages no longer show "Card notes."** They now render only an optional `public_notes` list, which no card has yet.
   - The internal notes (§1d, "source doc", sheet rule text, a non-US exchange price, rumor corrections) are no longer shown.
   - They are still inside data/cards/*.json, which is served. See open item 3.
4. **The Markov methodology page (#/methodology):** stale or unlocked claims fixed (table below).
5. **Cache-busting:** app.js v40. If mobile-fixes (v39) merges first, index.html gets a one-line conflict; keep v40.

## Claims on public pages: source and status

| Page | Claim (before) | Status | Now |
|---|---|---|---|
| #/methodology | "2,591 UFC fights" backtest; "+23% ROI, positive six straight years, 141 fights" for 5R GTD | Not locked. C4's Nov 27 recheck could not re-derive the +23% (no GTD price history in the archive) | Described in words, no numbers |
| #/methodology | "heavyweight fights now decide 44-48% while priced near 34%" | The HW GTD lean is paused (v4.7); the recheck sample was too thin | Removed |
| #/methodology | "early evidence suggests raw tracks the market better... the blend will be deleted if grading confirms" | Out of date. The 10-card grading has raw scoring worse than shrunk (C4, not yet locked) | Points to the grading page; no direction stated |
| #/methodology | D-code "-36.6% ROI on 252 fights, negative every year" | Not locked | "That group has lost money historically" |
| #/methodology | "Expected outcome stated in advance: the duration channel beats the market" | The window is graded. On P(dec) the market scored better (C4 Nov 27, not yet locked) | "Results are on the grading page, including where the model did worse than the market" |
| #/about | "offshore books... add nothing" | Breaks the standing rule | Removed |
| #/how (new) | "We tested whether any single book... predicts better... None did." | Book-accuracy backtest, registered d6020af4. NOT REPRODUCIBLE until C4's combined lock | Keep only once the lock lands (go/no-go G3/G8); otherwise cut that sentence |
| #/how (new) | "US books plus one sharp reference book" | Depends on Sean's answer to Needs Sean 7 | Draft wording |

## Open items for Sean (wording calls, not changed here)
1. **Approve the #/how wording,** or mark changes. This is go/no-go gate G4.
2. **The footer still says "prototype".** Drop it at launch?
3. **The internal card notes are still in the served JSON files.** Should C4 move them to a private file and have markov_md_to_json.py write a short `public_notes` list instead? C4 owns those files, so this branch doesn't edit them.
4. **Duration card pages show "SHEET INPUT TABLE" and an "ARCHIVE block (paste into the sheet)" with a Copy button.** Both are working tools on a public page. Keep them, rename them, or hide them at launch?
5. **#/methodology's "discipline layer" says "no method props below 50% implied".** The sheet's v4.7 method gate allows a small method bet at 5+ points of edge. That line describes the Markov rules, not the sheet's. Keep it, or align the two?

## Check
- **At 390 px:** #/how, #/about, a Duration card page and #/methodology render with no sideways scroll and no page errors.
- **Scans:** noindex check clean on 59 served pages; public scan 0 hits.
