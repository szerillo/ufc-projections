# Accuracy pass on public claims (Nov 29 2026, branch public-claims)

**Rule applied:** every number on the site (records, Brier, ROI-type language) must show three things:
- its sample size;
- its window;
- whether it is **pre-registered**, a **forward record** (graded as it happened, not registered first) or **post hoc** (found by looking back at the same data).

Anything that implies an edge the locked tests did not show is reworded. This is a DRAFT; Sean approves the wording.

The branch sits on methodology-page (a8681c6f). In the merge order it goes right after methodology-page, so app.js becomes v41 there. C4's combined grading branch (c4/grading-launch) then takes v43, the final version.

## Pages checked and what changed

| Page | Before | Sample / window shown? | Label added or wording changed |
|---|---|---|---|
| Research (#/research), header | Fights and date range shown | Yes | "Everything on this page is post hoc ... describes the past and is not an edge" |
| Research #3 | "Price shopping turns that into a small edge ... positive every year" | n shown | **Implied an edge.** Now: "Price shopping narrows the gap". Also states that the best price is taken across every book in the archive, including books not available in the US and stale quotes, and that it is not a tested edge |
| Research #4 | "Take favorites early and underdogs late." | - | **Advice implying an edge, never tested.** Removed; now "Post hoc; first seen can be later than the true opener" |
| Research #5 | "The value was in having the earlier number." | - | **Implied an edge.** Now "Post hoc; whether an earlier price would have paid is not tested here" |
| Research #6 | "The one lean is the over 4.5 in five-round fights" | n shown | Labelled post hoc. Added: the pre-registered recheck (C4, Nov 27) found it above price but could not rule out chance (registered read: NOT SHOWN), and a forward DraftKings test starts Dec 5 |
| Research robustness note | Hard-coded "bias slope 1.19, 70%+ favorites +4.3% at the best price" | No source | Figures removed (not reproducible from a locked script); "post hoc, same archive" added |
| Labs header | "8,987 UFC fights · 2,422 with closing lines (2022 on)" | Yes | "every win rate and ROI here is post hoc: a description of past fights, not a tested edge" |
| Labs, Spots | "The one that beat the close: career strike differential 2+" | Years and n shown; it already said "not a proven edge" | "in this archive (post hoc)" added to the heading |
| Model, sheet tracker | "102 graded fights over 8 cards", 10-1 +4.68u, 10-18 +0.09u | Yes (fights, cards) | "A forward record of the recommendations as they were made, not a pre-registered test; the rules changed during the window (v4.6 to v4.9)" |
| Model, published projections | "June to November", record, ROI, CLV | Yes | "A forward record of what was published, not a pre-registered test" |
| Model, blend box | "so the model carries some information the close does not" | n shown | **Implied an edge from an in-sample fit.** Now: "Those weights are fit on the same fights they score (in-sample), so this is not evidence of an edge" |
| How the numbers work (#/how) | "a few small moves that held up in testing" | - | Now "chosen from backtests of past seasons (post hoc). Several are now in pre-registered forward tests, and none is claimed as a proven edge" |
| Markov methodology | "long fights ... have gone the distance more often than priced" | - | "In our archive ... post hoc; a pre-registered recheck in November 2026 found the five-round direction positive but could not rule out chance" |
| Markov methodology, D-code | "because that group has lost money historically" | - | "lost money in a five-year backtest (post hoc; over the first ten graded cards the vetoed dogs actually won money, as the grading page shows)" |

## Claims that imply an edge the locked tests did not show
1. **Research #3, price shopping "small edge":** post hoc, and part of the "best price" came from books US bettors cannot use. The locked 80%+ favorite work (audit-locks 05cb7469) supports the price floor, not a general shopping edge.
2. **Research #4, "take favorites early":** never tested.
3. **Research #5, steam, "the value was in the earlier number":** never tested.
4. **Five-round over 4.5 / 5R GTD lean (Research #6, Markov methodology):** the registered recheck read NOT SHOWN. The DraftKings-only cut is post hoc.
5. **Model blend, "information the close does not":** an in-sample fit.
6. **#/how, "held up in testing":** the moves came from post hoc backtests. T1, T2 and T4 are registered forward tests not scored yet; T3 is a shadow log.
7. **D-code veto rationale:** the 10-card window shadow went the other way (vetoed dogs 9-16, +4.52u on the staged lock b3b3e083). Disclosed in the text; the rule itself is unchanged (Sean's call).

## Not changed here
- **Grading page (#/duration-grading), C4's branches.** It shows samples and the 10-card window. It could add one line saying the 10-card window was set before card 1 (pre-registered window) and that cards after the window are a forward record. That is a wording item for C4.
- **Fight embeds and card tables** show per-fight model "edge" vs fair odds. That is a model opinion about one fight, not a record claim, so I left it.
- **Labs per-angle tables** (age, reach, position, late-booked, judges, refs) each show n and are covered by the new Labs header label.

## Checks (full merge-order rehearsal with this branch, scratch tree)
- **Merge order:** dec5-cards-entry, launch-week, mobile-fixes, methodology-page, public-claims, c4/grading-launch (C4's single merge unit), dec5-golive.
- **Conflicts:** only the index.html cache line. Final app.js v43, css v27 (rerun ~11:00Z with c4/grading-launch 075268dc).
- **G3:** grading page vs the staged lock passes, 0 mismatches; reference book not named.
- **Hygiene:** noindex 59/59; 0 of 4,129 served files name an offshore book; every scripts/test_*.py passes.
- **Phone check:** 37 pages at 390 px, no sideways scroll, nothing sticking out, no console errors.
