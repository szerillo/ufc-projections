# Bout integrity: install and rollback (Kirk, in the UFC Model sheet's Apps Script)

Files: `bout_integrity.gs` (new script file), `apply_hooks.py` (adds 5 one-line hooks to Code.gs), test `test_bout_integrity.js` (40/40 on loader v2.9 + stale_input_guard, mock sheet; it reproduces tonight's state).
Needs: the stale-input guard already installed (Code.gs contains `function guardMap_`). Touches no sheet cell until the next load or refresh.

## 0. Pre-check (stop if it fails)
In the sheet: Extensions > Apps Script. In the editor, press Ctrl+F (Cmd+F) in Code.gs and search `function guardMap_`. It must be found once. If not, stop and tell C1.

## 1. Back up Code.gs (on the Mac)
In the editor: open Code.gs, Cmd+A, Cmd+C. In Terminal:
```
cd "$HOME/Documents/Claude Hubs/C - UFC Markov/outputs"
pbpaste > Code_before_bout_integrity_2026-12-02.gs
shasum -a 256 Code_before_bout_integrity_2026-12-02.gs
```
Copy apply_hooks.py and bout_integrity.gs (the downloads) into the same folder.

## 2. Add the hooks (the script refuses to change anything unless each anchor is found exactly once)
```
cd "$HOME/Documents/Claude Hubs/C - UFC Markov/outputs"
python3 -I apply_hooks.py Code_before_bout_integrity_2026-12-02.gs > Code_with_bout_integrity_2026-12-02.gs && echo HOOKS-OK
diff Code_before_bout_integrity_2026-12-02.gs Code_with_bout_integrity_2026-12-02.gs | grep -c '^>'
```
Expect `HOOKS-OK` and `5`. If it prints ANCHOR NOT FOUND, stop: the installed Code.gs differs from v2.9; send C1 the backup file.
```
pbcopy < Code_with_bout_integrity_2026-12-02.gs
```
In the editor: Code.gs, Cmd+A, Cmd+V, Cmd+S.

## 3. Add the new file
Editor: Files "+" > Script > name it `bout_integrity` > Enter. In Terminal: `pbcopy < bout_integrity.gs`. In the editor: Cmd+A, Cmd+V, Cmd+S.

## 4. Verify (sheet state after Kirk's Dec 3 00:20 ET tidy)
1. Reload the sheet tab. The UFC menu now has "Run bout self-check".
2. UFC > Run bout self-check. Expected: `Bout self-check passed` (the tidy already fixed rows 7/10 and the Riley-Santos duplicate; the blank Prelims row 2 is skipped). If it FAILS, stop and send C1 the alert text.
3. UFC > Refresh prices (keep openers). Expected in the load message: `Bout integrity: formulas cleared on blank row(s) so they show blank: Prelims row 2 (<n> cells).` No `!!! Bout integrity ... failed` line, no `!!! BOUT SELF-CHECK FAILED`.
4. Readback: Prelims row 2 E:AN show blank (no 0.0%, 100.0%, #DIV/0!, #N/A); AR2 still unticked; Main Card rows 2-7 and Prelims rows 3-10 unchanged (same Bet Rec in N, same true %). Calculator row 8 (the Calculator row linked to Prelims row 2) is NOT blanked and may still show #DIV/0!: its row 2 is a loader template, so fix (d) leaves the Calculator alone.
5. UFC > Run bout self-check: `Bout self-check passed`.
Fix (d) note: Kirk asked for an IF($B="","",...) wrap. C1 used clearing instead: same blank display, but no formula text changes on the live rows (your xlsx formula diff stays clean) and the loader's template rows (Main Card row 2, Calculator row 2) are never touched. When a bout lands in a blanked row, the same load re-stamps its formulas (fix a; test T9).

## Rollback (any time)
1. Editor: on file `bout_integrity`, the three-dot menu > Delete.
2. Terminal: `pbcopy < "$HOME/Documents/Claude Hubs/C - UFC Markov/outputs/Code_before_bout_integrity_2026-12-02.gs"`; editor: Code.gs, Cmd+A, Cmd+V, Cmd+S.
3. Reload the sheet. The UFC menu no longer has "Run bout self-check".
Rollback restores the code only. Cell changes made by a refresh while it was installed (re-stamped formulas, a cleared duplicate row, moved inputs) stay; to undo those use File > Version history in the sheet.

## What the 5 hooks are (Code.gs, v2.9 anchors)
1. loadCard_, before the Main Card `writeTab_`: `var biPre = biBefore_(ss);`
2. loadCard_, after the Prelims `writeTab_`: `biAfterWrite_(ss, biPre, opt, !!snap);`
3. loadCard_, after `writeCalculator_(...)`: `biRestamp_(ss); biSelfCheck_(ss);`
4. writeTab_, first line of the empty-slot branch: a bout that is on the card in the other section is a move, so its old row is cleared (not held as "still listed on a price source").
5. onOpen: menu item "Run bout self-check".
Every load path (Load next UFC card, Refresh prices, Force refresh, Remove a cancelled bout) runs through loadCard_, so all four get the fix.

## Part 2: publish_to_site.gs b49 (same install session, after part 1)
Why: b47 exported only Main Card rows 2-6 and Prelims 2-9 (hard-coded), so a 6th main-card bout (Cutelaba vs Tuchalov, row 7) and the 9th/10th prelims (Bryczek vs Daniyalbekov, row 10) were never published, and a bout ticked on two rows went out twice.
b48: rows come from the loader's live layout (MAIN_ROWS / PRE_ROWS, Calculator offset = main-card row count); a ticked row without the Bet Rec formula in N is skipped and named; the same bout ticked on two rows makes Preview and Publish refuse with both rows named.
b49 (Dec 3): price_source is the Feed row for the bout by fighter names (either orientation, exactly one row), not by row position. The sheet keeps its load order on Refresh while the Feed is in UFC.com order, so b48 tied 10 of 14 Dec 5 fights to a neighbour's Feed row (4/14 matched) and the projections check would have held them as Line pending. Fallback rows 2-7 / 2-11 (loader defaults). No new export keys.
1. Backup: editor, file publish_to_site, Cmd+A, Cmd+C; Terminal: `pbpaste > "$HOME/Documents/Claude Hubs/C - UFC Markov/outputs/publish_to_site_b47_backup_2026-12-02.gs"`
2. Terminal: `pbcopy < publish_to_site_b49.gs`; editor: publish_to_site, Cmd+A, Cmd+V, Cmd+S.
3. Reload the sheet. Site > Preview publish (no upload): the first line shows `Script build b49-names · price row matches 14/14`, and no `NOT exported` or `No single Feed row` block.
   - Prelims AR2 still ticked on the dead Riley-Santos row: expect `REFUSED, nothing exported: the same bout is ticked on two rows.` naming Main Card row 5 and Prelims row 2. Untick Prelims AR2 (or refresh with part 1 installed, which clears that row), preview again.
   - Expect Gabriel Santos vs Luke Riley exactly once, Main Card row 5, with the sheet's current true_dog and GTD (Kirk's readback: 0.453 / 0.42).
   - Main Card row 7 and Prelims row 10 are exported once their Publish boxes are ticked and they have the Bet Rec formula (part 1 re-stamps it).
Rollback: paste the b47 backup back into publish_to_site, Cmd+S.

## Part 3: PropFeed (loader v2.10): Listed GTD/ITD from fightodds.io when BFO has no priced row
Why: BFO lists "Fight goes to decision" for some bouts with every book cell empty, so S:T stay blank. fightodds.io prices them, but its API is behind a bot check, so the loader cannot fetch it. A Mac-side extractor (Kirk) reads the rendered page in Sean's Chrome and writes a PropFeed tab; the loader reads it.
Files: propfeed.gs (new), apply_hooks_v210.py (4 anchored edits in Code.gs: propStat takes optional feed rows, the GTD line falls back to PropFeed, the Feed tab tag). Tests: test_propfeed_v210.js 16/16.
1. Backup Code.gs as in Part 1 step 1 (new file name `Code_before_v210_<date>.gs`).
2. Terminal (same folder): `python3 -I apply_hooks_v210.py Code_before_v210_<date>.gs > Code_v210.gs && echo HOOKS-OK`; expect `HOOKS-OK` (works with or without Part 1 installed). `pbcopy < Code_v210.gs`; editor Code.gs: Cmd+A, Cmd+V, Cmd+S.
3. Editor: Files "+" > Script > `propfeed`; `pbcopy < propfeed.gs`; Cmd+A, Cmd+V, Cmd+S.
4. Sheet: add a tab named exactly `PropFeed`, row 1 header: `dog | fav | prop | book | yes_odds | no_odds | fetched_at`.
5. Extractor contract (Kirk's Mac script): one row per book per bout; prop = `GTD`; yes_odds = "Fight goes the distance", no_odds = "Fight ends inside distance"; fetched_at = ISO UTC of the read. Write ONLY these book names (the loader drops anything else anyway): DraftKings, FanDuel, BetMGM, Caesars, BetRivers, HardRockBet, Fanatics, ESPNBet, Polymarket, Kalshi, Novig. Do not collect any other book. Replace the tab's rows on each run.
6. Run the extractor, then UFC > Refresh prices.
Rules in the loader: BFO first (PropFeed only fills a bout BFO does not price); rows older than 12 h ignored with a WARN; at least one bettable book quoting both sides, else blank (Bryczek-Daniyalbekov stays blank: exchange quotes only); the Feed tab's last column starts with `GTD src: fightodds.io (PropFeed);` on filled rows; the load message lists each fill.
Expected S after a fill with the Dec 2 23:43 ET quotes (loader math, bettable US books + exchanges; +-2 pts for line moves): Prelims S3 Silva-Filho 46.3%, S5 Park-Tulio 47.3%, S6 Osmanli-Andrusca 50.0%, S7 Rodrigues-Duclos 22.8%; S4/S8/S9 unchanged (BFO). These differ from the 46.5 / 48.2 / 50.3 / 26.7 in Kirk's note because those included non-US books, which the loader never uses.
Rollback: delete file `propfeed`, paste the Code.gs backup back, Cmd+S. The PropFeed tab can stay (unused).
