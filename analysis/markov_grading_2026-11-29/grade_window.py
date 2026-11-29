# Markov V4.1b grading window: card 10 grade plus the running record for cards 1-10.
# Same method as the cards 1-8 audit (Markov_Accuracy_Audit_2026-11-11): ARCHIVE lines (pre-registered,
# published before the card) vs UFCStats results; ML Brier shrunk / raw / close; P(dec) Brier vs the
# card doc's market GTD (de-vigged at sim time) and vs the pre-start close GTD.
# Close = locked close.json (audit-locks 4880836c, model review Nov 24): US books only, last bot pull
# before the bout's scheduled start, multiplicative de-vig per book, median, 2+ books.
# Also: the frozen k lock (k_ML 0.10 shrunk, k_GTD 0.25, cards 9-18) interim read, 8+ candidates at
# zero stake, and the structured flags / D-code vetoes on cards 9-10. Nothing in the model or registry changes.
# Usage: python3 grade_window.py <repo> <archdir> <qatar_final_md> <close.json> <out.json> [close_official.json]
import json, re, sys, random, unicodedata, statistics as st, datetime as dt
REPO, ARCH, QMD, CLOSE, OUT = sys.argv[1:6]  # optional argv[6]: close_official.json
EV = ['2026-09-19-ufc-331-van-vs-pantoja-2', '2026-09-26-ufc-fight-night-rosas-jr-vs-barcelos',
      '2026-10-03-ufc-332-silva-vs-wang', '2026-10-10-ufc-fight-night-allen-vs-duncan',
      '2026-10-17-ufc-fight-night-buckley-vs-malott', '2026-10-24-ufc-333-volkanovski-vs-evloev',
      '2026-10-31-ufc-fight-night-moicano-vs-nolan', '2026-11-07-ufc-fight-night-cortes-acosta-vs-walker',
      '2026-11-14-ufc-334-gane-vs-hokit', '2026-11-21-ufc-fight-night-prochazka-vs-stirling']
MD = {5: REPO + '/markov/UFC_FN_Buckley_vs_Malott_V41b_Output.md', 7: REPO + '/markov/UFC_FN_Moicano_vs_Nolan_V41b_Output.md',
      8: REPO + '/markov/UFC_FN_CortesAcosta_vs_Walker_V41b_Output.md', 9: REPO + '/markov/UFC_334_Gane_vs_Hokit_V41b_Output.md',
      10: QMD}
TXT = {1: 'c01_ufc331', 2: 'c02_rosas', 3: 'c03_ufc332', 4: 'c04_allen', 6: 'c06_ufc333'}
CARDJSON = {9: 'ufc-334-gane-vs-hokit', 10: 'ufc-fight-night-prochazka-vs-stirling'}
EXCLUDE = {('Melissa Amaya', 'Valesca Machado')}  # opponent changed (audit exclusion)

ALIAS = {'assu': 'asu', 'gato': 'gatto', 'darya': 'daria', 'zheleznyakova': 'zhelezniakova', 'lourenco': 'lorenco',
         'kunitskaya': 'santos', 'kalinn': 'khaos', 'heili': 'alatengheili', 'alateng': ''}
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return [ALIAS.get(t, t) for t in re.sub(r"[^a-z ]", ' ', s).split() if t not in ('jr', 'iii', 'ii') and ALIAS.get(t, t)]
def same(x, y):
    a, b = norm(x), norm(y)
    return bool(a and b) and (a[-1] == b[-1] or set(a) & set(b) and (a[-1] in b or b[-1] in a) or a == b or ' '.join(a) in ' '.join(b) or ' '.join(b) in ' '.join(a))
def parse_md(path):
    t = open(path, encoding='utf-8').read()
    arch = re.search(r'## ARCHIVE[^\n]*\n(?:[^\n]*\n)*?```\n(.*?)```', t, re.S).group(1).strip().splitlines()
    rows = [l.split('\t') for l in arch]
    sec = t[t.index('P(DECISION)'):]
    tab = [l for l in sec.splitlines() if l.startswith('|')][2:]
    gtd = []
    for l in tab:
        c = [x.strip() for x in l.strip('|').split('|')]
        if len(c) < 3: break
        m = re.match(r'^\**([0-9.]+)', c[2]); gtd.append(float(m.group(1)) if m else None)
        if len(gtd) == len(rows): break
    return rows, gtd
def load_card(i):
    if i in TXT:
        rows = [l.rstrip('\n').split('\t') for l in open(f'{ARCH}/{TXT[i]}.tsv') if not l.startswith('#')]
        gtd = [None if x == 'NA' else float(x) for x in open(f'{ARCH}/{TXT[i]}.gtd').read().split()]
    else:
        rows, gtd = parse_md(MD[i])
    assert len(rows) == len(gtd), (i, len(rows), len(gtd))
    out = []
    for r, g in zip(rows, gtd):
        a, b = r[0].split(' vs ')
        if i == 1: sh, raw, pdec = float(r[1]), None, float(r[2])
        else: sh, raw, pdec = float(r[1]), float(r[2]), float(r[3])
        out.append(dict(card=i, a=a.strip(), b=b.strip(), shrunk=sh / 100, raw=None if raw is None else raw / 100,
                        pdec=pdec / 100, mkt_gtd=None if g is None else g / 100))
    return out
close = json.load(open(CLOSE))
def find_close(i, a, b):
    d0 = dt.date.fromisoformat(EV[i - 1][:10]); ok = {str(d0), str(d0 + dt.timedelta(days=1))}
    hits = []
    for r in close:
        if r['sched'][:10] not in ok: continue
        if same(r['a'], a) and same(r['b'], b): hits.append((r, False))
        elif same(r['a'], b) and same(r['b'], a): hits.append((r, True))
    hits.sort(key=lambda h: ('ml_pa' not in h[0], h[0].get('ml_mins_before') or 1e9))
    if not hits: return None, False, None
    g = next((h for h in hits if 'gtd' in h[0]), None)
    return hits[0][0], hits[0][1], g
# Official basis from Nov 29 (Sean): US books plus the sharp reference book (build_close_official.py)
OFFICIAL = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
def find_official(i, a, b):
    d0 = dt.date.fromisoformat(EV[i - 1][:10]); ok = {str(d0), str(d0 + dt.timedelta(days=1))}
    hits = []
    for r in OFFICIAL:
        if r['start'][:10] not in ok: continue
        if same(r['a'], a) and same(r['b'], b): hits.append((r['p_a'], r))
        elif same(r['a'], b) and same(r['b'], a): hits.append((1 - r['p_a'], r))
    if len(hits) != 1: return None
    p, r = hits[0]; return (p, r['n'], r['mins_before'], 'REF' in r['books'])
bouts = []
for i in range(1, 11):
    ev = json.load(open(f'{REPO}/form/data/events/{EV[i - 1]}.json'))
    for x in load_card(i):
        if (x['a'], x['b']) in EXCLUDE: x['excluded'] = 'opponent changed'; bouts.append(x); continue
        f = next((f for f in ev['fights'] if same(f['a']['name'], x['a']) and same(f['b']['name'], x['b'])), None)
        flip = False
        if f is None:
            f = next((f for f in ev['fights'] if same(f['a']['name'], x['b']) and same(f['b']['name'], x['a'])), None); flip = True
        assert f is not None, (i, x['a'], x['b'])
        res = f['result']; x['method'] = res['method']; x['round'] = res['round']
        x['went_dist'] = 1 if res['method'].lower().startswith('decision') else 0
        x['a_won'] = None if res['kind'] != 'win' else int((res['winner'] == 'a') != flip)
        cu = find_official(i, x['a'], x['b'])
        if cu:
            x['close_official'] = cu[0]; x['official_n'] = cu[1]; x['official_mins'] = cu[2]; x['official_has_ref'] = cu[3]
        fc = ((f.get('odds') or {}).get('close') or {}).get('p')
        if fc is not None: x['close_all'] = (1 - fc) if flip else fc  # Fight Form pre-start close, all books in the feed (site basis)
        c, cf, g = find_close(i, x['a'], x['b'])
        if c and 'ml_pa' in c:
            x['close_pa'] = (1 - c['ml_pa']) if cf else c['ml_pa']
            x['best_a'], x['best_b'] = (c['best_b'], c['best_a']) if cf else (c['best_a'], c['best_b'])
        if g: x['close_gtd'] = g[0]['gtd']  # GTD yes-prob is side-symmetric
        bouts.append(x)
def brier(p, y): return (p - y) ** 2
def profit(odds, won): return (odds / 100 if odds > 0 else 100 / -odds) if won else -1.0
def summarize(sel, keys, yk):
    rows = [b for b in sel if b.get(yk) is not None and all(b.get(k) is not None for k in keys)]
    return len(rows), {k: round(st.mean(brier(b[k], b[yk]) for b in rows), 4) for k in keys} if rows else {}
def boot_diff(sel, k1, k2, yk, n=4000, seed=20261127):
    rows = [b for b in sel if b.get(yk) is not None and b.get(k1) is not None and b.get(k2) is not None]
    cards = sorted(set(b['card'] for b in rows))
    if len(cards) < 2: return None
    by = {c: [brier(b[k1], b[yk]) - brier(b[k2], b[yk]) for b in rows if b['card'] == c] for c in cards}
    rnd = random.Random(seed); ds = []
    for _ in range(n):
        s = [v for c in (rnd.choice(cards) for _ in cards) for v in by[c]]; ds.append(st.mean(s))
    ds.sort(); return [round(ds[int(.05 * n)], 4), round(ds[int(.95 * n)], 4)]
R = {'n_bouts_archived': len(bouts)}
use = [b for b in bouts if not b.get('excluded')]
for b in use:
    if 'close_pa' in b: b['kml'] = b['close_pa'] + 0.10 * (b['shrunk'] - b['close_pa'])
    if b.get('mkt_gtd') is not None: b['kgtd'] = b['mkt_gtd'] + 0.25 * (b['pdec'] - b['mkt_gtd'])
def block(sel, label):
    o = {}
    o['ml_all'] = summarize(sel, ['shrunk'], 'a_won')
    o['ml_close'] = summarize(sel, ['shrunk', 'close_pa'], 'a_won')
    o['ml_raw_close'] = summarize(sel, ['shrunk', 'raw', 'close_pa'], 'a_won')
    o['ml_shrunk_minus_close_ci'] = boot_diff(sel, 'shrunk', 'close_pa', 'a_won')
    o['ml_raw_minus_close_ci'] = boot_diff(sel, 'raw', 'close_pa', 'a_won')
    # Basis B: all-book close (the site's Fight Form close), matched sets
    o['allbook_ml_close'] = summarize(sel, ['shrunk', 'close_all'], 'a_won')
    o['allbook_ml_raw_close'] = summarize(sel, ['shrunk', 'raw', 'close_all'], 'a_won')
    o['allbook_shrunk_minus_close_ci'] = boot_diff(sel, 'shrunk', 'close_all', 'a_won')
    o['allbook_raw_minus_close_ci'] = boot_diff(sel, 'raw', 'close_all', 'a_won')
    o['ml_all_raw'] = summarize(sel, ['shrunk', 'raw'], 'a_won')
    # Basis C (official from Nov 29): US books plus the sharp reference book
    o['official_ml_close'] = summarize(sel, ['shrunk', 'close_official'], 'a_won')
    o['official_ml_raw_close'] = summarize(sel, ['shrunk', 'raw', 'close_official'], 'a_won')
    o['official_shrunk_minus_close_ci'] = boot_diff(sel, 'shrunk', 'close_official', 'a_won')
    o['official_raw_minus_close_ci'] = boot_diff(sel, 'raw', 'close_official', 'a_won')
    fr = [b for b in sel if b.get('close_official') is not None and b['official_mins'] <= 180]
    o['official_fresh3h_ml_close'] = summarize(fr, ['shrunk', 'close_official'], 'a_won')
    o['official_fresh3h_ci'] = boot_diff(fr, 'shrunk', 'close_official', 'a_won')
    o['official_with_ref_book'] = sum(1 for b in sel if b.get('official_has_ref') and b.get('a_won') is not None)
    o['gtd_mkt'] = summarize(sel, ['pdec', 'mkt_gtd'], 'went_dist')
    o['gtd_mkt_ci'] = boot_diff(sel, 'pdec', 'mkt_gtd', 'went_dist')
    o['gtd_close'] = summarize(sel, ['pdec', 'close_gtd'], 'went_dist')
    o['gtd_close_ci'] = boot_diff(sel, 'pdec', 'close_gtd', 'went_dist')
    o['went_dist'] = [sum(b['went_dist'] for b in sel), len(sel)]
    o['mean_pdec'] = round(st.mean(b['pdec'] for b in sel), 4)
    m = [b for b in sel if b.get('mkt_gtd') is not None]
    o['mean_pdec_vs_mkt_on_priced'] = [len(m), round(st.mean(b['pdec'] for b in m), 4), round(st.mean(b['mkt_gtd'] for b in m), 4), sum(b['went_dist'] for b in m)]
    return o
R['card10'] = block([b for b in use if b['card'] == 10], 'card 10')
R['card9'] = block([b for b in use if b['card'] == 9], 'card 9')
R['cards1_10'] = block(use, 'cards 1-10')
R['cards1_8'] = block([b for b in use if b['card'] <= 8], 'cards 1-8')
R['per_card'] = {c: {'ml': summarize([b for b in use if b['card'] == c], ['shrunk', 'close_pa'], 'a_won'),
                     'gtd': summarize([b for b in use if b['card'] == c], ['pdec', 'mkt_gtd'], 'went_dist'),
                     'dist': [sum(b['went_dist'] for b in use if b['card'] == c), sum(1 for b in use if b['card'] == c)]} for c in range(1, 11)}
# Frozen k lock, cards 9-18 (interim, cards 9-10 only; pass bar needs the full window and 8+ 12-point flags)
fw = [b for b in use if b['card'] >= 9]
R['klock_interim'] = {'ml': summarize(fw, ['kml', 'close_pa'], 'a_won'), 'gtd': summarize(fw, ['kgtd', 'mkt_gtd'], 'went_dist')}
def gtd_bucket(sel, lo, hi):
    r = [b for b in sel if b.get('mkt_gtd') is not None and lo <= (b['pdec'] - b['mkt_gtd']) * 100 < hi]
    return dict(n=len(r), went=sum(b['went_dist'] for b in r), mkt=round(st.mean(b['mkt_gtd'] for b in r), 3) if r else None,
                model=round(st.mean(b['pdec'] for b in r), 3) if r else None,
                roi_fair=round(st.mean(profit((100 / b['mkt_gtd'] - 100) if b['mkt_gtd'] <= .5 else -100 * b['mkt_gtd'] / (1 - b['mkt_gtd']), b['went_dist']) for b in r), 3) if r else None,
                bouts=[f"c{b['card']} {b['a'].split()[-1]}-{b['b'].split()[-1]} {round((b['pdec']-b['mkt_gtd'])*100,1)} {'DEC' if b['went_dist'] else 'fin'}" for b in r])
R['klock_gtd_buckets'] = {'cards9_10': {'12plus': gtd_bucket(fw, 12, 999), '8to12': gtd_bucket(fw, 8, 12)},
                          'cards1_10': {'12plus': gtd_bucket(use, 12, 999), '8to12': gtd_bucket(use, 8, 12), 'minus8': gtd_bucket(use, -999, -8)}}
# 8+ ML candidates at zero stake: shrunk vs close, either side, priced at the close best price for that side
def ml_cands(sel):
    out = []
    for b in sel:
        if b.get('close_pa') is None or b['a_won'] is None: continue
        g = (b['shrunk'] - b['close_pa']) * 100
        if abs(g) < 8: continue
        side_a = g > 0; odds = b['best_a'] if side_a else b['best_b']; won = b['a_won'] if side_a else 1 - b['a_won']
        out.append(dict(card=b['card'], side=b['a'] if side_a else b['b'], gap=round(abs(g), 1), odds=odds, won=won, pl=round(profit(odds, won), 3)))
    return out
for lab, sel in (('cards9_10', fw), ('cards1_10', use), ('card10', [b for b in use if b['card'] == 10])):
    c = ml_cands(sel); R['ml8_' + lab] = dict(n=len(c), w=sum(x['won'] for x in c), units=round(sum(x['pl'] for x in c), 2),
                                             roi=round(sum(x['pl'] for x in c) / len(c), 3) if c else None, list=c if lab != 'cards1_10' else None)
# Structured flags and vetoes (cards 9 and 10 card JSON, written from the pre-card MD)
fl = {}
for c, slug in CARDJSON.items():
    d = json.load(open(f'{REPO}/data/cards/{slug}.json')); cb = [b for b in bouts if b['card'] == c]
    def bout(order): return cb[order - 1]
    recs = []
    for f in d['ml_flags']:
        b = bout(f['fight_order']); side_a = same(f['side'], b['a'])
        won = None if b.get('a_won') is None else (b['a_won'] if side_a else 1 - b['a_won'])
        recs.append(dict(kind='ML', fight=f['fight_order'], side=f['side'], odds=f.get('market_odds'), conf=f.get('confidence'),
                         edge=f.get('edge_pts'), won=won, pl=None if won is None or f.get('market_odds') is None else round(profit(f['market_odds'], won), 3)))
    for f in d['duration_flags']:
        b = bout(f['fight_order']); o = int(str(f['market_price']).replace('+', '')) if f.get('market_price') else None
        recs.append(dict(kind='GTD', fight=f['fight_order'], side=f['title'], odds=o, conf=f.get('confidence'), won=b['went_dist'],
                         pl=None if o is None else round(profit(o, b['went_dist']), 3)))
    for v in d['vetoes']:
        b = bout(v['fight_order']); side_a = same(v['side'], b['a'])
        won = None if b.get('a_won') is None else (b['a_won'] if side_a else 1 - b['a_won'])
        recs.append(dict(kind='VETO-' + v['code'], fight=v['fight_order'], side=v['side'], odds=v.get('market_odds'), won=won,
                         pl=None if won is None else round(profit(v['market_odds'], won), 3)))
    fl[c] = recs
R['flags'] = fl
R['card10_bouts'] = [{k: b.get(k) for k in ('a', 'b', 'shrunk', 'raw', 'close_pa', 'a_won', 'method', 'round', 'pdec', 'mkt_gtd', 'close_gtd', 'went_dist')} for b in bouts if b['card'] == 10]
R['coverage'] = {c: dict(n=sum(1 for b in use if b['card'] == c), close=sum('close_pa' in b for b in use if b['card'] == c),
                         raw=sum(b['raw'] is not None for b in use if b['card'] == c), mkt_gtd=sum(b.get('mkt_gtd') is not None for b in use if b['card'] == c),
                         close_gtd=sum('close_gtd' in b for b in use if b['card'] == c), draws=sum(b['a_won'] is None for b in use if b['card'] == c)) for c in range(1, 11)}
R['no_close'] = [f"c{b['card']} {b['a']} vs {b['b']}" for b in use if b['card'] >= 3 and 'close_pa' not in b]
json.dump(R, open(OUT, 'w'), indent=1, default=str)
print(json.dumps({k: R[k] for k in ('card10', 'card9', 'cards1_10', 'cards1_8', 'coverage')}, indent=0, default=str))
# D-code shadow record, all 10 cards. Cards 5, 7-10 from the card JSON vetoes; cards 2-4 and 6 from each card doc's
# "D-code vetoes/flags" line and sheet input table (dog listed odds). Card 1 listed no D-code dog. Amaya is excluded (opponent changed).
HAND = {2: [('Ilimbek Akylbek Uulu', 228)], 3: [('Alden Coria', 124), ('Lucas Armand', 440), ('Bruce Whitehead', 615)],
        4: [('Otari Tanzilovi', 188), ('Allen Frye Jr.', 258)], 6: [('Losene Keita', 115), ('Colby Thicknesse', 410), ('Noah Gugnon', 130)]}
JS = {5: 'ufc-fight-night-buckley-vs-malott', 7: 'ufc-fight-night-moicano-vs-nolan', 8: 'ufc-vegas-124-cortes-acosta-walker', 9: 'ufc-334-gane-vs-hokit', 10: 'ufc-fight-night-prochazka-vs-stirling'}
dc = []
for c in range(1, 11):
    cb = [b for b in bouts if b['card'] == c]
    lst = HAND.get(c, [])
    if c in JS: lst = [(v['side'], v['market_odds']) for v in json.load(open(f'{REPO}/data/cards/{JS[c]}.json'))['vetoes'] if v['code'] == 'D']
    for side, o in lst:
        b = next(b for b in cb if same(side, b['a']) or same(side, b['b']))
        if b.get('excluded'): continue
        won = None if b.get('a_won') is None else (b['a_won'] if same(side, b['a']) else 1 - b['a_won'])
        dc.append(dict(card=c, side=side, odds=o, won=won, pl=None if won is None else round(profit(o, won), 3)))
g = [d for d in dc if d['won'] is not None]
R['dcode_shadow'] = dict(n=len(g), w=sum(d['won'] for d in g), units=round(sum(d['pl'] for d in g), 2), roi=round(sum(d['pl'] for d in g) / len(g), 3), list=dc)
json.dump(R, open(OUT, 'w'), indent=1, default=str)
print('DCODE', {k: R['dcode_shadow'][k] for k in ('n', 'w', 'units', 'roi')})
for d in dc: print(d)
