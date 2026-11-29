# Grading page after the 10-card window (C4, Nov 29)

**Problem:** the grading page counted every manifest card with results. Once card 11 (Dec 5) is graded it would join
the 10-card tiles: tested on a synthetic card 11, all 15 locked numbers moved (graded fights 125 to 137, shrunk Brier
0.2496 to 0.2468, D-code 9-16 to 11-18). G3 would fail from Dec 6, and the published window grade would no longer
match its lock.

**Change:** the tiles and "Every graded fight" table use only cards with grading_window_index 1-10. Later cards
appear in an "After the window" section with their own tiles and table. Nothing is dropped. The window stays fixed
at the locked 10 (Kirk: right for launch; Sean confirms).

## After-the-window tiles (follow-up, Nov 29)
- Every tile states its count and its cards, e.g. "win % Brier, shrunk (11 fights, 1 card with an official close)",
  "flag result, 1u each (3 flags, 1 card)", "veto shadow result (4 dogs, 1 card)".
- **Small-sample rule, set before any after-window card exists:** below **100 fights with an official close** the
  section has no pos/neg colour and a note reads "11 fights over 1 card: too few to judge alone. No colour, and no
  reading of the model against the close, until 100 fights...". The section never says better or worse at any n
  (checked by grading_page_visual_check.py V5).
- **Why 100:** about the size of the locked window itself (109 fights with an official close), and even there the
  shrunk-vs-close interval crossed zero. A smaller after-window sample cannot say more than the window did. At the
  usual 11 to 12 graded fights per card, 100 is about card 19 or 20. Changing it needs a dated note here first.

## Checks
Pre-registered (PREREG.md, sha256 03e84794...):

| Rule | Result |
|---|---|
| P1 no card 11: G3 PASS, page HTML byte-identical to c4/grading-page-patch | PASS |
| P2 old code + synthetic card 11: G3 FAIL | FAIL as expected, 15 mismatches |
| P3 new code + synthetic card 11: G3 PASS, after-window equals card 10's own numbers | PASS: shrunk 0.2189 vs close 0.2378 on 11 fights |
| P4 public scan 0 hits, no jsdom errors | PASS |

`check_after_window.js` (the G3-style guard for this section). PASS needs: A, G3 passes with later cards present,
so the locked 15 cannot move; B, the section is rendered apart from the window tiles; C, every tile states its count
and its cards; D, below 100 fights there is no colour and the small-sample note is shown.

| Run | Result |
|---|---|
| new code + synthetic card 11 | PASS |
| old window code + card 11 | FAIL (A: 15 mismatches; B: no section) |
| minimum set to 1 | FAIL (D: 2 coloured tiles, no note) |
| a tile without its counts | FAIL (C) |

Rerun: `make_c11.sh <checkout> <out>`, then
`node audits/launch/after_window/check_after_window.js --locked <locked out.json> --root <out>` (jsdom on NODE_PATH).

## Merge order and final versions for C1 (GO_PUBLIC_CHECKLIST)
C4's three grading branches are combined in **c4/grading-launch**, one merge unit that replaces c4/grading-page-patch
in C1's rehearsal order. Inside it: c4/grading-page-patch, then c4/grading-after-window, then c4/grading-short-labels,
merged in that order with no conflicts.

| Step | Branch | app.js after the step |
|---|---|---|
| 1 | launch-week | v38 (fast-forward) |
| 2 | mobile-fixes | v39, css v27, favicon |
| 3 | methodology-page | conflict on the app.js line: take v40 |
| 4 | **c4/grading-launch** (not c4/grading-page-patch) | conflict on the app.js line: take **v43** |

**Final: form/app.js?v=43, form/style.css?v=27.** Replayed on a scratch tree from main 6e2d8a25. The only conflicts are
the index.html app.js line at steps 3 and 4. After step 4, all of these pass:
- G3, with default and short labels;
- check_after_window.js with a synthetic card 11;
- the public scan (0 hits) and every scripts/test_*.py.

Do not merge c4/grading-page-patch, c4/grading-after-window or c4/grading-short-labels separately. They stay as
review branches. If C1 has already merged c4/grading-page-patch at v42, merge c4/grading-launch next and take v43.
Short labels stay off by default (`?labels=short` previews them) until Sean picks the wording.

**Merge the tip of c4/grading-launch.** Commits after 075268dc (no app.js change; still v43):
- official-close join aliases spivak and brenner, for the Dec 5 feed spellings (Sergey Spivak, Elves Brenner). Without them card 11's
  official close misses Spivac vs Pinto and Rebecki vs Brener. Cards 8-10 recompute unchanged (0 of 39 closes move);
  tests 20/20.
