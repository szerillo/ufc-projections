# Book-accuracy backtest: results (Nov 29 2026)

Scored under PREREG_book_accuracy_2026-11-29.md (commit d6020af4, 02:56 ET). Scoring ran after that commit.

**Status: NOT REPRODUCIBLE until locked.** score_book_accuracy.py, out.json and run.txt are on this branch. They gave byte-identical output on two runs, but they are not yet on audit-locks with MANIFEST hashes. That step needs Kirk's go.
- score_book_accuracy.py: sha256 343f8663...
- out.json: sha256 b1439ceb...
- run.txt: sha256 97bdc730...

## Verdict: no book beats the official basis. The official basis stands.
- **Pass bar:** set in the PREREG, where the official basis is US books plus the reference book.
- **Nobody passed:** 0 of 7 candidates.
- **Every pooled gap is under 0.001 nats per fight.** That is less than half the 0.002 floor.
- **Every interval crosses zero.**

| Candidate | Fights | Log loss | Official | Diff | 99.3% interval | Brier (cand / official) | Years better | Pass |
|---|---|---|---|---|---|---|---|---|
| Reference book | 2,168 | 0.5935 | 0.5939 | -0.0004 | -0.0013 to +0.0004 | 0.2038 / 0.2039 | 4 of 5 | No |
| DraftKings | 2,209 | 0.5924 | 0.5932 | -0.0007 | -0.0024 to +0.0004 | 0.2032 / 0.2035 | 4 of 5 | No |
| FanDuel | 2,100 | 0.5926 | 0.5928 | -0.0001 | -0.0013 to +0.0010 | 0.2033 / 0.2033 | 2 of 5 | No |
| BetMGM | 1,848 | 0.5915 | 0.5914 | +0.0001 | -0.0019 to +0.0017 | 0.2027 / 0.2027 | 2 of 5 | No |
| Caesars | 2,155 | 0.5919 | 0.5913 | +0.0006 | -0.0007 to +0.0018 | 0.2030 / 0.2027 | 1 of 5 | No |
| BetRivers | 1,785 | 0.5939 | 0.5941 | -0.0003 | -0.0020 to +0.0014 | 0.2039 / 0.2040 | 3 of 4 | No |
| US consensus | 2,189 | 0.5923 | 0.5924 | -0.0001 | -0.0009 to +0.0005 | 0.2031 / 0.2032 | 2 of 5 | No |

Lower is better. Diff = candidate minus official, each on its own matched fights. "Years better" counts eligible years only.

- **Closest to passing: DraftKings and the reference book.** Both were better in 4 of 5 years and had the right sign on Brier. Both failed the interval test and the 0.002 floor.
- **Fresh closes only** (official close within 3 hours of the start, 1,265 fights): same read. Nothing passed, and the largest gap was DraftKings at -0.0009.
- **Reference book vs US consensus** (2,137 fights): log loss 0.5931 vs 0.5935, Brier 0.2036 vs 0.2037. Effectively tied.
- **Coverage:**
  - Fights: 2,244 matched UFC fights; 78 ambiguous matches dropped; 32 draws or NCs dropped; 24 with no official close.
  - Archive events (all MMA): 5,292.

## Disclosures (changes made after the first scoring run)
1. **Labels only.** After the first run, the reference book's data key moved out of the script (it is now read from an environment variable), and outputs call that book "reference", so the files can sit in a public repo. Rules and numbers are unchanged: the rerun matched the first run's figures line for line.
2. **Two wording points in the PREREG, settled the way the script implements them. Neither was changed after seeing results.**
   - "200+ matched fights" counts fights that have both the candidate's and the official close.
   - "Official-basis snapshot within 3 hours" means every book in the official median closed within 3 hours of the start.
3. **BetRivers has 12 fights in 2026,** under the 200 floor, so it had 4 eligible years and needed all 4. It was better in 3.
