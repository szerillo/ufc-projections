# Grading page: phone-friendly tile labels (draft option, Sean picks)

Branch c4/grading-short-labels (on c4/grading-page-patch). **Default unchanged:** the page still shows the current long
labels; a jsdom render matches the current page byte for byte. Preview the draft with `?labels=short` before the hash:
`index.html?labels=short#/duration-grading`. In short mode one note line under the tiles carries what the labels drop:
"Brier: lower is better. Close = official close, US books plus one sharp reference book. Card 1 had no raw column."

Each tile now carries data-k (and data-n / data-c for its counts), so the G3 check reads the numbers whatever the
wording. G3 check: PASS on default, PASS with `--short`, PASS on the old page (falls back to label text).

| Tile | Current (default) | Draft A (in code) | Draft B (shorter still) |
|---|---|---|---|
| graded | Cards graded on this page (window is 10) | Cards graded (of 10) | Cards (of 10) |
| shrunk | Win % Brier · shrunk (109 fights with an official close) | Shrunk Brier · 109 fights | Model (shrunk) · 109 |
| close | Win % Brier · official close: US books plus one sharp reference book (same 109 fights) | Close Brier · same 109 | Market close · 109 |
| raw | Win % Brier · raw (97 fights; close on the same fights 0.2361; card 1 had no raw column) | Raw Brier · 97 (close 0.2361) | Model (raw) · 97, close 0.2361 |
| pdec | P(dec) Brier · model (same 111 fights) | P(dec) Brier · 111 | Model P(dec) · 111 |
| gtd | GTD Brier · market at sim time (111 fights) | Market GTD Brier · 111 | Market GTD · 111 |
| flags | Flags, real + lean (13) | Flags W-L (13) | Flags W-L |
| flagu | Flag result at listed odds, 1u each | Flag result, 1u each | Flags, units |
| veto | D-code vetoed dogs (25) | D-code vetoes W-L (25) | Vetoes W-L |
| vetou | Shadow result: what the vetoes skipped | Veto shadow result | Vetoes, units |

## For Sean
1. Keep the long labels, switch to Draft A, use Draft B, or mix them row by row.
2. In short mode the close wording moves from the tile into the note line (it stays on the page; G8 is unaffected).
3. Draft B drops the word "Brier" from the tiles, so the note line has to define it.

Not done: 390 px screenshots (the local-server render step was blocked in this session). jsdom renders only.
Cache: app.js v42 on this branch. Merge order rule stands: whichever branch merges last keeps the highest version.
