# Which book's closing line is most accurate on UFC? Pre-registered Nov 29 2026, before any scoring

Asked by Sean via Kirk (Nov 29). Written and committed before any book's close was compared with a fight result.

## Question
Is any single book, or the US consensus, a more accurate predictor of UFC results than the official closing-line basis?
- **Official basis (Sean, Nov 29):** US books plus one sharp reference book. Per fight it is the median no-vig price across DraftKings, FanDuel, BetMGM, Caesars and the reference book, with 2+ books needed. This matches C4's build_close_official.py.
- **The reference book** is the one Sean named. Its data key is held in the private project copy of this file. Public files in this repo do not name it.
- **Outcome:** a report only. The basis does not change unless Sean says so, whatever this test shows.

## Data (frozen)
- **Odds:** the Odds API archive, last pre-start snapshot per book.
  - 2022 to 2025: the compact archive `oddsapi/compact/mma.jsonl.gz`, sha256 1bca4d099df8a80eaec7d18cb1ae12ca035076eda1abf6055d8f391d5f35447d.
  - 2026: `data/oddsapi/mma/*.json.gz` in sharp-tracker at c820f11 (runs to Nov 1 2026).
- **Results:** UFCStats via the Greco1899 dataset.
  - ufc_fight_results.csv, sha256 b99d94a8...f3a840.
  - ufc_event_details.csv, sha256 07355c6e...285841.
- **Sample:** every UFC fight that matches an archive event. Match rule:
  - event date within 1 day of the archive commence date;
  - both fighter names match with the same() rule in build_close_official.py;
  - a fight with more than one possible match is dropped.
- **Excluded:** draws, no contests, and any fight dated 2027 or later (future listings in the archive).

## Each candidate's close
- **Per book:** the book's last h2h pair at or before the commence time, taken from one snapshot, de-vigged multiplicatively.
- **The snapshot gap is recorded.** The archive pulls about every 4 hours, so a close can be hours before the start. The gap is the same for every book in a given snapshot.

## Candidates

| # | Candidate | Rule |
|---|---|---|
| 1 | Reference book | The book Sean named |
| 2 | DraftKings | Single book |
| 3 | FanDuel | Single book |
| 4 | BetMGM | Single book |
| 5 | Caesars (williamhill_us) | Single book |
| 6 | BetRivers | Single book. It leaves the archive in 2026 |
| 7 | US consensus | Median no-vig of DK, FD, MGM, CZ; 2+ books |
| 8 | Official basis (US + reference) | Median no-vig of DK, FD, MGM, CZ and the reference book; 2+ books. This is the comparator |

- **Enough closes:** a single book is scored in a year only if it has 200+ matched fights that year.
- **Pooled verdict:** it needs 3+ eligible years.
- No other book is scored.

## Metrics
- **Primary:** log loss (natural log, per fight).
- **Secondary:** Brier.
- **How each fight is scored:** from the first-named fighter's side. Both metrics are symmetric, so the side does not change the result.
- **Matched pairs:** every comparison of a candidate against the official basis uses only fights where both have a close.
- **Uncertainty:** a paired bootstrap of the per-fight difference (candidate minus official), clustered by event date.
  - 10,000 resamples, seed 20261129.

## Out-of-sample split
- **Years:** 2022, 2023, 2024, 2025 and 2026 (to Nov 1) are scored separately.
- **No fitted parameters.** No candidate is tuned, so every year is out of sample for every other. What the split tests is whether an advantage holds year after year.
- **2026 is the holdout year.** A candidate that is not better in 2026 cannot pass.

## Pass bar for "more accurate than the official basis" (set before looking)
A candidate passes only if all four hold:
1. **Pooled log loss is lower** than the official basis on matched fights, with the bootstrap interval clear of zero.
   - The interval is two-sided at 1 - 0.05/7, about 99.3%, a Bonferroni correction for 7 candidates.
2. **Lower log loss in at least 4 of its eligible years**, 2026 included.
   - A candidate with only 3 or 4 eligible years needs every one of them.
3. **Pooled Brier is lower** too, as a point estimate.
4. **The pooled log loss gain is at least 0.002** per fight, so a tiny but "significant" gap does not pass.

- **If nothing passes:** "no book beats the official basis", and the official basis stands.
- **If something passes:** it goes to Sean as a recommendation. It is never switched automatically.

## Reported, not judged
- **Per candidate per year:** n, log loss, Brier, and the difference vs official with its interval.
- **Coverage:** fights matched, dropped as ambiguous, and dropped for no close.
- **Same table on fresh closes only:** fights whose official-basis snapshot is within 3 hours of the start.
- **Reference book vs US consensus:** the reference book against US consensus, on matched fights.

## Disclosures
- **Coverage was counted first, results were not.** Before writing this, I counted each book's closes per year in the archive (coverage.py, sha256 1c9787e9...). No results were joined and no accuracy was computed. The counts set the 200-fight eligibility floor and the list of US books.
- **An earlier ranking exists and is published.** The site's Labs page ("Which book closes sharpest?") already shows an in-sample ranking of seven books on fights where all seven priced, built from the same archive. I did not re-open it for this registration, but it has been public and I may have seen it in an earlier session. This test is different in four ways:
  1. matched pairs against the official basis;
  2. year-by-year consistency;
  3. a correction for testing several candidates;
  4. a pass bar fixed in advance.
- **Any change after scoring will be disclosed.** If I change a rule after the first scoring run, the change is written into this file with the reason and the result before and after.
