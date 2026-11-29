# Dec 5 card: UFC.com check of the DRAFT list (C4, Nov 29 2026, about 09:30 ET)

LAUNCH_WEEK row 10 / gate G9. The UFC.com event page (ufc.com/event/ufc-fight-night-december-05-2026, "UFC Fight
Night: Adesanya vs Magomedov", Riyadh) was read in Chrome. Before this, the DRAFT had been checked only against
search results (dec5-golive audits/dec5/precheck_2026-11-29.md). Nothing was renamed or merged.

| Check | Result |
|---|---|
| Bouts | 14 on UFC.com, the same 14 pairs as data/official/2026-12-05.DRAFT.txt. Each red/blue corner matches the DRAFT's left/right fighter |
| Main card / prelims | 6 main card (1:00 PM ET = 18:00 UTC), 8 prelims (10:00 AM ET = 15:00 UTC). Same split as the DRAFT. cards.yml first fight 15:00 UTC fits |
| Spellings | UFC.com writes MATEUSZ RĘBECKI (accent) and JUNYONG PARK (all caps). The card guard is accent- and case-insensitive; the DRAFT keeps the UFCStats spellings, which every other file uses |
| **Order** | **Two differences from the DRAFT** (the DRAFT took UFCStats' order). Main card: UFC.com has Chokheli vs Dulatov third and Spivac vs Pinto fourth; the DRAFT has them the other way round. Prelims: UFC.com opens the prelims with Riley vs Gabriel Santos; the DRAFT has it 13th of 14. UFC.com has Rebecki vs Brener last in both |
| Rounds | Not shown on the UFC.com listing; the precheck's 5 rounds for the main event and co-main still rest on other sources |

What the order affects:
- The card guard (G3) and the official close join on pairs, ignoring order, so neither changes.
- The card file's fight numbers and the order of the site and bet card do change. The bet card runs "first prelim to
  main event".

Proposed data/official/2026-12-05.txt (UFC.com order, main event first as in the DRAFT, UFCStats spellings),
for C1 to apply on dec5-golive when the Tue/Wed check confirms it:

```
Israel Adesanya vs Shara Magomedov
Ian Machado Garry vs Yaroslav Amosov
Levan Chokheli vs Islam Dulatov
Serghei Spivac vs Mario Pinto
Mairon Santos vs Akbar Abdullaev
Magomed Tuchalov vs Ion Cutelaba
Luke Riley vs Gabriel Santos
Bruno Silva vs Jafel Filho
Uran Satybaldiev vs Ivan Gnizditskiy
Marco Tulio vs JunYong Park
Pavel Andrusca vs Mahammadali Osmanli
Modestino Rodrigues vs Matthieu Duclos
Abdul Hussein vs Hecher Sosa
Mateusz Rebecki vs Elves Brener
```

UFC.com still lists the card as upcoming with no changes. Lines can move before Saturday, so the Tue/Wed recheck stands.
