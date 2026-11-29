#!/usr/bin/env python3
"""Which locked-window bouts (cards 8-10, the odds-bot era) lost the reference-book quote only through spelling?
Recomputes each bout's official close twice with official_close_card.close_for: as locked (name_fallback=False) and
with the card-name fallback forced on. A bout listed here has a reference quote that the strict join missed.
Nothing is written. argv: repo, sharp-tracker clone, git ref of the repo. Needs BOOK_REF_VENUE in the environment."""
import datetime as dt, json, os, sys
from pathlib import Path
R, SHARP, REF = sys.argv[1:4]
sys.path.insert(0, f'{R}/scripts')
import official_close_card as OC
ref, sched = OC.load_ref(SHARP, os.environ['BOOK_REF_VENUE']); bot = OC.load_bot(R, REF)
man = json.loads((Path(R) / 'data/manifest.json').read_text())
n = moved = 0
for c in man['cards']:
    d = json.loads((Path(R) / 'data/cards' / f"{c['slug']}.json").read_text()); g = d.get('grading_window_index')
    if not (isinstance(g, int) and 1 <= g <= 10) or dt.date.fromisoformat(c['date']) < OC.CUT: continue
    cd = dt.date.fromisoformat(c['date'])
    for f in d['fights']:
        A, B = f['fighters'][0]['name'], f['fighters'][1]['name']
        r0, w0 = OC.close_for(bot, ref, sched, A, B, cd, name_fallback=False)
        r1, w1 = OC.close_for(bot, ref, sched, A, B, cd, name_fallback=True)
        if r0 is None: continue
        n += 1
        k = lambda r: (round(r['p_a'], 6), r['n_books'], r['ref_book']) if r else None
        if k(r0) != k(r1):
            moved += 1
            print(f"card {g} {c['date']} {f['bout']}: locked ref_book={r0['ref_book']} n_books={r0['n_books']}; with the fallback ref_book={r1['ref_book']} n_books={r1['n_books']}")
print(f'{moved} of {n} closes on cards 8-10 change when the card-name fallback is forced on')
