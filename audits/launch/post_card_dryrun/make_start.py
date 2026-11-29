# Set card 10 back to its Nov 22 morning state in a working tree (argv[1]).
import json, sys, glob, os
R = sys.argv[1]; SL = 'ufc-fight-night-prochazka-vs-stirling'; D = '2026-11-21'
ev = glob.glob(f'{R}/form/data/events/{D}-*.json')[0]; e = json.load(open(ev))
e['status'] = 'upcoming'
for b in e.get('bouts', e.get('fights', [])): b.pop('result', None)
json.dump(e, open(ev, 'w'), separators=(',', ':'))
ip = f'{R}/form/data/index.json'; ix = json.load(open(ip))
hit = [x for x in ix['events'] if x.get('date') == D]; assert len(hit) == 1
ix['events'] = [x for x in ix['events'] if x.get('date') != D]; ix.setdefault('upcoming', []).insert(0, hit[0])
json.dump(ix, open(ip, 'w'), ensure_ascii=True, separators=(',', ':'))
mp = f'{R}/data/manifest.json'; m = json.load(open(mp)); n = 0
for c in m['cards']:
    if c.get('date') == D: c['status'] = 'upcoming'; n += 1
assert n == 1; json.dump(m, open(mp, 'w'), ensure_ascii=True, indent=1)
cp = [p for p in glob.glob(f'{R}/data/cards/*.json') if json.load(open(p)).get('date') == D or SL in p]
assert len(cp) == 1, cp; c = json.load(open(cp[0]))
c.pop('close_official_status', None)
for f in c['fights']: f.pop('close_official', None)
json.dump(c, open(cp[0], 'w'), ensure_ascii=False, indent=1)
print('start state set:', os.path.relpath(ev, R), os.path.relpath(cp[0], R))
