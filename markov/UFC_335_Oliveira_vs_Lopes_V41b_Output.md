# UFC 335: OLIVEIRA vs LOPES, V4.1b MARKOV OUTPUT
**Dec 12, 2026 | T-Mobile Arena, Las Vegas | V4.1b + §1d | 100K sims | market-blind | dual shrunk/RAW archived | seed PYTHONHASHSEED=0**
11 bouts per UFC.com (checked Mon Dec 7 2026). Fight 1 = main event (5R LW, BMF), fight 2 = co-main (HW, 3R: UFC.com lists it as a Heavyweight Bout with no title), fights 6-7 = prelims, fights 8-11 = early prelims. Every bout name lists the BFO underdog first (A = dog), using the 4-book US median (FanDuel, Caesars, BetRivers, Unibet) scraped Mon Dec 7 ~12:20 ET; closest to a pick'em: Lopes +123 / Oliveira -154. Data: 7 real Oddsbreaker matchups (event tab), 5 real sides from the Any UFC Matchup tab (Pinas, Junior Tafa, Wellmaker, Yannis, Rojas) and SYN on 3 DWCS-only fighters (Ewert, Pasley, Conceicao). §1d active on 8 fighters. D-code active on 3 dogs. Props posted at US books for the main event only. Run is reproducible: two seeded runs byte-identical, sha256 in the run log.

**Card and data checks (verified on UFCStats and Sherdog):**
- UFC.com and the fight list Kirk sent match bout for bout (names, order, weight classes). UFCStats (event fa2fca260beeb9c0) and BFO also list King Green vs Jared Gordon and Angela Hill vs Shanelle Dyer; neither is on UFC.com, so neither was simmed.
- BFO split the card across two event IDs (ufc-335-4394 for the top four main-card bouts, ufc-335-4393 for the rest). Book columns verified from the header row.
- Name traps: Charles Oliveira (UFCStats 07225ba28ae309b6, Sherdog 30300 'do Bronxs') vs Charles Johnson (UFCStats 814e5233e2acf2ee, Sherdog 254715). Chris Padilla (Sherdog 124527), Chris Gutierrez (59736), Chris Ewert (Sherdog 'Christopher Ewert' 419404). Roque Conceicao = Sherdog 'Roque Conceicao Moreira Junior' (239909); 12-3 and both DWCS bouts match UFCStats. Junior Tafa, not Justin Tafa, on Oddsbreaker. Diego Lopes = Sherdog 112531, not Diego Lopes de Araujo.
- Weight class: UFC.com lists the main event at lightweight. Lopes built his UFC run at featherweight (plus a short-notice 165 lb catchweight with Ige, Jun 2024), so his rates come from featherweight bouts; the engine regresses them toward LW division means.
- Off a KO loss (off_ko_loss TRUE): Pereira (Gane R2, Jun 2026), Tafa (Baraniewski R1, Jun 2026), Wellmaker (Tanzilovi R2, Oct 2026), Rojas (Hasan R2, Aug 2026, his UFC debut). FALSE for Hooper (sub win over Ramirez Jul 2026 after two KO losses) and Ewert (two MFL wins after an LFA TKO loss).
- BFO history corrected against UFCStats: Charles Johnson's 'Eduardo Henrique, Aug 16 2026' row is a phantom (his Aug 15 2026 bout was a R3 sub win over Jose Ochoa, 'Chapolin' on UFCStats); Ewing's Billy Brand and Santos Verdinez rows are regional bouts (A1 Combat Nov 2025, LFA 200); Pereira's Jon Jones and Tom Aspinall rows are future-event props.
- Ewert fought three times after his DWCS loss (LFA 228 R1 TKO loss Mar 2026, MFL 4 and MFL 5 TKO wins); UFCStats shows only the DWCS bout. Ewing fought on A1 Combat on Nov 7 2025, eight days before his UFC debut.
- UFCStats logs Lopes's 2021 DWCS decision loss to Brito with time 0:12; counted as 15:00.
- Records reconcile between UFCStats and Sherdog for all 22 fighters.

**UFC debutants:** Chris Ewert, Quentin Pasley and Roque Conceicao are UFC debuts proper (no UFC bouts; DWCS only, all with UFCStats data). No true debutant without UFCStats data. Ewert is the only debut underdog (D-coded). Nilson Rojas has 1 UFC bout; Ewing and Montague have 2; Haddon and Yannis 3.

## SHEET INPUT TABLE: DOG WIN % + DECISION SHARE OF EACH FIGHTER'S WINS

| Fight | Underdog | Dog Win % (shrunk) | Dog Win % (raw sim) | Dog DEC% of wins | Fav DEC% of wins | K code | Flags |
|---|---|---|---|---|---|---|---|
| 1 | Lopes (+123) | 54.5% | 54.9% | 4% | Oliveira 58% |  | ML lean (Lopes); 5R main event |
| 2 | Pereira (+163) | 42.8% | 39.3% | 39% | Pavlovich 9% |  | HW; no flag (+6.5 shrunk) |
| 3 | C. Johnson (+183) | 52.5% | 52.8% | 66% | Moreno 57% |  | ML lean (Johnson) |
| 4 | Ewert (+525) [SYN, D-FLAG] | 38.6% | 12.0% | 15% | Pinas 41% | D | vetoed (D-code) + artifact; Pinas 80%+ rule (sheet); Pinas P(KD) clamped |
| 5 | Phillips (+215) | 38.2% | 28.6% | 41% | Ewing 80% |  | artifact (shrunk only) |
| 6 | Hooper (+184) | 37.8% | 30.3% | 31% | Padilla 54% |  |  |
| 7 | Gutierrez (+250) | 31.9% | 17.0% | 26% | Haddon 75% |  | Haddon side raw only (+10.1) |
| 8 | Tafa (+268) | 44.1% | 30.4% | 12% | Pasley 34% |  | artifact (shrunk only); Pasley SYN, debut proper |
| 9 | Cavalcanti (+124) | 56.8% | 67.0% | 90% | Montague 76% |  | ML lean (Cavalcanti) |
| 10 | Yannis (+150) [D-FLAG] | 53.2% | 60.5% | 47% | Wellmaker 13% | D | vetoed (D-code) |
| 11 | Rojas (+180) [D-FLAG] | 51.4% | 54.6% | 37% | Conceicao 28% | D | vetoed (D-code) + artifact; Conceicao SYN, debut proper |

Per-side method table (shrunk win % split into DEC / KO / SUB; each side's three add to its win %, the pair adds to 100):

| Fight | Dog | Dog win % | Dog DEC | Dog KO | Dog SUB | Fav | Fav win % | Fav DEC | Fav KO | Fav SUB | K code |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Diego Lopes | 54.5 | 2.0 | 41.1 | 11.4 | Charles Oliveira | 45.5 | 26.3 | 10.9 | 8.3 |  |
| 2 | Alex Pereira | 42.8 | 16.7 | 21.1 | 5.0 | Sergei Pavlovich | 57.2 | 4.9 | 52.0 | 0.3 |  |
| 3 | Charles Johnson | 52.5 | 34.5 | 15.7 | 2.3 | Brandon Moreno | 47.5 | 27.3 | 15.5 | 4.7 |  |
| 4 | Chris Ewert | 38.6 | 5.7 | 24.8 | 8.1 | Damian Pinas | 61.4 | 25.0 | 34.9 | 1.5 | D |
| 5 | Kyler Phillips | 38.2 | 15.7 | 16.4 | 6.1 | Ethyn Ewing | 61.8 | 49.6 | 11.7 | 0.5 |  |
| 6 | Chase Hooper | 37.8 | 11.6 | 9.6 | 16.6 | Chris Padilla | 62.2 | 33.5 | 28.0 | 0.7 |  |
| 7 | Chris Gutierrez | 31.9 | 8.3 | 23.0 | 0.6 | Cody Haddon | 68.1 | 51.4 | 13.7 | 3.0 |  |
| 8 | Junior Tafa | 44.1 | 5.3 | 37.6 | 1.2 | Quentin Pasley | 55.9 | 18.9 | 33.0 | 4.0 |  |
| 9 | Jacqueline Cavalcanti | 56.8 | 51.4 | 4.4 | 1.0 | Michelle Montague | 43.2 | 33.0 | 4.2 | 6.0 |  |
| 10 | John Yannis | 53.2 | 24.8 | 25.2 | 3.2 | Malcolm Wellmaker | 46.8 | 5.9 | 38.6 | 2.3 | D |
| 11 | Nilson Rojas | 51.4 | 18.9 | 32.3 | 0.2 | Roque Conceicao | 48.6 | 13.7 | 25.9 | 9.0 | D |

Sheet mapping: Calculator J = dog win % (shrunk) / 100; AP = dog DEC% of wins, AQ = fav DEC% of wins (card 11 convention, frozen sheet_inputs header). The P(win by DEC) columns are in sheet_inputs.csv if the sheet wants the absolute shares instead (see open questions).

**D-code vetoes:** Ewert +525 (0 UFC bouts (1 DWCS loss, Aug 2025); last non-DWCS bout MFL 5 (Aug 2026, Mexico, minor; LFA 228 TKO loss before that)); Yannis +150 (3 UFC bouts; last pre-UFC bout Fury FC 104 (May 2025, minor)); Rojas +180 (1 UFC bout (R2 KO loss); last pre-UFC bout Inka 59 (Jul 2026, Peru, minor)). Veto only; never a reason to bet the other side.

## 1. P(DECISION) + ROUND DISTRIBUTION

| Fight | P(dec) | Mkt GTD (devig) | Gap | R1 | R2 | R3 | R4 | R5 | ExpMin |
|---|---|---|---|---|---|---|---|---|---|
| Lopes-Oliveira (LW 5R) | 28.4 | 28.6 | -0.2 | 27.4 | 20.6 | 12.4 | 6.4 | 4.8 | 13.0 |
| Pereira-Pavlovich (HW) | 21.6 | - | - | 47.0 | 22.3 | 9.1 |  |  | 7.0 |
| C. Johnson-Moreno | 61.7 | - | - | 17.9 | 13.2 | 7.2 |  |  | 11.6 |
| Ewert-Pinas | 30.7 | - | - | 38.8 | 21.0 | 9.5 |  |  | 8.2 |
| Phillips-Ewing | 65.3 | - | - | 16.1 | 12.0 | 6.6 |  |  | 11.9 |
| Hooper-Padilla | 45.2 | - | - | 27.8 | 18.1 | 9.0 |  |  | 9.9 |
| Gutierrez-Haddon | 59.7 | - | - | 19.1 | 13.7 | 7.5 |  |  | 11.4 |
| Tafa-Pasley | 24.3 | - | - | 43.8 | 22.5 | 9.3 |  |  | 7.4 |
| Cavalcanti-Montague (WBW) | 84.4 | - | - | 6.9 | 5.5 | 3.2 |  |  | 13.6 |
| Yannis-Wellmaker | 30.7 | - | - | 38.3 | 21.4 | 9.6 |  |  | 8.2 |
| Rojas-Conceicao | 32.7 | - | - | 36.9 | 20.9 | 9.5 |  |  | 8.5 |

**5R rule check (one 5R bout):** Lopes-Oliveira GTD +230 / ITD -310 (4-book median) de-vigs to GTD 28.6%, under the 40% bar, so the standing 5R GTD bet does not fire. Model P(dec) 28.4% agrees with the market (gap -0.2). O4.5 not posted; model O4.5 equivalent (P(dec) + R5 finish) 33.2%. O2.5 -104 / U2.5 -116 de-vigs to over 48.7% vs model 45.5% (-3.2).

**Duration flags (8+ points, with mechanism):** none. Only the main event has a duration market, and the model matches it. Model extremes for reference: Cavalcanti-Montague P(dec) 84.4% (two low-finish women, Montague 0 KO wins), Pereira-Pavlovich 21.6% (HW, both KO grids high, Pereira 39.4 and off a KO loss), Tafa-Pasley 24.3%.

**HW GTD lean (paused, display only):** Pereira-Pavlovich model P(dec) 21.6%; no HW market posted.

## 2-7. KEY PROPS
- (fight 1) Main event (5R): only bout with props posted. GTD +230 / ITD -310 de-vig GTD 28.6% vs model 28.4% (gap -0.2): no duration flag. 5R GTD rule does not fire (listed GTD under 40%). O2.5 -104 / U2.5 -116 de-vig over 48.7% vs model 45.5%. O4.5 not posted.
- (fight 1) SS 5R: Oliveira 51.2 mean / 45.8 median and Lopes 44.5 / 39.1 over 13.0 expected minutes. Mean-set lines: lean the under. Lopes P(KD) 34%; Oliveira 1.59 projected TDs (80/47/21).
- (fight 2) Heavyweight, 3R: P(dec) 21.6%, ends in R1 47.0%. Pavlovich finishes 52.3% (KO 52.0). Pereira is off a R2 KO loss to Gane and 39.4, so the KO grid on him reads 2.79 (age and off-KO multipliers stack above the 2.50 base clamp). HW GTD lean is paused (display only); no HW props posted.
- (fight 2) Violence fights (method props, not totals): Pereira-Pavlovich ends in R1 47.0%; Tafa-Pasley 43.8%; Ewert-Pinas 38.8%; Yannis-Wellmaker 38.3%; Rojas-Conceicao 36.9%.
- (fight 4) Pinas P(KD) 40% clamped (5 KDs in 10.2 UFC-side minutes): treat it and the fav -3.5 (44.4%) as artifacts. Ewert SYN (DWCS only). Both TD projections 0.00 (no UFC TD data).
- (fight 5) Phillips TD 0.00 is an artifact: Ewing's 100% TDD is 11 of 11 over 27 UFC minutes, which zeroes Phillips's 2.82 TD/15. Ewing 0.83 TDs (57/20/5).
- (fight 6) Hooper-Padilla: no flag (Hooper +4.5 shrunk, Padilla +3.1 raw). Hooper's 16.6% sub share vs Padilla's 28.0% KO share; Hooper has been KO'd twice in his last three (Gibson Jr. Mar 2026, Hernandez Aug 2025) and Padilla has 27% P(KD). Padilla 0.82 TDs (56/20/5), Hooper 0.70 (50/16/3).
- (fight 7) Haddon 1.85 TDs (84/55/28) and SS 65.4 mean rest on 22 UFC minutes (8.84 SLpM, 2.96 TD/15). Gutierrez 0.10 TDs is real (0.30 TD/15).
- (fight 8) Tafa-Pasley ends in R1 43.8%; Pasley SYN (one 4.7-minute DWCS KO), so his SS 32.3 and TD 1.11 are thin. Tafa 0.00 TDs is real (no UFC takedowns).
- (fight 9) Cavalcanti-Montague P(dec) 84.4% (highest on the card); Montague 1.19 TDs (70/34/12). Cavalcanti 0.00 TDs is real. SS: Cavalcanti 53.0 / 47.6, Montague 39.2 / 33.8.
- (fight 10) Yannis-Wellmaker: both TD projections 0.00 (neither has a UFC takedown); KO grids 2.42 and 2.73; R1 38.3%.
- (fight 11) Rojas-Conceicao: Conceicao SYN (DWCS only); his 7.74 KD absorbed per 15 is a 5.8-minute sample. Both TD projections 0.00 (no UFC TD data).
- **Spread dog re-skins (dog +3.5 = 1 minus fav -3.5):** Cavalcanti +3.5 86.9%, Phillips +3.5 81.1%, Lopes +3.5 78.3%, C. Johnson +3.5 75.8%, Gutierrez +3.5 75.2%.

## 8. ML (weight 0.15; 8+ points + mechanism; sheet rules v4.7)
**Mechanism-backed:**
- **Diego Lopes +123 (model 54.5 / 54.9 vs market 42.5, +11.9) [lean].**
  - Mechanism: Oliveira is 37.2 and has been stopped in 9 of his 11 UFC losses (5 KO/TKO, 4 sub), including the R1 KO by Topuria in Jun 2025, with 6 knockdowns absorbed in 295 UFC minutes; Lopes has 6 knockdowns in 132 UFC-side minutes (0.68/15), has never been dropped in the UFC and has 5 of 7 UFC-side wins by stoppage, so the KO grid on Oliveira reads 2.35 (age multiplier included) and the sim gives Lopes 52.5% by stoppage (KO 41.1).
  - Counter: Lopes built his UFC run at featherweight (one short-notice 165 lb catchweight) and this bout is at lightweight; Oliveira has 21 UFC finishes with 2.6 sub attempts per 15 and is on a W2 (Gamrot sub, Holloway five-round decision Mar 2026); both of Lopes's UFC losses are five-round decisions to Volkanovski.
- **Charles Johnson +183 (model 52.5 / 52.8 vs market 33.5, +19.0) [lean].**
  - Mechanism: Johnson out-lands Moreno at distance (5.7 vs 4.7 sig/min on Oddsbreaker, 4.60 vs 3.86 career on UFCStats) and has stopped 87 of 130 takedown attempts (67% TDD); with P(dec) 61.7% the round scoring decides it, and Moreno is 2-2 in his last four with a R2 KO loss to Taira (Dec 2025).
  - Counter: Volume and scoring mechanism, not durability (KO grids 1.15 / 1.11 are level). Moreno is a former champion with 59% striking defense and a 1.39 TD/15 wrestling layer; Johnson is 35.9 and 9-7 in the UFC. Market -235 on Moreno.
- **Jacqueline Cavalcanti +124 (model 56.8 / 67.0 vs market 42.3, +14.5) [lean].**
  - Mechanism: Montague has 7 distance minutes in the UFC and absorbs 9.2 sig/min there (Oddsbreaker; 41% striking defense on UFCStats), while Cavalcanti lands 6.0 at distance (+2.7 differential), has stopped 18 of 21 takedowns and has never been finished; with P(dec) 84.4% the bout is decided on the cards and the engine projects Montague only 1.19 takedowns (70/34/12).
  - Counter: Montague is 8-0 with 6 rear-naked chokes and 93% control once she gets there, but has only 30 UFC minutes (confidence 40%); Cavalcanti is off a decision loss to Vieira and has 0 UFC takedowns. The structural women's-favorite lean points to Montague.

**Artifacts and vetoes (do not use):**
- John Yannis +150 (53.2 / 60.5 vs 38.1): VETOED, D-code. Wellmaker is off a R2 KO loss to Tanzilovi (Oct 2026) on an L3 and has been stopped in 2 of 3 UFC-side losses; Yannis has 1 knockdown in 21 UFC minutes and the KO grid on Wellmaker reads 2.42; confidence sits at the 30% floor (Yannis 21 UFC minutes). D-code (3 UFC bouts, last pre-UFC bout Fury FC 104). Wellmaker has 4 knockdowns in 39 UFC-side minutes (1.54/15) and the KO grid on Yannis reads 2.73; Yannis was submitted by Bashi in R1.
- Nilson Rojas +180 (51.4 / 54.6 vs 33.9): VETOED, D-code. Conceicao absorbed 3 knockdowns in 5.8 DWCS minutes (7.74/15) and was R1 TKO'd by Rodriguez in Oct 2025; Rojas has 7 UFC minutes. Both samples are tiny, so confidence sits at the 30% floor. D-code (1 UFC bout, last pre-UFC bout Inka 59) and an artifact: Rojas is off a R2 KO loss in his UFC debut (Aug 2026) and Conceicao has 10 finishes in 11 pre-UFC wins plus a DWCS triangle win (Oct 2026).
- Chris Ewert +525 (38.6 / 12.0 vs 15.1): VETOED, D-code. Shrunk column only (raw 12.0 says the other way): Pinas has 10.2 UFC-side minutes with 5 knockdowns (7.32/15, P(KD) 40% clamped) and Ewert 15 DWCS minutes, so confidence sits at the 30% floor and the shrunk number is the 0.50 anchor talking. D-code (0 UFC bouts, last non-DWCS bout MFL 5). Artifact as well.
- Junior Tafa +268 (44.1 / 30.4 vs 25.9): artifact. Shrunk column only (raw 30.4 is +4.5, under the bar): Pasley has one 4.7-minute DWCS bout, so confidence sits at the 30% floor and the shrunk number is the 0.50 anchor talking. Tafa is off a R1 KO loss to Baraniewski (Jun 2026) and has been stopped in 5 of 6 UFC losses.
- Kyler Phillips +215 (38.2 / 28.6 vs 30.1): artifact. Shrunk column only (raw 28.6 is -1.5 vs market): Ewing has 27 UFC minutes, so confidence is 55% and the 0.50 anchor supplies the gap. Phillips is on an L3 (three decision losses); Ewing is 2-0 in the UFC with a +3.2/min distance differential.

**Raw-column notes (not flags; col J uses shrunk):**
- Haddon raw 83.0 vs 72.9 market (+10.1; shrunk -4.8 at confidence 55%). Driver: Haddon 8.84 SLpM and 2.96 TD/15 over 22 UFC minutes vs Gutierrez's 0.30 TD/15; Gutierrez is 35.6 and off a decision loss (Oct 2025).
- Cavalcanti raw +24.7 and Lopes raw +12.4 agree with their lean flags; Johnson raw +19.3 agrees with his.
- Yannis raw +22.4 and Rojas raw +20.7: both D-vetoed, both at the 30% confidence floor.
- Pinas raw 88.0 vs 84.9 (+3.1), Padilla raw 69.7 vs 66.6 (+3.1), Pavlovich raw 60.7 vs 63.7 (-3.0): under the bar.

**Sheet rules (v4.7):** Pinas de-vigs to 84.9% (-867 / +525), so the 80%+ favorite rule fires on fight 4 in the sheet (BET Pinas, shop). The model agrees on side (shrunk 61.4 is the anchor talking; raw 88.0). Ewert is D-vetoed. No other favorite reaches 80% (next: Pasley 74.1%, Haddon 72.9%, Ewing 69.9%).

## MANUAL INPUTS (judgment calls)
- Seed: every number here comes from `PYTHONHASHSEED=0 python3 ufc_335_sim_v41b.py`; two runs byte-identical; hashes in the run log. Engine code outside the five data dicts verified identical to the V4.1b template (sha256 751015ab...).
- SYN Oddsbreaker strings (Ewert, Pasley, Conceicao: DWCS-only, not in the app) built from UFCStats per the Nov 7 / Dec 5 precedent: distance/ground 50/50 (40/60 for Pasley, UFC TD avg 3.20), control 50%, TD per 5 = TD avg / 3, sub attempts per 5 = Sub avg / 3, TDD from UFCStats, sub defense and faced fields blank. Records and minutes include DWCS bouts.
- Any UFC Matchup tab sides (Pinas, Junior Tafa, Wellmaker, Yannis, Rojas): the tab counts UFC bouts only (no DWCS) and shows no age, so ages come from UFCStats DOB at Dec 12 2026. The engine's §1d gate uses min(kd_stats ufc_fights, Oddsbreaker bouts), as designed.
- Tiny-sample KD rates kept raw, per precedent: Pinas 7.32 KD/15 (5 in 10.2 min), Conceicao 7.74 absorbed/15 (3 in 5.8 min), Rojas 2.01 absorbed/15. The K=5 regression and the KO-grid clamp absorb them; outputs labelled artifacts.
- finish_rate omitted for Ewert and Rojas (0 UFC-side wins), per the engine note. sub_att_per15 = UFCStats Sub. Avg capped at 3.0 (Conceicao 5.2 capped). sub_loss_rate = (sub losses + 1)/(losses + 4): UFC-observed for 4+ UFC-side bouts, Sherdog career for the 3-or-fewer group.
- regional_5r_2plus FALSE for all 8 §1d fighters (Yannis has one confirmed scheduled five-rounder, the Fury FC 104 R4 finish; one is not two).
- Momentum (BFO L5 and UFCStats form, same scale as prior cards): Lopes +0.01; Oliveira +0.01; Pereira -0.02; Pavlovich +0.02; Johnson 0.00; Moreno -0.01; Ewert -0.01; Pinas +0.02 (prospect +0.01); Phillips -0.03 (L3); Ewing +0.02 (prospect +0.01); Hooper -0.01; Padilla +0.02; Gutierrez -0.01; Haddon +0.02 (prospect +0.01); Tafa -0.02; Pasley +0.01 (prospect +0.01); Cavalcanti -0.01; Montague +0.01; Yannis -0.01; Wellmaker -0.03 (L3); Rojas -0.01; Conceicao +0.01. No layoff penalties applied (Gutierrez about 14 months, per convention).
- Career KO/SUB splits (career_context) from Sherdog full pro records.
- Conventions carried from card 11: DWCS counts UFC-side; D-code uses the last non-DWCS bout; sheet AP/AQ are decision share of each fighter's own wins (P(win by DEC) = shrunk win % minus that fighter's simmed finish %).

## FIGHT BY FIGHT (first early prelim to main event)
### Nilson Rojas vs Roque Conceicao (FLW, 3R)
- P(decision) 32.7%; rounds R1 36.9% / R2 20.9% / R3 9.5%; O1.5 51.6%, O2.5 37.1%
- Finishes: Rojas 32.5% (KO 32.3 / Sub 0.2), Conceicao 34.9% (KO 25.9 / Sub 9.0); ITD 63.0%
- Win split (shrunk): Rojas 51.4 = DEC 18.9 + KO 32.3 + SUB 0.2; Conceicao 48.6 = DEC 13.7 + KO 25.9 + SUB 9.0
- Decision share of own win: Rojas 37%, Conceicao 28%
- Expected minutes: 8.5
- Sig strikes: Rojas mean 42.8 / median 37.4; Conceicao mean 50.5 / median 45.1
- Takedowns: Rojas proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Conceicao proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%
- P(scores KD): Rojas 20%, Conceicao 11%
- Spreads: fav (Conceicao) -3.5 36.5%; fav -9.5 34.9%
- ML: Rojas shrunk 51.4% / raw 54.6%; market de-vig 33.9% (edge +17.5); confidence 30%; THIN SAMPLE: Nilson Rojas, Roque Conceicao

### John Yannis vs Malcolm Wellmaker (FW, 3R)
- P(decision) 30.7%; rounds R1 38.3% / R2 21.4% / R3 9.6%; O1.5 49.8%, O2.5 35.2%
- Finishes: Yannis 28.4% (KO 25.2 / Sub 3.2), Wellmaker 40.9% (KO 38.6 / Sub 2.3); ITD 60.0%
- Win split (shrunk): Yannis 53.2 = DEC 24.8 + KO 25.2 + SUB 3.2; Wellmaker 46.8 = DEC 5.9 + KO 38.6 + SUB 2.3
- Decision share of own win: Yannis 47%, Wellmaker 13%
- Expected minutes: 8.2
- Sig strikes: Yannis mean 32.7 / median 27.3; Wellmaker mean 33.8 / median 28.4
- Takedowns: Yannis proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Wellmaker proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%
- P(scores KD): Yannis 22%, Wellmaker 31%
- Spreads: fav (Wellmaker) -3.5 42.5%; fav -9.5 40.9%
- ML: Yannis shrunk 53.2% / raw 60.5%; market de-vig 38.1% (edge +15.1); confidence 30%; THIN SAMPLE: John Yannis

### Jacqueline Cavalcanti vs Michelle Montague (WBW, 3R)
- P(decision) 84.4%; rounds R1 6.9% / R2 5.5% / R3 3.2%; O1.5 90.3%, O2.5 86.0%
- Finishes: Cavalcanti 5.3% (KO 4.4 / Sub 1.0), Montague 10.3% (KO 4.2 / Sub 6.0); ITD 26.0%
- Win split (shrunk): Cavalcanti 56.8 = DEC 51.4 + KO 4.4 + SUB 1.0; Montague 43.2 = DEC 33.0 + KO 4.2 + SUB 6.0
- Decision share of own win: Cavalcanti 90%, Montague 76%
- Expected minutes: 13.6
- Sig strikes: Cavalcanti mean 53.0 / median 47.6; Montague mean 39.2 / median 33.8
- Takedowns: Cavalcanti proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Montague proj 1.19, P(>=1) 70% P(>=2) 34% P(>=3) 12%
- P(scores KD): Cavalcanti 6%, Montague 7%
- Spreads: fav (Montague) -3.5 13.1%; fav -9.5 10.3%
- ML: Cavalcanti shrunk 56.8% / raw 67.0%; market de-vig 42.3% (edge +14.5); confidence 40%

### Junior Tafa vs Quentin Pasley (LHW, 3R)
- P(decision) 24.3%; rounds R1 43.8% / R2 22.5% / R3 9.3%; O1.5 43.6%, O2.5 28.7%
- Finishes: Tafa 38.7% (KO 37.6 / Sub 1.2), Pasley 36.9% (KO 33.0 / Sub 4.0); ITD 75.0%
- Win split (shrunk): Tafa 44.1 = DEC 5.3 + KO 37.6 + SUB 1.2; Pasley 55.9 = DEC 18.9 + KO 33.0 + SUB 4.0
- Decision share of own win: Tafa 12%, Pasley 34%
- Expected minutes: 7.4
- Sig strikes: Tafa mean 24.3 / median 18.9; Pasley mean 32.3 / median 26.9
- Takedowns: Tafa proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Pasley proj 1.11, P(>=1) 67% P(>=2) 31% P(>=3) 10%
- P(scores KD): Tafa 10%, Pasley 11%
- Spreads: fav (Pasley) -3.5 39.1%; fav -9.5 36.9%
- ML: Tafa shrunk 44.1% / raw 30.4%; market de-vig 25.9% (edge +18.2); confidence 30%; THIN SAMPLE: Quentin Pasley

### Chris Gutierrez vs Cody Haddon (BW, 3R)
- P(decision) 59.7%; rounds R1 19.1% / R2 13.7% / R3 7.5%; O1.5 73.8%, O2.5 63.4%
- Finishes: Gutierrez 23.6% (KO 23.0 / Sub 0.6), Haddon 16.7% (KO 13.7 / Sub 3.0); ITD 38.0%
- Win split (shrunk): Gutierrez 31.9 = DEC 8.3 + KO 23.0 + SUB 0.6; Haddon 68.1 = DEC 51.4 + KO 13.7 + SUB 3.0
- Decision share of own win: Gutierrez 26%, Haddon 75%
- Expected minutes: 11.4
- Sig strikes: Gutierrez mean 40.5 / median 35.1; Haddon mean 65.4 / median 60.0
- Takedowns: Gutierrez proj 0.10, P(>=1) 9% P(>=2) 0% P(>=3) 0%; Haddon proj 1.85, P(>=1) 84% P(>=2) 55% P(>=3) 28%
- P(scores KD): Gutierrez 18%, Haddon 17%
- Spreads: fav (Haddon) -3.5 24.8%; fav -9.5 16.7%
- ML: Gutierrez shrunk 31.9% / raw 17.0%; market de-vig 27.1% (edge +4.8); confidence 55%; THIN SAMPLE: Cody Haddon

### Chase Hooper vs Chris Padilla (LW, 3R)
- P(decision) 45.2%; rounds R1 27.8% / R2 18.1% / R3 9.0%; O1.5 62.5%, O2.5 49.5%
- Finishes: Hooper 26.1% (KO 9.6 / Sub 16.6), Padilla 28.7% (KO 28.0 / Sub 0.7); ITD 53.0%
- Win split (shrunk): Hooper 37.8 = DEC 11.6 + KO 9.6 + SUB 16.6; Padilla 62.2 = DEC 33.5 + KO 28.0 + SUB 0.7
- Decision share of own win: Hooper 31%, Padilla 54%
- Expected minutes: 9.9
- Sig strikes: Hooper mean 45.9 / median 40.5; Padilla mean 47.7 / median 42.3
- Takedowns: Hooper proj 0.70, P(>=1) 50% P(>=2) 16% P(>=3) 3%; Padilla proj 0.82, P(>=1) 56% P(>=2) 20% P(>=3) 5%
- P(scores KD): Hooper 6%, Padilla 27%
- Spreads: fav (Padilla) -3.5 36.3%; fav -9.5 28.7%
- ML: Hooper shrunk 37.8% / raw 30.3%; market de-vig 33.4% (edge +4.5); confidence 62%

### Kyler Phillips vs Ethyn Ewing (BW, 3R)
- P(decision) 65.3%; rounds R1 16.1% / R2 12.0% / R3 6.6%; O1.5 77.7%, O2.5 68.5%
- Finishes: Phillips 22.5% (KO 16.4 / Sub 6.1), Ewing 12.2% (KO 11.7 / Sub 0.5); ITD 38.0%
- Win split (shrunk): Phillips 38.2 = DEC 15.7 + KO 16.4 + SUB 6.1; Ewing 61.8 = DEC 49.6 + KO 11.7 + SUB 0.5
- Decision share of own win: Phillips 41%, Ewing 80%
- Expected minutes: 11.9
- Sig strikes: Phillips mean 55.2 / median 49.8; Ewing mean 67.1 / median 61.7
- Takedowns: Phillips proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Ewing proj 0.83, P(>=1) 57% P(>=2) 20% P(>=3) 5%
- P(scores KD): Phillips 15%, Ewing 14%
- Spreads: fav (Ewing) -3.5 18.9%; fav -9.5 12.2%
- ML: Phillips shrunk 38.2% / raw 28.6%; market de-vig 30.1% (edge +8.1); confidence 55%; THIN SAMPLE: Ethyn Ewing

### Chris Ewert vs Damian Pinas (LHW, 3R)
- P(decision) 30.7%; rounds R1 38.8% / R2 21.0% / R3 9.5%; O1.5 49.6%, O2.5 35.1%
- Finishes: Ewert 32.9% (KO 24.8 / Sub 8.1), Pinas 36.4% (KO 34.9 / Sub 1.5); ITD 61.0%
- Win split (shrunk): Ewert 38.6 = DEC 5.7 + KO 24.8 + SUB 8.1; Pinas 61.4 = DEC 25.0 + KO 34.9 + SUB 1.5
- Decision share of own win: Ewert 15%, Pinas 41%
- Expected minutes: 8.2
- Sig strikes: Ewert mean 36.8 / median 31.4; Pinas mean 42.6 / median 37.2
- Takedowns: Ewert proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Pinas proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%
- P(scores KD): Ewert 6%, Pinas 40%
- Spreads: fav (Pinas) -3.5 44.4%; fav -9.5 36.4%
- ML: Ewert shrunk 38.6% / raw 12.0%; market de-vig 15.1% (edge +23.5); confidence 30%; THIN SAMPLE: Chris Ewert, Damian Pinas

### Charles Johnson vs Brandon Moreno (FLW, 3R)
- P(decision) 61.7%; rounds R1 17.9% / R2 13.2% / R3 7.2%; O1.5 75.2%, O2.5 65.2%
- Finishes: C. Johnson 18.1% (KO 15.7 / Sub 2.3), Moreno 20.2% (KO 15.5 / Sub 4.7); ITD 36.0%
- Win split (shrunk): C. Johnson 52.5 = DEC 34.5 + KO 15.7 + SUB 2.3; Moreno 47.5 = DEC 27.3 + KO 15.5 + SUB 4.7
- Decision share of own win: C. Johnson 66%, Moreno 57%
- Expected minutes: 11.6
- Sig strikes: C. Johnson mean 48.0 / median 42.6; Moreno mean 45.1 / median 39.7
- Takedowns: C. Johnson proj 0.28, P(>=1) 24% P(>=2) 3% P(>=3) 0%; Moreno proj 0.91, P(>=1) 60% P(>=2) 23% P(>=3) 6%
- P(scores KD): C. Johnson 18%, Moreno 15%
- Spreads: fav (Moreno) -3.5 24.2%; fav -9.5 20.2%
- ML: C. Johnson shrunk 52.5% / raw 52.8%; market de-vig 33.5% (edge +19.0); confidence 90%

### Alex Pereira vs Sergei Pavlovich (HW, 3R)
- P(decision) 21.6%; rounds R1 47.0% / R2 22.3% / R3 9.1%; O1.5 40.3%, O2.5 25.8%
- Finishes: Pereira 26.1% (KO 21.1 / Sub 5.0), Pavlovich 52.3% (KO 52.0 / Sub 0.3); ITD 70.0%
- Win split (shrunk): Pereira 42.8 = DEC 16.7 + KO 21.1 + SUB 5.0; Pavlovich 57.2 = DEC 4.9 + KO 52.0 + SUB 0.3
- Decision share of own win: Pereira 39%, Pavlovich 9%
- Expected minutes: 7.0
- Sig strikes: Pereira mean 30.2 / median 24.8; Pavlovich mean 28.9 / median 23.5
- Takedowns: Pereira proj 0.03, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Pavlovich proj 0.11, P(>=1) 10% P(>=2) 1% P(>=3) 0%
- P(scores KD): Pereira 8%, Pavlovich 17%
- Spreads: fav (Pavlovich) -3.5 53.1%; fav -9.5 52.3%
- ML: Pereira shrunk 42.8% / raw 39.3%; market de-vig 36.3% (edge +6.5); confidence 67%

### Diego Lopes vs Charles Oliveira (LW, 5R)
- P(decision) 28.4%; rounds R1 27.4% / R2 20.6% / R3 12.4% / R4 6.4% / R5 4.8%; O1.5 61.5%, O2.5 45.5%
- Finishes: Lopes 52.5% (KO 41.1 / Sub 11.4), Oliveira 19.2% (KO 10.9 / Sub 8.3); ITD 65.0%
- Win split (shrunk): Lopes 54.5 = DEC 2.0 + KO 41.1 + SUB 11.4; Oliveira 45.5 = DEC 26.3 + KO 10.9 + SUB 8.3
- Decision share of own win: Lopes 4%, Oliveira 58%
- Expected minutes: 13.0
- Sig strikes: Lopes mean 44.5 / median 39.1; Oliveira mean 51.2 / median 45.8
- Takedowns: Lopes proj 0.82, P(>=1) 56% P(>=2) 20% P(>=3) 5%; Oliveira proj 1.59, P(>=1) 80% P(>=2) 47% P(>=3) 21%
- P(scores KD): Lopes 34%, Oliveira 8%
- Spreads: fav (Oliveira) -3.5 21.7%
- ML: Lopes shrunk 54.5% / raw 54.9%; market de-vig 42.5% (edge +11.9); confidence 90%

## ARCHIVE (paste block: fight, P(A) shrunk, P(A) RAW, P(dec), exp_min, R1-R5)
```
Diego Lopes vs Charles Oliveira	54.5	54.9	28.4	13.0	27.4	20.6	12.4	6.4	4.8
Alex Pereira vs Sergei Pavlovich	42.8	39.3	21.6	7.0	47.0	22.3	9.1	0.0	0.0
Charles Johnson vs Brandon Moreno	52.5	52.8	61.7	11.6	17.9	13.2	7.2	0.0	0.0
Chris Ewert vs Damian Pinas	38.6	12.0	30.7	8.2	38.8	21.0	9.5	0.0	0.0
Kyler Phillips vs Ethyn Ewing	38.2	28.6	65.3	11.9	16.1	12.0	6.6	0.0	0.0
Chase Hooper vs Chris Padilla	37.8	30.3	45.2	9.9	27.8	18.1	9.0	0.0	0.0
Chris Gutierrez vs Cody Haddon	31.9	17.0	59.7	11.4	19.1	13.7	7.5	0.0	0.0
Junior Tafa vs Quentin Pasley	44.1	30.4	24.3	7.4	43.8	22.5	9.3	0.0	0.0
Jacqueline Cavalcanti vs Michelle Montague	56.8	67.0	84.4	13.6	6.9	5.5	3.2	0.0	0.0
John Yannis vs Malcolm Wellmaker	53.2	60.5	30.7	8.2	38.3	21.4	9.6	0.0	0.0
Nilson Rojas vs Roque Conceicao	51.4	54.6	32.7	8.5	36.9	20.9	9.5	0.0	0.0
```

## Open questions for Kirk
- K code scope. Your brief defines D as 'UFC debut dog'; the standing D rule (Sep 24) is wider: dog + 3 or fewer UFC bouts + last pre-UFC bout minor. I took the conservative option and coded all three dogs the standing rule catches: Ewert (debut proper), Yannis (3 UFC bouts) and Rojas (1 UFC bout). If D is meant for debut dogs only, drop D on Yannis and Rojas; their ML flags would then go from vetoed to lean (Yannis) and artifact (Rojas).
- Co-main rounds: UFC.com lists Pereira vs Pavlovich as a Heavyweight Bout with no title tag, so it was simmed at 3 rounds. If it is announced as five rounds, only bout 2 needs a rerun (each fight seeds on its own name).
- AP/AQ: your brief says 'AP = dog DEC, AQ = fav DEC'. I kept the card 11 convention (decision share of each fighter's own wins, e.g. Lopes 4%, Oliveira 58%) and the frozen 18-column sheet_inputs header, which also carries the absolute P(win by DEC) columns. Tell C1 which one the sheet should take if the brief meant the absolute shares.
- K code column: kept in this MD's tables (Kirk check) but not added to sheet_inputs.csv, whose frozen 18-column header has no K column; D codes are in its note column, as on card 11.
- Props: main event only on Mon. The duration table, the O4.5 check and any other duration flags need a props re-scrape later in the week. No engine rerun needed (market-blind).
- grading_window_index set to 12 (card 11 was Dec 5). Change it if C1 wants a different label.

*Card 12. A = BFO underdog on every row. Files: ufc_335_sim_v41b.py + ufc_335_* data files; run with PYTHONHASHSEED=0.*
