"""Scratch: build only the Dec 5 upcoming event's bout list the way build_form.py's upcoming block does
(feed -> card_overrides.apply_feed -> fight objects -> card_overrides.apply_doc), without odds/sheet/form numbers.
python3 -I mini_build.py <repo> <feed.json> <out_event.json> <out_index.json>"""
import json, sys
repo, feed_p, out_e, out_i = sys.argv[1:5]
sys.path.insert(0, repo + '/scripts'); import card_overrides as C
d = json.load(open(feed_p)); slug = 'fn_adesanya_magomedov'
fights = C.apply_feed(slug, d['fights'])
ovr = C.load(slug) or {}; ord_ = ovr.get('order') or []
fo = []
for bf in sorted(fights, key=lambda x: -x['n']):
    an, bn = bf['fighter_a']['name'], bf['fighter_b']['name']
    is_5r = any(C.bout_is(an, bn, x, y) for x, y in ovr.get('five_rounds', []))
    is_main = C.bout_is(an, bn, *ord_[0].split('|')) if ord_ else bf['n'] == max(x['n'] for x in fights)
    fo.append({'n': bf['n'], 'a': C._fighter_ref(an, repo + '/form/data/fighters'), 'b': C._fighter_ref(bn, repo + '/form/data/fighters'),
               'wc': (bf.get('weight_class') or '').split('(')[0].strip().title(), 'title': False, 'sched': 5 if (is_5r or is_main) else 3,
               'result': None, 'stats': None, 'url': None, 'start': bf.get('scheduled_utc')})
doc = {'name': 'UFC Fight Night: Adesanya vs. Magomedov', 'slug': '2026-12-05-ufc-fight-night-adesanya-vs-magomedov', 'date': '2026-12-05',
       'location': '', 'status': 'upcoming', 'url': None, 'widget': None, 'odds_updated': d.get('updated_at'), 'bp_file': f'data/{slug}_odds.json', 'fights': fo}
doc = C.apply_doc(slug, doc, repo + '/form/data/fighters')
errs = C.check(slug, doc)
json.dump(doc, open(out_e, 'w'), separators=(',', ':'))
idx = json.load(open(repo + '/form/data/index.json'))
idx['upcoming'] = [{'name': doc['name'], 'slug': doc['slug'], 'date': doc['date'], 'loc': '', 'nf': len(doc['fights']), 'model': False,
                    'main': f"{doc['fights'][0]['a']['name']} vs {doc['fights'][0]['b']['name']}"}]
json.dump(idx, open(out_i, 'w'), separators=(',', ':'))
print('card_overrides.check errors:', errs or 'none')
print('n_main =', C.n_main(doc['fights'], doc))
for i, f in enumerate(doc['fights'], 1): print(f"{i:2d} n={f['n']:<3} {f['a']['name']} vs {f['b']['name']} {f['sched']}R")
