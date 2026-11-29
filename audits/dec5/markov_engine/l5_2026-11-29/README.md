# L5 cleanup, Dec 5 card (Nov 29 2026, read-only pulls)

Inputs:
- `bfo_rows_2026-11-29.txt` holds each fighter's BFO page rows (event slug, date, opponent, open, closing range), up to
  8 per fighter. It is 10,900 characters, the same size the browser recorded at export.
- `bfo_rows_park_full_2026-11-29.txt` holds Park's full page (/fighters/jun-yong-park-9312). The card links his stub.
- `ufcstats_bouts_2026-11-29.txt` holds the UFC/DWCS bouts from each fighter's UFCStats page. Its sha256 prefix is
  af4237e6, equal to the browser copy.

Run: `python3 -I audits/dec5/markov_engine/l5_clean.py bfo_rows_2026-11-29.txt bfo_rows_park_full_2026-11-29.txt --ufcstats ufcstats_bouts_2026-11-29.txt --event ufc-saudi-arabia-4453 --date 2026-12-05 > l5_clean_out.json`

## Result: 14 rows dropped, 13 of 28 fighters untouched

**Dropped:**

| Rule | What it caught |
|---|---|
| R1 hypothetical matchups | Adesanya x3 (vs Strickland, Du Plessis, Chimaev, all Dec 31 2025) |
| R4 non-UFC row mid-run after a win | Magomedov vs Tsarukyan (Hype FC, Dec 30 2025) |
| R2 cancelled bouts or replacements | Garry vs Neal (Aug 2023), Dulatov vs Turman (Jul 2026, never happened), Cutelaba vs Lins (Oct 2023), Brener vs Ribovics (Nov 2023; Kruschewsky replaced him), Filho vs Rocha (Apr 2026) and vs Nascimento (Aug 2024) |
| R2 duplicates | G. Santos's "Zha Yi" row; Abdullaev's "Ednilson Barros" row (a day before the DWCS bout) |
| R2 namesake | Bruno Silva's Barriault and Naurdiev rows. These are the other Bruno Silva (MW), which BFO mixes onto the same page. The hand list had missed them |

**Flags left for a hand check:**
- NONE: Osmanli, Rodrigues and Gnizditskiy.
- MISSING: BFO lacks UFCStats bouts for Osmanli (Akylbek, Sep 2026), Rodrigues (Holmes, DWCS Sep 2026), Magomedov
  (Barriault Jul 2025, Oleksiejczuk Aug 2024), Spivac (Tybura Aug 2024, Gane Sep 2023), Tulio (Potieria Jan 2025)
  and G. Santos (Murphy Mar 2023).
- CHECK: G. Santos vs Pepe Torres (WOW FC, Mar 2024), kept. It came after a UFC loss, so it is a possible regional
  bout after a release.

**Park:** with both pages merged, his 5 newest bouts all match UFCStats.
