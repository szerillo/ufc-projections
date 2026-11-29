# Item 11 option 2 (Kirk, Nov 29): reword 3 internal card notes. Pass rules, written before the edit.
Edit: on c4/grading-launch, these 3 strings get neutral public wording, numbers unchanged:
  N1 ufc-334-gane-vs-hokit.json "Sheet rule (v4.7): Hasan about 86% de-vigged triggers the 80%+ favorite rule."
  N2 ufc-fight-night-prochazka-vs-stirling.json "Sheet rule (v4.7): no favorite reaches 80% de-vigged (highest Aliskerov 71.5%, Topuria 70.8%)."
  N3 same card, "Fight 11 market GTD 17.8% (gap -4.1) added Nov 29 from C4's final card doc: ..."
N1 and N2 also change in markov/*.flags.json (the card builder's source), so a rebuild keeps the new wording.
source_doc, source_csv, _merged_from_doc are not touched.
Q1 Diff: only those strings change in data/cards (2 files) and markov/*.flags.json (2 files); every number inside them is unchanged.
Q2 verify_fight_embeds.py --slug ufc_334 and --slug fn_prochazka_stirling: identical stdout and exit code before and after
   (and --negative for each, identical).
Q3 markov_md_to_json.py on scratch trees, before vs after: identical data/ output except the 3 strings.
   markov_card_build.py for UFC 334 and Nov 21, before vs after: output differs only in N1 / N2 (N3 is a hand-added note,
   so a rebuild drops it before and after alike).
Q4 Page render (grading page, Duration card pages and tape pages of all 10 cards; on c4/grading-launch alone and on the
   launch tree with methodology-page + public-claims): #app text identical before and after except the 3 strings.
Q5 scan_public.py exit 0 (its own exit code), 0 hits; repo tests pass; G3 PASS.
