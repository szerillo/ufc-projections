# Card notes reworded (checklist item 11, option 2; Kirk, Nov 29)

Three internal notes in the served card files now read as neutral public text, with every data number kept:

| Card | Before | After |
|---|---|---|
| UFC 334 | Sheet rule (v4.7): Hasan about 86% de-vigged triggers the 80%+ favorite rule. | After the vig is removed, Hasan is about 86% to win (above 80%). |
| Nov 21 | Sheet rule (v4.7): no favorite reaches 80% de-vigged (highest Aliskerov 71.5%, Topuria 70.8%). | After the vig is removed, no favorite is at 80% or more (highest: Aliskerov 71.5%, Topuria 70.8%). |
| Nov 21 | Fight 11 market GTD 17.8% (gap -4.1) added Nov 29 from the lane's final card doc: Lorenz-Nurgozhay props re-scraped Thu Nov 19 evening, before the card. | Fight 11 market GTD 17.8% (gap -4.1), added to this page Nov 29; props collected Thu Nov 19 evening, before the card. |

The two "Sheet rule" lines also changed in markov/*.flags.json, so a card rebuild keeps the new wording.
source_doc, source_csv and _merged_from_doc are untouched.

## Rules (PREREG.md, written before the edit) and results
| Rule | Result |
|---|---|
| Q1 only the 3 strings change; data numbers kept | PASS on data numbers. **As written, the rule also covered the "4.7" in "(v4.7)" and the "4" in the lane name; both labels were the internal references being removed, so they are dropped. This is the one departure from the rule as written.** |
| Q2 verify_fight_embeds.py, --slug ufc_334 and fn_prochazka_stirling, plain and --negative: same output and exit code | PASS: identical once a random temp-folder name in one traceback is masked. All four runs exit 1 both before and after (no UFCStats cache on this machine) |
| Q3 markov_md_to_json.py before vs after: same data output except the 3 strings; markov_card_build.py differs only in the 2 "Sheet rule" lines | PASS. A rebuild drops the hand-added Fight 11 note before and after alike |
| Q4 page text, 21 routes (grading page, 10 card pages, 10 tape pages), branch alone and launch tree (+ methodology-page, public-claims) | PASS. Branch alone: 2 card pages change, only by the 3 strings. Launch tree: no change, because methodology-page renders only public_notes |
| Q5 public scan exit 0 and 0 hits; repo tests; G3 | PASS; the locked after-window grader output is unchanged |
