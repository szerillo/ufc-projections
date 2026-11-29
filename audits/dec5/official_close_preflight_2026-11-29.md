# Dec 5 official-close preflight (C4, Nov 29)

Goal: the morning after Dec 5, the post-card official close (scripts/official_close_card.py) should write card 11 with
no gaps, so the scheduled run stays green (G6) and card 11 grades on the official basis.

Tool: `scripts/official_close_preflight.py` (read-only; uses the same joins as the post-card step; reference book read from
BOOK_REF_VENUE, never named). Tests: `scripts/test_official_close_preflight.py` 6/6 (synthetic).

```
BOOK_REF_VENUE=<secret> python3 -I scripts/official_close_preflight.py --list data/official/2026-12-05.txt --date 2026-12-05 --sharp <sharp-tracker checkout> --ref origin/main
```

## Control: card 10 (Nov 21)
NOT READY on exactly one bout: #4 Almabayev vs Horiguchi, "odds-bot matches 2" (two spellings in the odds-bot history).
That is the known gap the post-card step reported. The other 11 bouts were ok. So the preflight would have caught it a week early.

## Dec 5 (DRAFT list from dec5-golive, sharp-tracker at 20547281, main 6e2d8a25)
- Reference book: all 14 DRAFT bouts join to its schedule exactly once (strict name match), and every bout already has
  two-sided quotes (232 each so far). No extra bout in its schedule. Spelling differences (Rębecki, Letho Duclos,
  Mehemmedeli Osmanli) join correctly.
- Same-surname check: no two list bouts match each other (Mairon Santos and Gabriel Santos are on different bouts and
  do not cross).
- **Blocker: the odds bot has no Dec 5 file on main.** The cards.yml entry (slug fn_adesanya_magomedov) is only on the
  dec5 branches, so no US-book prices are being collected. Without it there is no official close for card 11 at all.
  This is already on LAUNCH_WEEK row 10 / the Dec 4 blockers (dec5-golive merge); the preflight makes it a hard check.

## When to run
1. After cards.yml with the Dec 5 entry is on main and the bot has pulled once (any day before Friday).
2. Friday after the DRAFT list is renamed to 2026-12-05.txt: every bout must be ok. A FIX line means a spelling to
   settle before the card (add a grader alias), not after.
3. The quote count only grows until the start, so a zero on Friday morning is the thing to chase.
