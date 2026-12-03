# Dec 5 odds pull and D-code check: DRAFT (card not yet confirmed on UFC.com; expected Tue/Wed)

Source: BestFightOdds event "UFC Saudi Arabia" (ufc-saudi-arabia-4453), Sean's Chrome, 2026-11-27 ~09:35 UTC. All 14 bouts on
the draft list are on the page. Raw prices: bfo_raw_2026-11-27.txt. Table: fn_adesanya_magomedov_odds_dcode.DRAFT.txt (build_odds_dcode.py).

**Nov 29: fight numbers now follow the UFC.com order** (data/official/2026-12-05.DRAFT.txt, reordered from C4's UFC.com read). Rebuild: `python3 -I build_odds_dcode.py bfo_raw_2026-11-27.txt ../markov_inputs/fn_adesanya_magomedov_sherdog.txt ../markov_inputs/fn_adesanya_magomedov_kdstats.txt fn_adesanya_magomedov_odds_dcode.DRAFT ../../../data/official/2026-12-05.DRAFT.txt` (after the rename, pass 2026-12-05.txt). Checks: the same 28 rows with identical prices, no-vig and D-code (D1); every fight number equals its line in the list (D2); without the list the output is byte-identical to Nov 27 (D3). The bet card runs first prelim to main event, i.e. fight 14 up to fight 1.

- **Moneylines:** pipeline 4-book median (FanDuel, Caesars, BetRivers, Unibet). Caesars has not posted 4 bouts (Cutelaba-Tuchalov,
  Gnizditskiy-Satybaldiev, Brener-Rebecki), so those use the median of 3 books. BetMGM and DraftKings have posted nothing yet.
  Exchange columns are kept in the raw file but not used. No-vig % is a display de-vig only; the sheet does its own.
- **Props:** none posted yet (BFO shows only empty O/U rows). Re-pull Tue/Wed with the card confirm; GTD usually posts first.
- **D-code (veto only, never a reason to bet the other side):** 6 dogs hit it at today's prices:
  Amosov (+145), Chokheli (+142), Osmanli (+105), Modestino Rodrigues (+116), Sosa (+143), Gnizditskiy (+102).
  - Exempt or not dogs: Abdullaev (major feeder, and the favorite), Dulatov, Tuchalov, Riley, Andrusca, Duclos, Hussein and
    Satybaldiev are favorites, so the rule does not apply to them.
  - Close to a flip: Osmanli (46.6% no-vig) and Gnizditskiy (46.9%) are near pick'em. If either becomes the favorite by the
    walkout, his veto falls away and the opponent (Andrusca, Satybaldiev: both minor feeders, 1-2 UFC bouts) would carry it.
  - Amosov is a veto only under the literal last-bout rule (CFFC, Mar 2025), despite his Bellator title run. Open question.
- Fight numbers in the table follow BFO page order, not UFC.com order.
