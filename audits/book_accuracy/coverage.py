# Coverage only (no results joined): per book per year, events whose last pre-start snapshot has that book's h2h pair.
import gzip, json, glob, sys, collections
by = collections.defaultdict(list)
for l in gzip.open(sys.argv[1], 'rt'):
    r = json.loads(l); by[r['id']].append(r)
for fp in sorted(glob.glob(sys.argv[2] + '/*.json.gz')):
    d = json.load(gzip.open(fp)); t = d['timestamp']
    for ev in d.get('data', []):
        bk = {}
        for bm in ev.get('bookmakers', []):
            for m in bm.get('markets', []):
                if m['key'] == 'h2h' and len(m['outcomes']) == 2: bk[bm['key']] = {'h2h': [1]}
        by[ev['id']].append({'t': t, 'start': ev['commence_time'], 'books': bk})
cnt = collections.Counter(); ev_y = collections.Counter()
for i, s in by.items():
    pre = [x for x in s if x['t'][:19] <= x['start'][:19]]
    if not pre: continue
    y = pre[0]['start'][:4]; ev_y[y] += 1
    last = {}
    for x in sorted(pre, key=lambda x: x['t']):
        for b, v in x['books'].items():
            if v.get('h2h'): last[b] = 1
    for b in last: cnt[(b, y)] += 1
ys = sorted(ev_y); bs = sorted({b for b, _ in cnt}, key=lambda b: -sum(cnt[(b, y)] for y in ys))
print('book'.ljust(16), *ys, 'total'); print('events'.ljust(16), *[ev_y[y] for y in ys], sum(ev_y.values()))
for b in bs: print(b.ljust(16), *[cnt[(b, y)] for y in ys], sum(cnt[(b, y)] for y in ys))
