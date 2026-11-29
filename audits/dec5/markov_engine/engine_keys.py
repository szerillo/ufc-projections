#!/usr/bin/env python3
"""Name-key guard for the Dec 5 V4.1b engine file (and its market_odds fill).

The engine looks every block up by exact name with a default (ufc_stats.get(name, {}), market_odds.get(fight, {}), ...),
so a spelling that differs between blocks does not fail: that fighter quietly runs on division means, or the fight
loses its market comparison. This script makes those joins loud. Engine logic is never touched; only the market_odds
data literal is written, by `fill`.

  python3 engine_keys.py check <sim_or_data_block.py> [--official data/official/2026-12-05.DRAFT.txt]
  python3 engine_keys.py fill  <bfo_odds.txt> <sim_or_data_block.py> --official <list>   # rewrites market_odds only
  python3 engine_keys.py order <sim_or_data_block.py> --official <list>   # moves entries into the official order, renumbers '# bout N'

Exit 0 = every key joins exactly; 1 = a problem is listed; 2 = usage or parse error.
"""
import argparse, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from card_overrides import same as fuzzy_same  # noqa: E402  (Spivak ~ Spivac; Mairon != Gabriel Santos)

BLOCKS = ('fights_raw', 'ufc_stats', 'kd_stats', 'market_odds', 'career_context')


def _span(text, name):
    a = text.index(f'\n{name} = {{') + 1
    return a, text.index('\n}\n', a) + 3


def load_blocks(path):
    """The five data literals, evaluated on their own (no engine code runs)."""
    text = Path(path).read_text()
    out = {}
    for b in BLOCKS:
        a, z = _span('\n' + text, b)
        ns = {}
        exec(compile(('\n' + text)[a:z], f'{path}:{b}', 'exec'), {'__builtins__': {}}, ns)
        out[b] = ns[b]
    return out


def squash(s):
    return re.sub(r'[^a-z]', '', s.lower())


def canon(name, keys):
    """The one key that is this fighter: exact, then case/space/accent-free, then the fuzzy same(). None if 0 or 2+."""
    keys = list(keys)
    for tier in (lambda k: k == name, lambda k: squash(k) == squash(name), lambda k: fuzzy_same(k, name)):
        hit = [k for k in keys if tier(k)]
        if hit:
            return hit[0] if len(hit) == 1 else None
    return None


def official_pairs(path):
    return [tuple(x.strip() for x in l.split('#')[0].split(' vs ')) for l in open(path) if ' vs ' in l.split('#')[0]]


def check(B, official=None):
    probs = []
    fighters = [k for k in B['ufc_stats']]
    for fk in B['fights_raw']:
        names = fk.split(' vs ')
        if len(names) != 2:
            probs.append(f'fights_raw key "{fk}" does not split into two names on " vs "'); continue
        for nm in names:
            for b in ('ufc_stats', 'kd_stats', 'career_context'):
                if nm not in B[b]:
                    c = canon(nm, B[b])
                    probs.append(f'{b}: no exact key "{nm}" (fight "{fk}")' + (f'; the block has "{c}"' if c else '; no close key either'))
    for mk in B['market_odds']:
        if mk not in B['fights_raw'] and B['fights_raw']:
            c = canon(mk.split(' vs ')[0], [k.split(' vs ')[0] for k in B['fights_raw']])
            probs.append(f'market_odds key "{mk}" is not a fights_raw key' + (f' (fights_raw has a bout for "{c}")' if c else ''))
        v = B['market_odds'][mk]
        if not (isinstance(v, dict) and set(v) == {'f1', 'f2'}):
            probs.append(f'market_odds "{mk}" must be {{"f1": ml, "f2": ml}}')
    used = {n for fk in B['fights_raw'] for n in fk.split(' vs ')}
    if B['fights_raw']:
        for b in ('ufc_stats', 'kd_stats', 'career_context'):
            for k in B[b]:
                if k not in used:
                    probs.append(f'{b}: key "{k}" is on no fights_raw bout (spelling differs, or the bout is missing)')
    if official:
        for A, Bn in official:
            for nm in (A, Bn):
                if nm not in fighters:
                    probs.append(f'official list name "{nm}" is not an exact ufc_stats key' + (f' (block has "{canon(nm, fighters)}")' if canon(nm, fighters) else ''))
        if B['fights_raw']:
            order = [frozenset((A, Bn)) for A, Bn in official]   # either corner first (Nov 21 keyed A = underdog)
            got = [frozenset(k.split(' vs ')) for k in B['fights_raw']]
            if got != order and set(got) == set(order):
                probs.append('fights_raw is not in the official order (the Duration page numbers bouts in this order); run `order`')
            want = {f'{A} vs {Bn}' for A, Bn in official} | {f'{Bn} vs {A}' for A, Bn in official}
            for fk in B['fights_raw']:
                if fk not in want:
                    probs.append(f'fights_raw bout "{fk}" is not an official bout under its exact names')
    return probs


def read_bfo(path):
    rows = {}
    for l in open(path):
        p = l.rstrip('\n').split('|')
        if len(p) > 2 and p[0].isdigit():
            rows.setdefault(int(p[0]), []).append((p[1], int(p[2].replace('+', ''))))
    return [r for r in rows.values() if len(r) == 2]


def fill_market_odds(B, bfo_bouts, official):
    """market_odds keyed by the engine's own fight keys (fights_raw if filled, else the official list), joined by canon()."""
    fkeys = list(B['fights_raw']) or [f'{A} vs {Bn}' for A, Bn in official]
    out, probs = {}, []
    for fk in fkeys:
        f1, f2 = fk.split(' vs ')
        hit = []
        for (n1, m1), (n2, m2) in bfo_bouts:
            if canon(n1, [f1]) and canon(n2, [f2]): hit.append({'f1': m1, 'f2': m2})
            elif canon(n1, [f2]) and canon(n2, [f1]): hit.append({'f1': m2, 'f2': m1})
        if len(hit) == 1:
            out[fk] = hit[0]
        else:
            probs.append(f'market_odds "{fk}": {len(hit)} BFO bouts match (need exactly 1)')
    # every BFO fighter must land somewhere, or a spelling is hiding a bout
    for (n1, _), (n2, _) in bfo_bouts:
        if not any(canon(n1, fk.split(' vs ')) and canon(n2, fk.split(' vs ')) for fk in fkeys):
            probs.append(f'BFO bout "{n1} vs {n2}" joined no engine bout')
    return out, probs


def write_market_odds(path, mo, note):
    text = Path(path).read_text()
    a, z = _span('\n' + text, 'market_odds')
    body = 'market_odds = {\n    # ' + note + '\n' + ''.join(f'    "{k}": {{"f1": {v["f1"]}, "f2": {v["f2"]}}},\n' for k, v in mo.items()) + '}\n'
    Path(path).write_text((('\n' + text)[:a] + body + ('\n' + text)[z:])[1:])


def reorder(path, official):
    """Rewrite every data block's entries into the official order (fights_raw/market_odds by bout key, the fighter
    blocks A then B per bout) and renumber ufc_stats "# bout N;" comments. Entry text is moved, never edited."""
    text = '\n' + Path(path).read_text()
    pos = {f'{x} vs {y}': i for i, (A, Bn) in enumerate(official) for x, y in ((A, Bn), (Bn, A))}  # either corner first
    fpos = {n: (i, j) for i, pair in enumerate(official) for j, n in enumerate(pair)}
    for b in BLOCKS:
        a, z = _span(text, b)
        lines = text[a:z].split('\n')
        head, body, tail = lines[0], lines[1:-2], lines[-2:]
        lead, ents, cur = [], [], None
        for l in body:
            m = re.match(r'^    "([^"]+)": \{', l)
            if m: cur = [m.group(1), [l]]; ents.append(cur)
            elif cur is None: lead.append(l)
            else: cur[1].append(l)
        if not ents: continue
        key = (lambda e: pos[e[0]]) if b in ('fights_raw', 'market_odds') else (lambda e: fpos[e[0]])
        missing = [e[0] for e in ents if (e[0] not in pos if b in ('fights_raw', 'market_odds') else e[0] not in fpos)]
        if missing: raise SystemExit(f'{b}: not on the official list, nothing written: {missing}')
        ents.sort(key=key)
        if b == 'ufc_stats':
            for e in ents: e[1][0] = re.sub(r'# bout \d+;', f'# bout {fpos[e[0]][0] + 1};', e[1][0])
        text = text[:a] + '\n'.join([head] + lead + [l for e in ents for l in e[1]] + tail) + text[z:]
    Path(path).write_text(text[1:])


def main(argv=None):
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    c = sp.add_parser('check'); c.add_argument('engine'); c.add_argument('--official')
    f = sp.add_parser('fill'); f.add_argument('bfo'); f.add_argument('engine'); f.add_argument('--official', required=True)
    o = sp.add_parser('order'); o.add_argument('engine'); o.add_argument('--official', required=True)
    a = ap.parse_args(argv)
    try:
        B = load_blocks(a.engine)
    except Exception as e:
        print('PARSE ERROR:', e); return 2
    off = official_pairs(a.official) if a.official else None
    if a.cmd == 'order':
        before = {k: dict(v) for k, v in B.items()}
        reorder(a.engine, off)
        B = load_blocks(a.engine)
        if B != before:
            print('FAIL: values changed while reordering'); return 1
        print('order: every block now follows the official list; values unchanged')
    if a.cmd == 'fill':
        mo, probs = fill_market_odds(B, read_bfo(a.bfo), off)
        if probs:
            print('\n'.join('FAIL ' + p for p in probs)); print('market_odds NOT written'); return 1
        write_market_odds(a.engine, mo, f'4-book median moneylines from {Path(a.bfo).name}, keys joined by engine_keys.py fill')
        B = load_blocks(a.engine)
        print(f'market_odds written: {len(mo)} bouts')
    probs = check(B, off)
    print('\n'.join('FAIL ' + p for p in probs) if probs else
          f'PASS: {len(B["fights_raw"])} fights_raw, {len(B["ufc_stats"])} fighters, {len(B["market_odds"])} market_odds; every key joins exactly')
    return 1 if probs else 0


if __name__ == '__main__':
    sys.exit(main())
