# Book-accuracy backtest, scored under PREREG_book_accuracy_2026-11-29.md (registered d6020af4, 02:56 ET Nov 29).
# The reference book's data key comes from env BOOK_REF_KEY (private project note); outputs call it 'reference'.
# Usage: BOOK_REF_KEY=<key> python3 -I score_book_accuracy.py <compact.jsonl.gz> <sharp-tracker data/oddsapi/mma dir> <fight_results.csv> <event_details.csv> <out.json>
import sys, gzip, json, glob, csv, re, unicodedata, random, math, datetime as dt, statistics as st, collections
COMPACT, D26, RES, EVD, OUT = sys.argv[1:6]
import os; REF = os.environ['BOOK_REF_KEY']; US4 = ('draftkings', 'fanduel', 'betmgm', 'williamhill_us')
SINGLE = (REF, 'draftkings', 'fanduel', 'betmgm', 'williamhill_us', 'betrivers')
LBL = lambda b: 'reference' if b == REF else b
CANDS = list(SINGLE) + ['us_consensus']; OFFICIAL = 'official'
P = lambda s: dt.datetime.strptime(s[:19].replace('T', ' '), '%Y-%m-%d %H:%M:%S')
def norm(s): return re.sub(r'[^a-z ]', ' ', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).split()
def same(x, y):   # same rule as build_close_official.py
    a, b = norm(x), norm(y); return bool(a and b) and (a == b or a[-1] == b[-1] and a[0][0] == b[0][0])
# ---- odds: per archive event, per book, last pre-start h2h pair (one snapshot) -> no-vig p(home), minutes before
snaps = collections.defaultdict(list)
for l in gzip.open(COMPACT, 'rt'):
    r = json.loads(l); snaps[r['id']].append((r['t'], r['start'], r['home'], r['away'], {k: v['h2h'] for k, v in r['books'].items() if v.get('h2h')}))
for fp in sorted(glob.glob(D26 + '/*.json.gz')):
    try: d = json.load(gzip.open(fp))
    except Exception: continue
    for ev in d.get('data', []):
        bk = {}
        for bm in ev.get('bookmakers', []):
            for m in bm.get('markets', []):
                if m['key'] == 'h2h' and len(m.get('outcomes', [])) == 2:
                    px = {o['name']: o['price'] for o in m['outcomes']}
                    if ev['home_team'] in px and ev['away_team'] in px: bk[bm['key']] = [px[ev['home_team']], px[ev['away_team']]]
        snaps[ev['id']].append((d['timestamp'], ev['commence_time'], ev['home_team'], ev['away_team'], bk))
events = []
for i, S in snaps.items():
    S = [s for s in S if P(s[0]) <= P(s[1])]
    if not S: continue
    S.sort(key=lambda s: s[0]); start = P(S[-1][1]); home, away = S[-1][2], S[-1][3]
    close = {}
    for t, _, h, a, bk in S:
        for b, (ph, pa) in bk.items():
            if ph and pa and ph > 1 and pa > 1:
                ih, ia = 1 / ph, 1 / pa
                if h != home: ih, ia = ia, ih   # guard against a home/away flip inside one id
                close[b] = (ih / (ih + ia), (start - P(t)).total_seconds() / 60)
    if close: events.append(dict(id=i, start=start, home=home, away=away, close=close))
# ---- results
edate = {r['EVENT'].strip(): dt.datetime.strptime(r['DATE'].strip(), '%B %d, %Y') for r in csv.DictReader(open(EVD, encoding='utf-8'))}
fights = []
for r in csv.DictReader(open(RES, encoding='utf-8')):
    ev = r['EVENT'].strip(); o = r['OUTCOME'].strip()
    if ev not in edate or '/' not in o or ' vs. ' not in r['BOUT']: continue
    a, b = [x.strip() for x in r['BOUT'].split(' vs. ', 1)]
    fights.append(dict(event=ev, date=edate[ev], a=a, b=b, out=o, url=r['URL'].strip()))
cand = collections.defaultdict(list); rev = collections.defaultdict(list)
for k, e in enumerate(events):
    for j, f in enumerate(fights):
        if abs((e['start'].date() - f['date'].date()).days) > 1: continue
        if (same(e['home'], f['a']) and same(e['away'], f['b'])) or (same(e['home'], f['b']) and same(e['away'], f['a'])):
            cand[k].append(j); rev[j].append(k)
cov = collections.Counter(); rows = []
for k, js in cand.items():
    if len(js) != 1 or len(rev[js[0]]) != 1: cov['ambiguous'] += 1; continue
    e, f = events[k], fights[js[0]]
    if f['out'] not in ('W/L', 'L/W'): cov['draw_nc'] += 1; continue
    if f['date'].year >= 2027: cov['future'] += 1; continue
    home_is_a = same(e['home'], f['a']) and same(e['away'], f['b'])
    y = 1 if (f['out'] == 'W/L') == home_is_a else 0
    c = e['close']; row = dict(date=f['date'].strftime('%Y-%m-%d'), year=f['date'].year, y=y, p={}, gap={})
    for b in SINGLE:
        if b in c: row['p'][b], row['gap'][b] = c[b]
    us = [c[b][0] for b in US4 if b in c]
    if len(us) >= 2: row['p']['us_consensus'] = st.median(us); row['gap']['us_consensus'] = max(c[b][1] for b in US4 if b in c)
    of = [b for b in US4 + (REF,) if b in c]
    if len(of) >= 2: row['p'][OFFICIAL] = st.median(c[b][0] for b in of); row['gap'][OFFICIAL] = max(c[b][1] for b in of)
    rows.append(row); cov['matched'] += 1
cov['no_official'] = sum(1 for r in rows if OFFICIAL not in r['p'])
eps = 1e-6
ll = lambda p, y: -math.log(min(max(p if y else 1 - p, eps), 1 - eps))
br = lambda p, y: (p - y) ** 2
Z = 1 - 0.05 / 7   # two-sided Bonferroni level for 7 candidates
def boot(diffs_by_date, seed=20261129, B=10000):
    ds = sorted(diffs_by_date); rnd = random.Random(seed); n = sum(len(v) for v in diffs_by_date.values()); out = []
    for _ in range(B):
        s = c = 0
        for _ in ds:
            v = diffs_by_date[ds[rnd.randrange(len(ds))]]; s += sum(v); c += len(v)
        out.append(s / c)
    out.sort(); lo, hi = out[int((1 - Z) / 2 * B)], out[int((1 - (1 - Z) / 2) * B) - 1]; return lo, hi
def compare(rs, cnd):
    m = [r for r in rs if cnd in r['p'] and OFFICIAL in r['p']]
    if not m: return None
    d_ll = [ll(r['p'][cnd], r['y']) - ll(r['p'][OFFICIAL], r['y']) for r in m]
    return dict(n=len(m), ll=st.mean(ll(r['p'][cnd], r['y']) for r in m), ll_off=st.mean(ll(r['p'][OFFICIAL], r['y']) for r in m),
                brier=st.mean(br(r['p'][cnd], r['y']) for r in m), brier_off=st.mean(br(r['p'][OFFICIAL], r['y']) for r in m),
                d_ll=st.mean(d_ll), m=m)
YEARS = [2022, 2023, 2024, 2025, 2026]
def run(rs, label):
    res = {}
    for cnd in CANDS:
        per = {}
        for yv in YEARS:
            c = compare([r for r in rs if r['year'] == yv], cnd)
            if c: c.pop('m'); per[yv] = c
        elig = [yv for yv in YEARS if yv in per and (cnd == 'us_consensus' or per[yv]['n'] >= 200)]
        pooled = compare([r for r in rs if r['year'] in elig], cnd) if len(elig) >= 3 else None
        item = dict(per_year=per, eligible_years=elig)
        if pooled:
            g = collections.defaultdict(list)
            for r in pooled.pop('m'): g[r['date']].append(ll(r['p'][cnd], r['y']) - ll(r['p'][OFFICIAL], r['y']))
            lo, hi = boot(g); pooled['ci'] = [lo, hi]
            wins = [yv for yv in elig if per[yv]['d_ll'] < 0]
            need = 4 if len(elig) >= 5 else len(elig)
            pooled['checks'] = dict(c1_ll_ci_below_zero=hi < 0, c2_years_better=f'{len(wins)}/{len(elig)} (need {need}, 2026 required)',
                                    c2=len(wins) >= need and 2026 in wins, c3_brier_lower=pooled['brier'] < pooled['brier_off'],
                                    c4_gain_ge_0_002=-pooled['d_ll'] >= 0.002)
            pooled['PASS'] = all(v for k, v in pooled['checks'].items() if not k.startswith('c2_'))
        item['pooled'] = pooled; res[LBL(cnd)] = item
    return res
fresh = [r for r in rows if OFFICIAL in r['gap'] and r['gap'][OFFICIAL] <= 180]
# reference book vs US consensus, matched (reported only)
rv = [r for r in rows if REF in r['p'] and 'us_consensus' in r['p']]
ref_vs_us = dict(n=len(rv), ll_ref=st.mean(ll(r['p'][REF], r['y']) for r in rv), ll_us=st.mean(ll(r['p']['us_consensus'], r['y']) for r in rv),
                 brier_ref=st.mean(br(r['p'][REF], r['y']) for r in rv), brier_us=st.mean(br(r['p']['us_consensus'], r['y']) for r in rv))
out = dict(coverage=dict(cov, archive_events=len(events), ufcstats_fights=len(fights)), main=run(rows, 'all'), fresh_3h=run(fresh, 'fresh'),
           fresh_n=len(fresh), ref_vs_us=ref_vs_us, bonferroni_level=Z)
json.dump(out, open(OUT, 'w'), indent=1, default=str)
print('coverage', dict(out['coverage']), 'fresh', len(fresh))
for lab in ('main', 'fresh_3h'):
    print('==', lab)
    for cnd, it in out[lab].items():
        p = it['pooled']
        yrs = ' '.join(f"{yv}:{it['per_year'][yv]['n']}/{it['per_year'][yv]['d_ll']:+.4f}" for yv in YEARS if yv in it['per_year'])
        if p: print(f"{cnd:15s} n={p['n']} ll={p['ll']:.4f} off={p['ll_off']:.4f} d={p['d_ll']:+.4f} ci=[{p['ci'][0]:+.4f},{p['ci'][1]:+.4f}] brier={p['brier']:.4f}/{p['brier_off']:.4f} {p['checks']['c2_years_better']} PASS={p['PASS']} | {yrs}")
        else: print(f"{cnd:15s} not pooled (eligible {it['eligible_years']}) | {yrs}")
print('ref_vs_us', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in ref_vs_us.items()})
