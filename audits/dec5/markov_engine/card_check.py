#!/usr/bin/env python3
"""Step 7 check for the Dec 5 card file (dry-run rules T4, T5).

  python3 card_check.py <site repo> <slug> <official.txt> <engine output.txt> <odds-feed json>
T4: 14 bouts in the official order with the official names, no grading_window_index, raw_csv exactly when
    data/cards/<slug>.csv exists, 5 rounds on bouts 1-2 only, ARCHIVE numbers equal to the engine output.
T6: no em dash in the card text, and the card file passes the site's scan_public patterns.
T7: the same two checks on every markov/ and data/cards/ file that is new or changed vs origin/main (the trio and the card).
T5: every bout joins the official list (card guard matcher) and the odds feed (official-close matcher, both fighters).
Exit 0 = all pass. Fails while any FILL IN marker from trio_skeleton.py is left; --skeleton allows them (dry runs)."""
import json, sys
from pathlib import Path
site, slug, off_p, out_p, feed_p = sys.argv[1:6]
sys.path.insert(0, f'{site}/scripts')
import guard_card_status as G, official_close_card as OC  # noqa: E402
card = json.load(open(f'{site}/data/cards/{slug}.json'))
off = [tuple(l.split(' vs ')) for l in open(off_p).read().split('\n') if ' vs ' in l]
fails = []
def need(ok, msg): (None if ok else fails.append(msg)); print(('PASS ' if ok else 'FAIL ') + msg)
F = card['fights']
need(len(F) == 14, f'T4 14 bouts (got {len(F)})')
need([f['order'] for f in F] == list(range(1, 15)), 'T4 order numbers 1-14')
need([frozenset(x['name'] for x in f['fighters']) for f in F] == [frozenset(p) for p in off], 'T4 bout order and names = official list, exact')
need('grading_window_index' not in card, 'T4 no grading_window_index')
need(bool(card.get('raw_csv')) == Path(f'{site}/data/cards/{slug}.csv').exists(), f"T4 raw_csv={card.get('raw_csv')} matches the CSV's presence")
need([f['rounds'] for f in F] == [5, 5] + [3] * 12, 'T4 rounds: 5 on bouts 1-2 only')
eng = [l.strip()[len('ARCHIVE\t'):] for l in open(out_p) if l.strip().startswith('ARCHIVE\t')]
need(card['archive_tsv'].split('\n') == eng, 'T4 ARCHIVE block = engine output ARCHIVE lines')
need(all(f['duration']['p_dec'] == float(e.split('\t')[3]) for f, e in zip(F, eng)), 'T4 every P(dec) on the page = engine output')
offset = {frozenset(p) for p in off}
need(all(sum(G.same(f['fighters'][0]['name'], a) and G.same(f['fighters'][1]['name'], b) or
             G.same(f['fighters'][0]['name'], b) and G.same(f['fighters'][1]['name'], a) for a, b in off) == 1 for f in F),
     'T5 each bout joins exactly one official bout (card guard matcher)')
feed = [(x['fighter_a']['name'], x['fighter_b']['name']) for x in json.load(open(feed_p))['fights']]
need(all(sum((OC.gsame(fa, f['fighters'][0]['name']) and OC.gsame(fb, f['fighters'][1]['name'])) or
             (OC.gsame(fa, f['fighters'][1]['name']) and OC.gsame(fb, f['fighters'][0]['name'])) for fa, fb in feed) == 1 for f in F),
     'T5 each bout joins exactly one odds-feed bout on both fighters (official-close matcher)')
import scan_public as SP  # noqa: E402  (the site's own public-scan patterns, read from the site checkout)
txt = json.dumps(card, ensure_ascii=False)
need('\u2014' not in txt, f"T6 no em dash in the card text (found {txt.count(chr(0x2014))}); scan_public does not check em dashes")
hits = SP.scan([f'data/cards/{slug}.json'])   # SP.REPO is the site checkout, so its allow list applies as on a commit
need(not hits, f'T6 card file passes scan_public ({len(hits)} hits: ' + ', '.join(sorted({h[2] for h in hits})) + ')')
import subprocess  # noqa: E402
_g = lambda *a: subprocess.run(['git', '-C', site, *a], capture_output=True, text=True).stdout.split('\n')
new = sorted({l[3:].strip() for l in _g('status', '--porcelain', '--untracked-files=all') if l[3:].strip()}
             | {l.strip() for l in _g('diff', '--name-only', 'origin/main...HEAD') if l.strip()})
trio = [f for f in new if (f.startswith('markov/') or f.startswith('data/cards/')) and Path(site, f).exists()]
dash = [f for f in trio if '\u2014' in Path(site, f).read_text(encoding='utf-8', errors='ignore')]
need(not dash, f'T7 no em dash in the {len(trio)} new or changed markov/ and data/cards/ files' + (f' (found in: {", ".join(dash)})' if dash else ''))
th = SP.scan(trio)
need(not th, f'T7 those files pass scan_public ({len(th)} hits' + (': ' + ', '.join(sorted({h[0] + " " + h[2] for h in th})) if th else '') + ')')
left = txt.count('FILL IN')
if '--skeleton' in sys.argv: print(f'note: {left} FILL IN markers left (allowed with --skeleton, dry runs only)')
else: need(left == 0, f'T4 no FILL IN markers left from trio_skeleton.py (found {left})')
print(f'{len(fails)} failed'); sys.exit(1 if fails else 0)
