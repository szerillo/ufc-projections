# UFC FIGHT NIGHT: ADESANYA vs MAGOMEDOV, V4.1b MARKOV OUTPUT
**Dec 5, 2026 | Riyadh (UFC Saudi Arabia) | V4.1b + §1d | 100K sims | market-blind | dual shrunk/RAW archived | seed PYTHONHASHSEED=0**
14 bouts per UFC.com (checked Mon Nov 30 10:30 ET). Fight 1 = main event (5R MW), fight 2 = co-main (5R WW), fight 14 = last prelim. Every bout name lists the BFO underdog first (A = dog), using the 4-book US median (FanDuel, Caesars, BetRivers, Unibet) scraped Mon Nov 30 ~10:45 ET; no near pick'em flipped (closest: Brener +109 / Rebecki -134). Data: 10 real Oddsbreaker matchups plus SYN on 4 bouts (both sides): Spivac-Pinto, Mairon Santos-Abdullaev, Gnizditskiy-Satybaldiev, Rodrigues-Duclos. §1d active on 14 fighters. D-code active on 5 dogs. No props posted at US books yet, so the duration columns have no market. Run is reproducible: two seeded runs byte-identical, sha256 in the run log.

**Card and data checks (verified on UFCStats and Sherdog):**
- UFCStats event page lists Anvarbek Daniyalbekov vs Robert Bryczek (MW) and not Spivac vs Pinto. Simmed per UFC.com and BFO: Spivac vs Pinto in (UFCStats fighter pages pulled directly), Daniyalbekov vs Bryczek out.
- Fight 7 Gabriel Santos vs Luke Riley is on the UFC.com main card; Sean's sheet carries it as the first prelim row (6-bout main-card cap). Kept; numbering here follows UFC.com.
- Bruno Silva (fight 8) is the flyweight: UFCStats 294aa73dbf37d281 (5'4", DOB Mar 1990), Sherdog 118601. BFO's Bruno Silva page merges him with the MW Bruno Silva (a Barriault row); that row was dropped from the L5 history.
- Shara Magomedov = Sharabutdin Magomedov (Sherdog 309711). Official-list spellings used: JunYong Park (BFO "Junyong Park" one-row stub; Sherdog Jun Yong Park) and Matthieu Duclos (Sherdog Matthieu Letho Duclos). The sim file keeps its original fight keys for these two bouts (keys set the seeds), so engine stdout shows the Sherdog spellings. Mahammadali Osmanli = Sherdog "Mehemmedali Osmanli" (390629). Mairon Santos (Alves) and Mateusz Rebecki matched without issue.
- Off a KO loss (off_ko_loss TRUE): Adesanya (Pyfer R2, Mar 2026; L4 overall) and Cutelaba (Stirling R2, Jun 2026). FALSE for Bruno Silva (last bout a sub loss to Chairez), Tulio (decision loss to Kopylov), Osmanli (DQ loss).
- Dulatov vs Turman (Jul 2026, -1667) on BFO is a phantom (not on UFCStats or Sherdog; same phantom flagged on the Nov 7 card). Dulatov's last bout is Fugitt, Jul 2025 (about 16-month layoff; no layoff penalty applied, per convention).
- Gabriel Santos last fought Feb 2025 (about 22-month layoff); no layoff penalty applied.
- Records differ slightly between UFCStats and Sherdog for a few regional bouts (Mairon Santos 18-1 vs 17-1, Tuchalov 7-0 vs 6-0, Gnizditskiy 5-0 vs 7-0, Osmanli 13-2 vs 11-2). The CSV uses UFCStats records; §1d priors use Sherdog bout lists.

**UFC debutants:** Ivan Gnizditskiy (true UFC debut: no UFC or DWCS bouts, no UFCStats data), Modestino Rodrigues (UFC debut proper off a Sep 2026 DWCS KO), Akbar Abdullaev (UFC debut proper off a Sep 2026 DWCS KO). Amosov is not a debutant (2 UFC bouts).

## SHEET INPUT TABLE: DOG WIN % + DECISION SHARE OF EACH FIGHTER'S WINS

| Fight | Underdog | Dog Win % (shrunk) | Dog Win % (raw sim) | Dog DEC% of wins | Fav DEC% of wins | K code | Flags |
|---|---|---|---|---|---|---|---|
| 1 | Magomedov (+132) | 71.0% | 73.3% | 77% | Adesanya 4% |  | ML lean (Magomedov) |
| 2 | Amosov (+142) | 55.2% | 59.5% | 66% | Garry 53% |  | ML lean (Amosov); D-rule question open |
| 3 | Chokheli (+142) [D-FLAG] | 49.8% | 49.5% | 41% | Dulatov 30% | D | vetoed (D-code) + artifact; THIN both |
| 4 | Spivac (+255) [SYN] | 33.8% | 22.5% | 35% | Pinto 62% |  | SYN both; Pinto TD capped |
| 5 | M. Santos (+230) [SYN] | 40.4% | 18.1% | 21% | Abdullaev 60% |  | artifact (shrunk only; Abdullaev side raw +10.6); SYN both |
| 6 | Cutelaba (+138) | 39.6% | 31.2% | 43% | Tuchalov 46% |  | Tuchalov side raw only (+8.6) |
| 7 | G. Santos (+116) | 50.9% | 53.1% | 52% | Riley 39% |  | UFC.com main card, sheet first prelim row; Riley P(KD) clamped |
| 8 | B. Silva (+118) | 50.8% | 51.3% | 45% | Filho 14% |  |  |
| 9 | Gnizditskiy (+107) [SYN, D-FLAG] | 53.3% | 61.0% | 53% | Satybaldiev 9% | D | vetoed (D-code); Gnizditskiy true debut; SYN both |
| 10 | Park (+141) | 51.4% | 52.2% | 42% | Tulio 57% |  | ML lean (Park) |
| 11 | Osmanli (+114) [D-FLAG] | 42.5% | 25.1% | 31% | Andrusca 74% | D | vetoed (D-code); Andrusca side raw only (+19.3) |
| 12 | Rodrigues (+116) [SYN, D-FLAG] | 57.1% | 73.8% | 29% | Duclos 7% | D | vetoed (D-code) + artifact; SYN both |
| 13 | Sosa (+143) [D-FLAG] | 40.7% | 19.1% | 46% | Hussein 58% | D | vetoed (D-code); Hussein side raw only (+19.9) |
| 14 | Brener (+109) | 30.9% | 19.0% | 24% | Rebecki 48% |  | ML lean (Rebecki, fav side) |

**D-code vetoes:** Chokheli +142 (1 UFC bout; last pre-UFC bout Phoenix FC 4 (May 2025, minor; Bellator 2021-24 before that)), Gnizditskiy +107 (0 UFC bouts (true debut); last pre-UFC bout Chingi-Tura Martial Arts Festival (Mar 2026, minor)), Osmanli +114 (1 UFC bout (DQ loss); last pre-UFC bout UAE Warriors 65 (Nov 2025, minor)), Rodrigues +116 (0 UFC bouts (1 DWCS); last non-DWCS bout BCC 1 Brazilian Cage Championship (Jun 2025, minor)), Sosa +143 (1 UFC bout (+1 DWCS); last pre-UFC bout WOW 20 Madrid (Jun 2025, minor)). Veto only; never a reason to bet the other side.

**Amosov (open question for Sean, not coded):** dog (+142), 2 UFC bouts, last pre-UFC bout CFFC 140 (Mar 2025, minor by the letter; Bellator champion before that). The D rule as written would fire. Left uncoded per Kirk. Chokheli has the same shape (ex-Bellator, last pre-UFC bout Phoenix FC 4) and IS coded D per the rule as written; if Sean exempts Amosov on Bellator grounds, Chokheli should get the same ruling.

## 1. P(DECISION) + ROUND DISTRIBUTION

| Fight | P(dec) | Mkt GTD (devig) | Gap | R1 | R2 | R3 | R4 | R5 | ExpMin |
|---|---|---|---|---|---|---|---|---|---|
| Magomedov-Adesanya (MW 5R) | 55.6 | - | - | 13.9 | 12.6 | 8.6 | 5.1 | 4.2 | 18.1 |
| Amosov-Garry (WW 5R) | 60.3 | - | - | 12.1 | 11.0 | 8.0 | 4.7 | 4.0 | 18.9 |
| Chokheli-Dulatov | 35.5 | - | - | 34.8 | 20.3 | 9.4 |  |  | 8.8 |
| Spivac-Pinto | 53.0 | - | - | 23.0 | 15.8 | 8.2 |  |  | 10.7 |
| M. Santos-Abdullaev | 43.9 | - | - | 28.6 | 18.4 | 9.1 |  |  | 9.8 |
| Cutelaba-Tuchalov | 44.8 | - | - | 28.2 | 18.0 | 9.0 |  |  | 9.8 |
| G. Santos-Riley | 45.7 | - | - | 27.7 | 17.7 | 8.9 |  |  | 9.9 |
| B. Silva-Filho | 29.7 | - | - | 39.4 | 21.5 | 9.4 |  |  | 8.1 |
| Gnizditskiy-Satybaldiev | 32.5 | - | - | 36.9 | 21.0 | 9.6 |  |  | 8.5 |
| Park-Tulio | 49.3 | - | - | 25.4 | 16.7 | 8.7 |  |  | 10.3 |
| Osmanli-Andrusca | 56.0 | - | - | 21.5 | 14.8 | 7.8 |  |  | 11.0 |
| Rodrigues-Duclos | 19.8 | - | - | 48.8 | 22.6 | 8.9 |  |  | 6.8 |
| Sosa-Hussein | 53.3 | - | - | 23.0 | 15.5 | 8.2 |  |  | 10.7 |
| Brener-Rebecki | 40.7 | - | - | 30.6 | 19.3 | 9.3 |  |  | 9.4 |

**5R rule check (two 5R bouts):** not possible yet. No GTD or O4.5 market posted for Magomedov-Adesanya or Amosov-Garry at US-regulated books (Mon Nov 30). Model P(dec) 55.6% and 60.3%; O4.5 equivalent (P(dec) + R5 finish) 59.8% and 64.3%. Re-check when props post: the standing 5R GTD bet fires only if listed GTD is 40%+.

**Duration flags (8+ points, with mechanism):** none possible (no market). Model extremes for reference: Rodrigues-Duclos P(dec) 19.8% (artifact-heavy, 15-second DWCS sample), Bruno Silva-Filho 29.7% (both KO grids near 3.0), Amosov-Garry 60.3% (highest, 5R).

## 2-7. KEY PROPS
- **TD props** (85/57/30 marks a capped output; read as "high", not exact):
  - Yaroslav Amosov 10.15 proj (85/57/30, capped)
  - Ian Machado Garry 2.52 proj (85/57/30, capped)
  - Islam Dulatov 3.23 proj (85/57/30, capped)
  - Mario Pinto 3.77 proj (85/57/30, capped)
  - Magomed Tuchalov 3.15 proj (85/57/30, capped)
  - Gabriel Santos 3.96 proj (85/57/30, capped)
  - Bruno Silva 1.31 proj (73/38/15)
  - Ivan Gnizditskiy 1.25 proj (71/36/13)
  - JunYong Park 2.90 proj (85/57/30, capped)
  - Pavel Andrusca 3.66 proj (85/57/30, capped)
  - Hecher Sosa 1.21 proj (70/34/12)
  - Mateusz Rebecki 1.39 proj (75/40/16)
- **Zero or near-zero TD projections that are artifacts:** Spivac 0.00 (Pinto 100% TDD, small sample), Chokheli 0.00 and Mairon Santos/Abdullaev 0.00 (no UFC TD data), Rodrigues/Duclos 0.00 (no TD data). Magomedov 0.00 and Adesanya 0.04 are real (near-zero career TD rates).
- **P(KD) clamped at 40%:** Chokheli and Dulatov (fight 3), Abdullaev (5), Riley (7), Rodrigues (12). Treat as "high" and the spreads built on them as artifacts. Unclamped highs: Garry 31% (5R), Bruno Silva and Filho 31%, Rebecki 28%, Hussein 27%, Adesanya 25%.
- **Violence fights** (method props, not totals): Rodrigues-Duclos ends in R1 48.8% (artifact-heavy); Silva-Filho 39.4%; Gnizditskiy-Satybaldiev 36.9%; Chokheli-Dulatov 34.8%.
- **SS (5R):** Magomedov 79.3 mean / 73.9 median and Adesanya 69.2 / 63.8 over 18.1 expected minutes; Garry 53.6 / 48.2 and Amosov 49.5 / 44.1 over 18.9. Mean-set lines: lean the under.
- **SS artifacts (skip):** Chokheli 87.5, Rodrigues 129.2, Abdullaev 57.1 vs Mairon Santos 16.2, Duclos 13.3 (sub-minute UFC samples).
- **Spread dog re-skins (dog +3.5 = 1 minus fav -3.5):** Osmanli +3.5 80.0% (D-code dog), Park +3.5 76.1%, Amosov +3.5 72.9%, Magomedov +3.5 71.9%, Spivac +3.5 70.1%.

## 8. ML (weight 0.15; 8+ points + mechanism; sheet rules v4.7)
**Mechanism-backed:**
- **Shara Magomedov +132 (model 71.0 / 73.3 vs market 40.9, +30.1) [lean].**
  - Mechanism: Adesanya is on an L4 with three stoppage losses in his last four (Pyfer R2 KO Mar 2026, Imavov R2 KO, Du Plessis R4 sub) at 37.4, while Magomedov lands 5.55 sig/min at 62% (Oddsbreaker distance differential +2.2/min), so the sim gives Magomedov the distance rounds in a fight it sends to decision 55.6% of the time.
  - Counter: Magomedov has never gone past three rounds (all 7 UFC bouts 3R), defends only 45% of strikes and absorbs 3.6/min; Adesanya has 13 UFC knockdowns (0.60/15) and five-round experience.
- **Yaroslav Amosov +142 (model 55.2 / 59.5 vs market 39.1, +16.1) [lean].**
  - Mechanism: Amosov averages 11.1 takedowns per 15 in the UFC (17.8 attempts per 5 distance minutes on Oddsbreaker, 100% control) and projects 10.2 takedowns over five rounds (capped) against Garry's 71% TD defense; Garry's two UFC losses are five-round decisions to elite grapplers (Makhachev, Rakhmonov).
  - Counter: Only 9.4 UFC minutes (confidence 55%), TD output capped (85/57/30); Garry is 29 with a +2.5/min distance differential. The debut-rule veto question for Amosov is open.
  - Pending: The debut-rule (D) veto question for Amosov is open (2 UFC bouts, last pre-UFC bout CFFC 140). If the veto is applied, this flag becomes vetoed.
- **Mateusz Rebecki -134 (model 69.1 / 81.0 vs market 54.5, +14.6) [lean].**
  - Mechanism: Rebecki has absorbed 0 knockdowns in 108 UFC minutes and lands 0.69 KD/15, while Brener absorbs 5.67 sig/min and has been dropped twice; Rebecki adds 3.05 TD/15 at 50% with 70% control.
  - Counter: Rebecki was 1-3 in the four bouts before Prepolec and is 34.2; Brener has 71% TD defense and is off an R1 KO win. Favorite-side flag (model 69.1 vs market 54.5).
- **JunYong Park +141 (model 51.4 / 52.2 vs market 39.4, +12.0) [lean].**
  - Mechanism: Tulio has absorbed 4 knockdowns in 57 UFC minutes (1.05/15) and is on an L2 (Duncan KO, Kopylov decision with 3 KDs absorbed); Park projects 2.9 takedowns (59% control) against a Tulio who has faced only 2 UFC takedown attempts.
  - Counter: Park is 35.8; Tulio's distance differential is +4.8/min; Park's TD projection is capped (85/57/30) and Tulio's 0% TDD is 0 of 2.

**Artifacts and vetoes (do not use):**
- Mairon Santos +230 (40.4 / 18.1 vs 28.7): artifact. Shrunk column only (raw 18.1 says the other way); Abdullaev has 19 seconds of DWCS tape, KO grid at the 2.50 clamp, confidence at the 30% floor, so the shrunk number is the 0.50 anchor talking.
- Modestino Rodrigues +116 (57.1 / 73.8 vs 44.0): VETOED, D-code, and an artifact. 15-second DWCS KO is Rodrigues's whole UFC-side sample (SLpM 32.0, 60 KD/15); Duclos absorbed 2 KDs in 12 minutes; confidence at the 30% floor.
- Levan Chokheli +142 (49.8 / 49.5 vs 39.3): VETOED, D-code, and an artifact. Chokheli's only UFC data is a 23-second KO (15.65 SLpM, 39 KD/15); both KO grids at the 2.50 clamp; confidence at the 30% floor.
- Gnizditskiy +107 (53.3 / 61.0 vs 45.9, +7.4 shrunk): under the bar on col J and VETOED (D-code) anyway; he has no UFC data, so both columns rest on Sherdog priors and LHW averages.
- Osmanli +114 and Sosa +143: VETOED (D-code); the model's raw column sides with the favorites (Andrusca +19.3, Hussein +19.9 raw), not the dogs.

**Raw-column notes (not flags; col J uses shrunk):**
- Andrusca raw 74.9 vs 55.6 market (+19.3; shrunk -1.9 at the 30% floor). Driver: Andrusca 10.9 TD attempts per 5 distance minutes, 3.66 projected TDs (capped), Osmanli 2.3 UFC minutes.
- Hussein raw 80.9 vs 61.0 (+19.9; shrunk -1.7 at the 30% floor). Driver: Hussein 3.4 sub/15 and 86% control vs a Sosa with two decision wins and no finishes in the UFC.
- Rebecki raw 81.0 vs 54.5 (+26.5) on top of the +14.6 shrunk lean.
- Abdullaev raw 81.9 vs 71.3 (+10.6): the shrunk column points the other way (Mairon Santos +11.7). Both rest on a 19-second sample.
- Tuchalov raw 68.8 vs 60.2 (+8.6; shrunk -0.1).
- Spivac raw 22.5 vs market 26.7 (Pinto +4.2 raw); Spivac +7.1 shrunk. No flag either way.
- Magomedov and Amosov: both columns agree with the flag direction.

**Sheet rules (v4.7):** no favorite reaches 80% de-vigged (highest: Pinto 73.3%, Abdullaev 71.3%), so the 80%+ rule does not fire on this card.

## MANUAL INPUTS (judgment calls)
- Seed: every number here comes from `PYTHONHASHSEED=0 python3 fnadm_sim_v41b.py`; two runs byte-identical; hashes in the run log. Engine logic and header verified identical to the V4.1b template (template sha256 751015ab..., same as card 10).
- SYN Oddsbreaker strings (8 fighters, 4 bouts) built from UFCStats career pages and fight logs, per the Nov 7 precedent: distance/ground 50/50 (40/60 for Spivac and Pinto, TD avg 3+), control 50%, TD per 5 = UFCStats TD avg / 3, sub attempts per 5 = Sub avg / 3, TDD from UFCStats ("--" where no attempts faced), sub defense and faced fields blank (engine floor). Records and minutes include DWCS bouts (UFC side).
- Gnizditskiy: no UFCStats data at all. SYN at LHW division averages (50/50, control 50%, SLpM 4.0, SApM 3.8, TD 37%, 1.6 TD att per 5, TDD 60%); no ufc_stats entry; kd_stats carries only age, gender, ufc_fights 0, sub_loss_rate and pre_ufc, so division means and Sherdog §1d priors apply. finish_rate left out for Osmanli (0 UFC wins), per the engine note.
- Tiny-sample KD rates kept raw, per the Nov 7 precedent (Lorenco 14.75): Rodrigues 60.0, Abdullaev 47.4, Chokheli 39.1, Dulatov 4.4 KD/15. The engine's K=5 regression and the 2.50 KO-grid clamp absorb them; the outputs are labelled artifacts.
- sub_att_per15 = UFCStats Sub. Avg., capped at 3.0 (Amosov 3.2 and Hussein 3.4 capped). sub_loss_rate = (sub losses + 1)/(losses + 4): UFC-observed for fighters with 4+ UFC-side bouts, Sherdog career for the 3-or-fewer group.
- regional_5r_2plus TRUE only for Amosov (Bellator 5R title fights; not regional, so this is a judgment call: listed for Kirk) and Satybaldiev (LFA R4 finish plus an OFC 5R decision). Sherdog shows rounds reached, not rounds scheduled, so this is a lower bound.
- Momentum (BFO L5 and UFCStats form, same scale as prior cards): Magomedov +0.02; Adesanya -0.03; Amosov +0.02; Garry 0.00; Chokheli +0.01; Dulatov +0.01 (prospect +0.01); Spivac -0.02; Pinto +0.03 (prospect +0.01); Mairon Santos +0.02; Abdullaev +0.02 (prospect +0.01); Cutelaba -0.02; Tuchalov +0.02 (prospect +0.01); Gabriel Santos 0.00; Riley +0.03 (prospect +0.01); Bruno Silva -0.03; Filho -0.01; Gnizditskiy 0.00; Satybaldiev +0.01; Park -0.01; Tulio -0.02; Osmanli 0.00; Andrusca +0.02 (prospect +0.01); Rodrigues 0.00 (prospect +0.01); Duclos +0.01; Sosa +0.01; Hussein +0.01; Brener 0.00; Rebecki -0.01. No layoff penalties applied.
- Career KO/SUB splits (career_context) from Sherdog full records.
- Conventions carried from card 10: DWCS and Road to UFC count UFC-side; D-code uses the last non-DWCS bout; sheet AP/AQ are decision share of each fighter's own wins (dog/fav P(win by DEC) = shrunk win % minus that fighter's simmed finish %).

## FIGHT BY FIGHT (first prelim to main event)
### Elves Brener vs Mateusz Rebecki (LW, 3R)
- P(decision) 40.7%; rounds R1 30.6% / R2 19.3% / R3 9.3%; O1.5 58.9%, O2.5 45.1%
- Finishes: Brener 23.5% (KO 15.8 / Sub 7.7), Rebecki 35.8% (KO 29.5 / Sub 6.4); ITD 59.3%
- Decision share of own win: Brener 24%, Rebecki 48%
- Expected minutes: 9.4
- Sig strikes: Brener mean 42.4 / median 37.0; Rebecki mean 51.5 / median 46.1
- Takedowns: Brener proj 0.69, P(>=1) 50% P(>=2) 15% P(>=3) 3%; Rebecki proj 1.39, P(>=1) 75% P(>=2) 40% P(>=3) 16%
- P(scores KD): Brener 7%, Rebecki 28%
- Spreads: fav (Rebecki) -3.5 43.7%; fav -9.5 35.8%
- ML: Brener shrunk 30.9% / raw 19.0%; market de-vig 45.5% (edge -14.6); confidence 62%

### Hecher Sosa vs Abdul Hussein (BW, 3R)
- P(decision) 53.3%; rounds R1 23.0% / R2 15.5% / R3 8.2%; O1.5 68.8%, O2.5 57.3%
- Finishes: Sosa 21.9% (KO 20.3 / Sub 1.6), Hussein 24.8% (KO 18.2 / Sub 6.6); ITD 46.7%
- Decision share of own win: Sosa 46%, Hussein 58%
- Expected minutes: 10.7
- Sig strikes: Sosa mean 42.2 / median 36.8; Hussein mean 40.0 / median 34.6
- Takedowns: Sosa proj 1.21, P(>=1) 70% P(>=2) 34% P(>=3) 12%; Hussein proj 0.63, P(>=1) 47% P(>=2) 13% P(>=3) 3%
- P(scores KD): Sosa 9%, Hussein 27%
- Spreads: fav (Hussein) -3.5 32.8%; fav -9.5 24.8%
- ML: Sosa shrunk 40.7% / raw 19.1%; market de-vig 39.0% (edge +1.7); confidence 30%; THIN SAMPLE: Hecher Sosa, Abdul Hussein

### Modestino Rodrigues vs Matthieu Duclos (MW, 3R)
- P(decision) 19.8%; rounds R1 48.8% / R2 22.6% / R3 8.9%; O1.5 38.2%, O2.5 23.7%
- Finishes: Rodrigues 40.4% (KO 39.5 / Sub 0.9), Duclos 39.8% (KO 33.9 / Sub 5.9); ITD 80.2%
- Decision share of own win: Rodrigues 29%, Duclos 7%
- Expected minutes: 6.8
- Sig strikes: Rodrigues mean 129.2 / median 123.8; Duclos mean 13.3 / median 7.9
- Takedowns: Rodrigues proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Duclos proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%
- P(scores KD): Rodrigues 40%, Duclos 20%
- Spreads: fav (Duclos) -3.5 40.4%; fav -9.5 39.8%
- ML: Rodrigues shrunk 57.1% / raw 73.8%; market de-vig 44.0% (edge +13.1); confidence 30%; THIN SAMPLE: Modestino Rodrigues, Matthieu Duclos

### Mahammadali Osmanli vs Pavel Andrusca (BW, 3R)
- P(decision) 56.0%; rounds R1 21.5% / R2 14.8% / R3 7.8%; O1.5 70.8%, O2.5 59.7%
- Finishes: Osmanli 29.3% (KO 25.4 / Sub 3.9), Andrusca 14.8% (KO 9.8 / Sub 5.0); ITD 44.0%
- Decision share of own win: Osmanli 31%, Andrusca 74%
- Expected minutes: 11.0
- Sig strikes: Osmanli mean 24.5 / median 19.1; Andrusca mean 32.5 / median 27.1
- Takedowns: Osmanli proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Andrusca proj 3.66, P(>=1) 85% P(>=2) 57% P(>=3) 30%
- P(scores KD): Osmanli 16%, Andrusca 12%
- Spreads: fav (Andrusca) -3.5 20.0%; fav -9.5 14.8%
- ML: Osmanli shrunk 42.5% / raw 25.1%; market de-vig 44.4% (edge -1.9); confidence 30%; THIN SAMPLE: Mahammadali Osmanli, Pavel Andrusca

### JunYong Park vs Marco Tulio (MW, 3R)
- P(decision) 49.3%; rounds R1 25.4% / R2 16.7% / R3 8.7%; O1.5 65.7%, O2.5 53.4%
- Finishes: Park 29.8% (KO 21.1 / Sub 8.7), Tulio 20.9% (KO 20.0 / Sub 0.9); ITD 50.7%
- Decision share of own win: Park 42%, Tulio 57%
- Expected minutes: 10.3
- Sig strikes: Park mean 39.2 / median 33.8; Tulio mean 50.7 / median 45.3
- Takedowns: Park proj 2.90, P(>=1) 85% P(>=2) 57% P(>=3) 30%; Tulio proj 0.83, P(>=1) 56% P(>=2) 20% P(>=3) 5%
- P(scores KD): Park 13%, Tulio 10%
- Spreads: fav (Tulio) -3.5 23.9%; fav -9.5 20.9%
- ML: Park shrunk 51.4% / raw 52.2%; market de-vig 39.4% (edge +12.0); confidence 65%

### Ivan Gnizditskiy vs Uran Satybaldiev (LHW, 3R)
- P(decision) 32.5%; rounds R1 36.9% / R2 21.0% / R3 9.6%; O1.5 51.6%, O2.5 37.0%
- Finishes: Gnizditskiy 24.8% (KO 24.1 / Sub 0.7), Satybaldiev 42.7% (KO 33.4 / Sub 9.3); ITD 67.5%
- Decision share of own win: Gnizditskiy 53%, Satybaldiev 9%
- Expected minutes: 8.5
- Sig strikes: Gnizditskiy mean 32.4 / median 27.0; Satybaldiev mean 25.1 / median 19.7
- Takedowns: Gnizditskiy proj 1.25, P(>=1) 71% P(>=2) 36% P(>=3) 13%; Satybaldiev proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%
- P(scores KD): Gnizditskiy 10%, Satybaldiev 14%
- Spreads: fav (Satybaldiev) -3.5 43.3%; fav -9.5 42.7%
- ML: Gnizditskiy shrunk 53.3% / raw 61.0%; market de-vig 45.9% (edge +7.4); confidence 30%; THIN SAMPLE: Ivan Gnizditskiy, Uran Satybaldiev

### Bruno Silva vs Jafel Filho (FLW, 3R)
- P(decision) 29.7%; rounds R1 39.4% / R2 21.5% / R3 9.4%; O1.5 48.7%, O2.5 34.0%
- Finishes: B. Silva 28.0% (KO 23.4 / Sub 4.6), Filho 42.3% (KO 26.5 / Sub 15.8); ITD 70.3%
- Decision share of own win: B. Silva 45%, Filho 14%
- Expected minutes: 8.1
- Sig strikes: B. Silva mean 23.1 / median 17.7; Filho mean 26.3 / median 20.9
- Takedowns: B. Silva proj 1.31, P(>=1) 73% P(>=2) 38% P(>=3) 15%; Filho proj 0.91, P(>=1) 60% P(>=2) 23% P(>=3) 6%
- P(scores KD): B. Silva 31%, Filho 31%
- Spreads: fav (Filho) -3.5 44.1%; fav -9.5 42.3%
- ML: B. Silva shrunk 50.8% / raw 51.3%; market de-vig 43.5% (edge +7.3); confidence 60%

### Gabriel Santos vs Luke Riley (FW, 3R)
- P(decision) 45.7%; rounds R1 27.7% / R2 17.7% / R3 8.9%; O1.5 62.8%, O2.5 50.0%
- Finishes: G. Santos 24.2% (KO 9.1 / Sub 15.2), Riley 30.0% (KO 29.8 / Sub 0.2); ITD 54.3%
- Decision share of own win: G. Santos 52%, Riley 39%
- Expected minutes: 9.9
- Sig strikes: G. Santos mean 40.8 / median 35.4; Riley mean 54.5 / median 49.1
- Takedowns: G. Santos proj 3.96, P(>=1) 85% P(>=2) 57% P(>=3) 30%; Riley proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%
- P(scores KD): G. Santos 11%, Riley 40%
- Spreads: fav (Riley) -3.5 36.1%; fav -9.5 30.0%
- ML: G. Santos shrunk 50.9% / raw 53.1%; market de-vig 44.2% (edge +6.7); confidence 30%; THIN SAMPLE: Luke Riley

### Ion Cutelaba vs Magomed Tuchalov (LHW, 3R)
- P(decision) 44.8%; rounds R1 28.2% / R2 18.0% / R3 9.0%; O1.5 62.2%, O2.5 49.1%
- Finishes: Cutelaba 22.5% (KO 19.7 / Sub 2.8), Tuchalov 32.7% (KO 23.7 / Sub 9.0); ITD 55.2%
- Decision share of own win: Cutelaba 43%, Tuchalov 46%
- Expected minutes: 9.8
- Sig strikes: Cutelaba mean 33.1 / median 27.7; Tuchalov mean 28.3 / median 22.9
- Takedowns: Cutelaba proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Tuchalov proj 3.15, P(>=1) 85% P(>=2) 57% P(>=3) 30%
- P(scores KD): Cutelaba 6%, Tuchalov 8%
- Spreads: fav (Tuchalov) -3.5 35.4%; fav -9.5 32.7%
- ML: Cutelaba shrunk 39.6% / raw 31.2%; market de-vig 39.8% (edge -0.2); confidence 55%; THIN SAMPLE: Magomed Tuchalov

### Mairon Santos vs Akbar Abdullaev (LW, 3R)
- P(decision) 43.9%; rounds R1 28.6% / R2 18.4% / R3 9.1%; O1.5 61.5%, O2.5 48.2%
- Finishes: M. Santos 32.0% (KO 27.4 / Sub 4.6), Abdullaev 24.1% (KO 23.0 / Sub 1.1); ITD 56.1%
- Decision share of own win: M. Santos 21%, Abdullaev 60%
- Expected minutes: 9.8
- Sig strikes: M. Santos mean 16.2 / median 10.8; Abdullaev mean 57.1 / median 51.7
- Takedowns: M. Santos proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Abdullaev proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%
- P(scores KD): M. Santos 18%, Abdullaev 40%
- Spreads: fav (Abdullaev) -3.5 35.4%; fav -9.5 24.1%
- ML: M. Santos shrunk 40.4% / raw 18.1%; market de-vig 28.7% (edge +11.7); confidence 30%; THIN SAMPLE: Akbar Abdullaev

### Serghei Spivac vs Mario Pinto (HW, 3R)
- P(decision) 53.0%; rounds R1 23.0% / R2 15.8% / R3 8.2%; O1.5 68.6%, O2.5 56.9%
- Finishes: Spivac 21.9% (KO 16.5 / Sub 5.4), Pinto 25.2% (KO 21.8 / Sub 3.4); ITD 47.0%
- Decision share of own win: Spivac 35%, Pinto 62%
- Expected minutes: 10.7
- Sig strikes: Spivac mean 28.5 / median 23.1; Pinto mean 42.3 / median 36.9
- Takedowns: Spivac proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Pinto proj 3.77, P(>=1) 85% P(>=2) 57% P(>=3) 30%
- P(scores KD): Spivac 6%, Pinto 11%
- Spreads: fav (Pinto) -3.5 29.9%; fav -9.5 25.2%
- ML: Spivac shrunk 33.8% / raw 22.5%; market de-vig 26.7% (edge +7.1); confidence 59%

### Levan Chokheli vs Islam Dulatov (WW, 3R)
- P(decision) 35.5%; rounds R1 34.8% / R2 20.3% / R3 9.4%; O1.5 54.2%, O2.5 39.9%
- Finishes: Chokheli 29.3% (KO 27.7 / Sub 1.5), Dulatov 35.3% (KO 26.3 / Sub 8.9); ITD 64.5%
- Decision share of own win: Chokheli 41%, Dulatov 30%
- Expected minutes: 8.8
- Sig strikes: Chokheli mean 87.5 / median 82.1; Dulatov mean 38.6 / median 33.2
- Takedowns: Chokheli proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Dulatov proj 3.23, P(>=1) 85% P(>=2) 57% P(>=3) 30%
- P(scores KD): Chokheli 40%, Dulatov 40%
- Spreads: fav (Dulatov) -3.5 40.0%; fav -9.5 35.3%
- ML: Chokheli shrunk 49.8% / raw 49.5%; market de-vig 39.3% (edge +10.5); confidence 30%; THIN SAMPLE: Levan Chokheli, Islam Dulatov

### Yaroslav Amosov vs Ian Machado Garry (WW, 5R)
- P(decision) 60.3%; rounds R1 12.1% / R2 11.0% / R3 8.0% / R4 4.7% / R5 4.0%; O1.5 82.2%, O2.5 72.8%
- Finishes: Amosov 18.8% (KO 6.0 / Sub 12.8), Garry 20.9% (KO 19.5 / Sub 1.3); ITD 39.7%
- Decision share of own win: Amosov 66%, Garry 53%
- Expected minutes: 18.9
- Sig strikes: Amosov mean 49.5 / median 44.1; Garry mean 53.6 / median 48.2
- Takedowns: Amosov proj 10.15, P(>=1) 85% P(>=2) 57% P(>=3) 30%; Garry proj 2.52, P(>=1) 85% P(>=2) 57% P(>=3) 30%
- P(scores KD): Amosov 13%, Garry 31%
- Spreads: fav (Garry) -3.5 27.1%
- ML: Amosov shrunk 55.2% / raw 59.5%; market de-vig 39.1% (edge +16.1); confidence 55%; THIN SAMPLE: Yaroslav Amosov

### Shara Magomedov vs Israel Adesanya (MW, 5R)
- P(decision) 55.6%; rounds R1 13.9% / R2 12.6% / R3 8.6% / R4 5.1% / R5 4.2%; O1.5 79.4%, O2.5 69.1%
- Finishes: Magomedov 16.6% (KO 16.0 / Sub 0.6), Adesanya 27.8% (KO 25.5 / Sub 2.3); ITD 44.4%
- Decision share of own win: Magomedov 77%, Adesanya 4%
- Expected minutes: 18.1
- Sig strikes: Magomedov mean 79.3 / median 73.9; Adesanya mean 69.2 / median 63.8
- Takedowns: Magomedov proj 0.00, P(>=1) 5% P(>=2) 0% P(>=3) 0%; Adesanya proj 0.04, P(>=1) 5% P(>=2) 0% P(>=3) 0%
- P(scores KD): Magomedov 9%, Adesanya 25%
- Spreads: fav (Adesanya) -3.5 28.1%
- ML: Magomedov shrunk 71.0% / raw 73.3%; market de-vig 40.9% (edge +30.1); confidence 90%

## ARCHIVE (paste block: fight, P(A) shrunk, P(A) RAW, P(dec), exp_min, R1-R5)
```
Shara Magomedov vs Israel Adesanya	71.0	73.3	55.6	18.1	13.9	12.6	8.6	5.1	4.2
Yaroslav Amosov vs Ian Machado Garry	55.2	59.5	60.3	18.9	12.1	11.0	8.0	4.7	4.0
Levan Chokheli vs Islam Dulatov	49.8	49.5	35.5	8.8	34.8	20.3	9.4	0.0	0.0
Serghei Spivac vs Mario Pinto	33.8	22.5	53.0	10.7	23.0	15.8	8.2	0.0	0.0
Mairon Santos vs Akbar Abdullaev	40.4	18.1	43.9	9.8	28.6	18.4	9.1	0.0	0.0
Ion Cutelaba vs Magomed Tuchalov	39.6	31.2	44.8	9.8	28.2	18.0	9.0	0.0	0.0
Gabriel Santos vs Luke Riley	50.9	53.1	45.7	9.9	27.7	17.7	8.9	0.0	0.0
Bruno Silva vs Jafel Filho	50.8	51.3	29.7	8.1	39.4	21.5	9.4	0.0	0.0
Ivan Gnizditskiy vs Uran Satybaldiev	53.3	61.0	32.5	8.5	36.9	21.0	9.6	0.0	0.0
JunYong Park vs Marco Tulio	51.4	52.2	49.3	10.3	25.4	16.7	8.7	0.0	0.0
Mahammadali Osmanli vs Pavel Andrusca	42.5	25.1	56.0	11.0	21.5	14.8	7.8	0.0	0.0
Modestino Rodrigues vs Matthieu Duclos	57.1	73.8	19.8	6.8	48.8	22.6	8.9	0.0	0.0
Hecher Sosa vs Abdul Hussein	40.7	19.1	53.3	10.7	23.0	15.5	8.2	0.0	0.0
Elves Brener vs Mateusz Rebecki	30.9	19.0	40.7	9.4	30.6	19.3	9.3	0.0	0.0
```

## Open questions for Kirk
- Amosov D-rule: left uncoded per your note. Chokheli has the same ex-Bellator shape and IS coded D by the rule as written (last pre-UFC bout Phoenix FC 4). I took the conservative option (veto stands). If Sean exempts Amosov, decide Chokheli the same way.
- Spivac vs Pinto vs Daniyalbekov vs Bryczek: simmed per UFC.com. If the UFCStats listing turns out to be right, Daniyalbekov-Bryczek needs a run (each fight seeds on its own name, so a new bout won't change the other 13).
- Props: none posted at US books on Mon. The duration table, 5R GTD rule and O4.5 check need a props re-scrape later in the week. No engine re-run needed (the model is market-blind).
- Bout 2 rerun at 5R per C1 (five-round co-main): only bout 2 changed; old 3R numbers are in the run log and the HANDOFF addendum.
- Amosov regional_5r_2plus set TRUE on the strength of Bellator five-round title fights (Bellator isn't regional). This is the conservative read (slightly more durable, decides more). Flip to FALSE if you read the rule strictly.
- grading_window_index set to 11 (first card after the 10-card window). Change it if C1 wants a different label.

*Card 11 (first card after the 10-card grading window). A = BFO underdog on every row. Files: fnadm_sim_v41b.py + fnadm_* data files; run with PYTHONHASHSEED=0.*
