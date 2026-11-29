# Grading page after the window: card 11 test (written before the change, Nov 29)
Problem: vDMGrading counts every manifest card with results; card 11 (Dec 5) would join the 10-card tiles and move every
number off the locked out.json (b3b3e083), so G3 fails and the published window grade stops being reproducible.
Change: window tiles and the "Every graded fight" table use only cards with grading_window_index 1-10. Cards without one
(card 11 on) render in a separate "After the window" section (own tiles + own table), never mixed into the window.
Synthetic card 11 = a copy of card 10's card JSON under a new slug, grading_window_index removed, added to a copy of the
manifest (results resolve from the same event file). Copy only; nothing committed.
Pass rules
P1 branch, no card 11: G3 PASS and window tile text byte-identical to c4/grading-page-patch.
P2 old code + synthetic card 11: G3 FAIL (shows the problem is real).
P3 new code + synthetic card 11: G3 PASS (window unchanged) and an "After the window" section with 1 card whose fight
   count and shrunk/close Brier equal card 10's own window-only values.
P4 public scan 0 hits; no console errors in jsdom.
