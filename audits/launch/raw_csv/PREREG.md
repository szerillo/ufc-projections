# raw_csv flag (C4, Nov 29): pass rules, written before the edits
Contract from C1's pre-public QA: the tape page shows "Download raw stats CSV" only when the card file sets raw_csv: true.
Change: card 8 (ufc-vegas-124-cortes-acosta-walker) gets raw_csv: true; markov_md_to_json.py and markov_card_build.py set
raw_csv: true exactly when data/cards/<slug>.csv exists, and leave it out otherwise.
R1 card 8 JSON: the only diff is the added key (all values unchanged); CSV file present.
R2 the other 9 window cards: no raw_csv key; no data/cards/<slug>.csv.
R3 converters: on a scratch copy, rebuilding card 8 from its doc keeps raw_csv true; a card without a CSV gets no key; a
   planted CSV makes the key appear. Rerunning makes no further change.
R4 render (C1's condition applied to a scratch app.js, since prepublic-qa is not pushed): card 8 tape page shows the link
   and its href returns the CSV (200, same bytes); the other 9 tape pages show no link. 390 and 1280 px.
R5 grading_page_visual_check.py PASS; G3 PASS; public scan exit 0 with 0 hits; repo tests pass; app.js unchanged.
