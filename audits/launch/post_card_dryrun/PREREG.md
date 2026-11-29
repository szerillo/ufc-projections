# Post-card rebuild dry run, card 10 (written before the run, Nov 29)
Sandbox: local bare origin (copy of c4/grading-page-patch 62efe16e); pushes go there only, nothing reaches GitHub.
Start state = "morning of Nov 22": card 10 (Nov 21) set back to upcoming in events/index/manifest, bout results removed,
close_official and close_official_status removed from data/cards card 10. Everything else as on the branch.
Steps run in workflow order, from a depth-1 clone of the sandbox origin, with a depth-1 sparse checkout of
sharp-tracker data/mma (as the workflow does). Scripts get --today 2026-11-22 where they take it.

Pass rules
R1 every step exits 0, in order.
R2 after the flip: Nov 21 event status awaiting_results, out of index upcoming, manifest card 10 graded; guard has no G1 line.
R3 official close: every bout's close_official on card 10 equals the branch's committed value (p_a, n_books, ref_book,
   mins_before); same bouts blank. The status marker matches except its date fields.
R4 a second full run makes no commit.
R5 a run with BOOK_REF_VENUE unset on the start state: Official close exits 2 naming the card, and the status commit
   still landed in the sandbox origin.
Any failure is reported as is; no rule is changed after the run.
