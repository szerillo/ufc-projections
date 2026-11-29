# After-window grader: pass rules (written before the script, Nov 29)
Script: grade_after_window.py. It grades every manifest card outside the locked window (no grading_window_index, or one
above 10) from the repo's card files and Fight Form event results, on the same rules as the grading page's
"After the window" section. The locked window grader (grade_window.py, out.json b3b3e083) is not changed.
Test site: make_c11.sh copy (card 10 under slug zz-synthetic-card-11, no window index).

L1 On the real repo (no card after the window): 0 cards, exit 0, no numbers.
L2 On the test site: 1 card, and its values equal the page's after-window tiles exactly (graded cards, fights,
   shrunk Brier, official close Brier, P(dec) Brier, market GTD Brier, flags W-L and units, vetoes W-L and units).
L3 On the test site, the five Brier values and their n equal card 10's own entries in the locked out.json:
   card10.official_ml_close (11; 0.2189 / 0.2378), card10.official_ml_raw_close raw (0.2080), card10.gtd_mkt (11; 0.2957 / 0.2445).
L4 Window cards are never included: with every card's window index removed except card 10's, the script still
   reports only the cards without one, and adding grading_window_index 10 to the synthetic card drops it.
L5 The page check (check_after_window.js) gains E: page tiles equal the script output; E fails when one card result is
   flipped in the script input but not the page (shown by editing the output JSON).
L6 Lock: script, test output on the test site, PREREG and README committed with sha256 lines in analysis/MANIFEST.txt
   on a branch off the staged lock c4/audit-locks-lock-2026-11-29 (fa86146a); audit-locks itself untouched.
