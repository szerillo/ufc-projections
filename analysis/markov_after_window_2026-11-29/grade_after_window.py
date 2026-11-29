#!/usr/bin/env python3
"""After-window grader (C4, Nov 29 2026): grades every Markov card after the locked 10-card window.

The locked window grader (analysis/markov_grading_2026-11-29/grade_window.py, out.json b3b3e083) is unchanged. This
companion grades the cards outside the window: manifest cards whose card file has no grading_window_index, or one
above 10. It uses the same sources and rules as the grading page's "After the window" section, so the page can be
checked against a locked output:
  - result: the card file's own result if it has a winner, else the Fight Form event bout (matched by name);
  - void for win %: no contest, draw, or no winner; went the distance: decision or draw (no contest excluded);
  - win % Brier on non-void fights with an official close (fights[].close_official.p_a), shrunk and raw;
  - P(dec) and market GTD Brier on fights with a distance result and both prices;
  - flags (ml_flags, duration_flags; real + lean) and D-code vetoes settled at the card's listed odds, 1u each,
    void on no contest or draw.
Also reports a card-clustered bootstrap interval for shrunk minus close (4000 draws, seed 20261127, the window's
settings) and the pre-set small-sample minimum (100 fights with an official close) the page uses.

  python3 -I grade_after_window.py --repo <checkout> --out <out.json>
"""
import argparse, datetime as dt, json, random, re, unicodedata
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

MIN_N = 100


def nm(x):  # the page's nm(): lower case, accents dropped, letters and spaces only
    s = unicodedata.normalize('NFD', (x or '').lower())
    return re.sub(r'[^a-z ]', '', s).strip()


def same_fighter(a, b):
    A, B = nm(a).split(' '), nm(b).split(' ')
    return A[-1] == B[-1] or nm(a) == nm(b)


def is_winner(w, x, other):
    W = nm(w or '')
    if not W: return False
    if W == nm(x): return True
    if other and W == nm(other): return False
    return same_fighter(W, x)


def settle(odds, win):
    if win is None: return 0.0
    return (odds / 100 if odds > 0 else 100 / -odds) if win else -1.0


def event_for(R, date):
    idx = json.loads((R / 'form/data/index.json').read_text()); t0 = dt.date.fromisoformat(date)
    for e in idx.get('events', []) + idx.get('upcoming', []):
        if e.get('date') and abs((dt.date.fromisoformat(e['date']) - t0).days) <= 1:
            return json.loads((R / 'form/data/events' / f"{e['slug']}.json").read_text())
    return None


def result(f, ev):
    if f.get('result') and f['result'].get('winner'): return dict(f['result'])
    if not ev: return None
    a, b = [x['name'] for x in f['fighters']]
    x = next((x for x in ev.get('fights', []) if (same_fighter(x['a']['name'], a) and same_fighter(x['b']['name'], b))
              or (same_fighter(x['a']['name'], b) and same_fighter(x['b']['name'], a))), None)
    r = (x or {}).get('result') or {}
    if not r.get('kind'): return None
    m = r.get('method') or ''
    meth = 'NC' if r['kind'] == 'nc' else 'DRAW' if r['kind'] == 'draw' else 'DEC' if 'Decision' in m else 'SUB' if 'Sub' in m else 'KO' if 'KO' in m else m
    return {'winner': x[r['winner']]['name'] if r.get('winner') else None, 'method': meth, 'round': r.get('round')}


def opp(C, x):
    f = next((y for y in C['fights'] if y['order'] == x['fight_order']), None)
    if not f: return None
    side = x.get('side') or ''
    n = [y for y in f['fighters'] if not same_fighter(y['name'], side)]
    if len(n) == 1: return n[0]['name']
    m = [y for y in f['fighters'] if nm(y['name']) != nm(side)]
    return m[0]['name'] if not n and len(m) == 1 else None


def r4(x):  # half-up to 4 places after a 10-place round, as the page (toFixed) and the window grader print ties
    return None if x is None else float(Decimal(str(round(x, 10))).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP))


def brier(xs): return r4(sum(xs) / len(xs)) if xs else None


def boot(rows, k1, k2, n=4000, seed=20261127):
    cards = sorted({r['card'] for r in rows})
    if len(cards) < 2: return None  # an interval needs 2+ cards
    by = {c: [r for r in rows if r['card'] == c] for c in cards}; rnd = random.Random(seed); ds = []
    for _ in range(n):
        s = [r for c in (rnd.choice(cards) for _ in cards) for r in by[c]]
        ds.append(sum((r[k1] - r['won']) ** 2 - (r[k2] - r['won']) ** 2 for r in s) / len(s))
    ds.sort(); return [r4(ds[int(0.025 * n)]), r4(ds[int(0.975 * n)])]


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--repo', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args(argv); R = Path(a.repo)
    man = json.loads((R / 'data/manifest.json').read_text())
    tagged = [c['slug'] for c in man['cards'] if (lambda g: isinstance(g, int) and 1 <= g <= 10)(json.loads((R / 'data/cards' / f"{c['slug']}.json").read_text()).get('grading_window_index'))]
    if len(tagged) != 10:  # without the 10 window tags every graded card would be counted as "after the window"
        print(f'CANNOT RUN: {len(tagged)} card files carry grading_window_index 1-10 (need 10). Run on a tree with c4/grading-launch merged.')
        return 2
    rows, flags, vets, cards = [], [], [], []
    for c in man['cards']:
        C = json.loads((R / 'data/cards' / f"{c['slug']}.json").read_text()); g = C.get('grading_window_index')
        if isinstance(g, int) and 1 <= g <= 10: continue  # locked window card
        ev = event_for(R, C['date']); any_ = False
        res = {f['order']: result(f, ev) for f in C['fights']}
        for f in C['fights']:
            r = res[f['order']]
            if not r: continue
            any_ = True; A, B = f['fighters'][0], f['fighters'][1]
            void = r['method'] in ('NC', 'DRAW') or not r['winner']
            won = None if void else (1 if is_winner(r['winner'], A['name'], B['name']) else 0)
            dist = None if r['method'] == 'NC' else (1 if r['method'] in ('DEC', 'DRAW') else 0)
            co = (f.get('close_official') or {}).get('p_a'); d = f.get('duration') or {}
            rows.append({'card': C['slug'], 'bout': f['bout'], 'void': void, 'won': won, 'dist': dist, 'method': r['method'],
                         'shrunk': A['model_win_shrunk'] / 100 if A.get('model_win_shrunk') is not None else None,
                         'raw': A['model_win_raw'] / 100 if A.get('model_win_raw') is not None else None, 'close': co,
                         'pdec': d['p_dec'] / 100 if d.get('p_dec') is not None else None,
                         'gtd': d['market_gtd_devig'] / 100 if d.get('market_gtd_devig') is not None else None})
        if any_: cards.append(C['slug'])
        for x in C.get('ml_flags') or []:
            r = res.get(x['fight_order'])
            if not r: continue
            v = r['method'] in ('NC', 'DRAW')
            flags.append({'card': C['slug'], 'kind': 'ML', 'conf': x.get('confidence'), 'pnl': settle(x['market_odds'], None if v else is_winner(r['winner'], x['side'], opp(C, x)))})
        for x in C.get('duration_flags') or []:
            r = res.get(x['fight_order'])
            try: o = int(str(x.get('market_price')).replace('+', '').replace('−', '-'))
            except ValueError: o = None
            if not r or o is None: continue
            v = r['method'] in ('NC', 'DRAW')
            flags.append({'card': C['slug'], 'kind': 'GTD', 'conf': x.get('confidence'), 'pnl': settle(o, None if v else r['method'] == 'DEC')})
        for x in C.get('vetoes') or []:
            r = res.get(x['fight_order'])
            if not r or x.get('market_odds') is None: continue
            v = r['method'] in ('NC', 'DRAW'); w = (not v) and is_winner(r['winner'], x['side'], opp(C, x))
            vets.append({'card': C['slug'], 'pnl': settle(x['market_odds'], None if v else w), 'won': w})
    ok = [r for r in rows if not r['void']]; cx = [r for r in ok if r['close'] is not None and r['shrunk'] is not None]
    rx = [r for r in cx if r['raw'] is not None]; dx = [r for r in rows if r['dist'] is not None and r['pdec'] is not None and r['gtd'] is not None]
    live = [x for x in flags if x['conf'] in ('real', 'lean')]
    ncards = lambda xs: len({x['card'] for x in xs})
    out = {
        'cards': cards, 'n_cards': len(cards), 'n_fights_graded': len(ok), 'min_n_for_colour': MIN_N, 'below_min': len(cx) < MIN_N,
        'win_official': {'n': len(cx), 'cards': ncards(cx), 'shrunk': brier([(r['shrunk'] - r['won']) ** 2 for r in cx]),
                         'close_official': brier([(r['close'] - r['won']) ** 2 for r in cx]),
                         'shrunk_minus_close_ci': boot(cx, 'shrunk', 'close')},
        'win_official_raw': {'n': len(rx), 'cards': ncards(rx), 'raw': brier([(r['raw'] - r['won']) ** 2 for r in rx]),
                             'close_official': brier([(r['close'] - r['won']) ** 2 for r in rx])},
        'pdec_gtd': {'n': len(dx), 'cards': ncards(dx), 'pdec': brier([(r['pdec'] - r['dist']) ** 2 for r in dx]),
                     'mkt_gtd': brier([(r['gtd'] - r['dist']) ** 2 for r in dx])},
        'flags': {'n': len(live), 'cards': ncards(live), 'w': sum(x['pnl'] > 0 for x in live), 'l': sum(x['pnl'] < 0 for x in live),
                  'units': round(sum(x['pnl'] for x in live), 2)},
        'vetoes': {'n': len(vets), 'cards': ncards(vets), 'w': sum(x['won'] for x in vets), 'units': round(sum(x['pnl'] for x in vets), 2)},
        'bouts': rows,
    }
    Path(a.out).write_text(json.dumps(out, indent=1) + '\n')
    s = out['win_official']; print(f"after-window: {out['n_cards']} card(s), {out['n_fights_graded']} graded fights, {s['n']} with an official close"
                                   + (f"; shrunk {s['shrunk']:.4f} vs close {s['close_official']:.4f}" if s['n'] else '')
                                   + (f" (below the pre-set {MIN_N}: too few to judge alone)" if out['below_min'] else ''))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
