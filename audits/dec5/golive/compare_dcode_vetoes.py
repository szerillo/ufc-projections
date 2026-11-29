#!/usr/bin/env python3
"""Friday sheet step: compare the D-code veto list in C4's Tue/Wed sheet_inputs paste file with the Nov 27 odds draft.

usage: python3 -I compare_dcode_vetoes.py <odds_dcode.txt (Nov 27)> <*_sheet_inputs.csv (C4, Tue/Wed)>

Nov 27 file: pipe table with columns fight|fighter|...|no-vig %|dog|...|D-code; a veto row has D-code starting "VETO".
C4 file: CSV with columns fight, bout, dog, fav, ..., note; a veto row's note contains "D-code dog (veto)".
Matching is on full fighter names, never surname alone. Prints every bout whose dog or veto changed.
Exit 0: same veto list and same dog on every bout. Exit 1: a flip (veto added or dropped, or the dog switched sides);
these are flags for Sean, not blockers. Exit 2: bad or unmatched input (a name in one file and not the other).
"""
import csv, sys

def die(msg):
    print(msg); sys.exit(2)

def nov27(path):
    dogs, vetoes, novig, fights = {}, set(), {}, []
    for l in open(path, encoding='utf-8'):
        if l.startswith('#') or l.startswith('fight|') or not l.strip(): continue
        c = [x.strip() for x in l.rstrip('\n').split('|')]
        if len(c) != 9: die(f'bad row in {path}: {l!r}')
        n, name, side, dcode = int(c[0]), c[1], c[5], c[8]
        novig[name] = float(c[4]); fights.append((n, name))
        if side == 'DOG': dogs[n] = name
        if dcode.upper().startswith('VETO'): vetoes.add(name)
    pairs = {}
    for n, name in fights: pairs.setdefault(n, []).append(name)
    return pairs, dogs, vetoes, novig

def c4(path):
    dogs, vetoes, pick, bouts = {}, set(), set(), {}
    for r in csv.DictReader(open(path, encoding='utf-8', newline='')):
        if not r.get('dog'):
            die(f"bout {r.get('bout')!r} has no dog in {path} (FILL IN row); fix the market line first")
        n = int(r['fight']); dogs[n] = r['dog']; bouts[n] = {r['dog'], r['fav']}
        if 'D-code dog (veto)' in (r.get('note') or ''): vetoes.add(r['dog'])
        if 'near pickem' in (r.get('note') or ''): pick.add(n)
    return bouts, dogs, vetoes, pick

def main(a, b):
    pairs, d27, v27, nv = nov27(a)
    bouts, dnow, vnow, pick = c4(b)
    if set(pairs) != set(bouts):
        print(f'UNMATCHED fight numbers: Nov 27 {sorted(set(pairs) - set(bouts))}, sheet_inputs {sorted(set(bouts) - set(pairs))}'); return 2
    bad = [n for n in pairs if set(pairs[n]) != bouts[n]]
    if bad:
        for n in bad: print(f'UNMATCHED fight {n}: Nov 27 {sorted(pairs[n])} vs sheet_inputs {sorted(bouts[n])}')
        return 2
    flips = []
    for n in sorted(pairs):
        was, now = d27.get(n), dnow[n]
        if was != now: flips.append(f'fight {n}: dog switched {was} -> {now}')
        for name in pairs[n]:
            if (name in v27) != (name in vnow):
                flips.append(f"fight {n}: {name} veto {'DROPPED' if name in v27 else 'ADDED'}")
    close = [f'{n} ({" vs ".join(pairs[n])})' for n in sorted(pairs)
             if n in pick or any(45 <= nv[x] <= 55 for x in pairs[n])]
    print(f'Nov 27 vetoes ({len(v27)}): {", ".join(sorted(v27))}')
    print(f'Tue/Wed vetoes ({len(vnow)}): {", ".join(sorted(vnow))}')
    print('near pick\'em (either file): ' + (', '.join(close) or 'none'))
    if flips:
        print('FLIP (flag for Sean before the sheet paste; veto only, never a reason to bet the other side):')
        for f in flips: print('  ' + f)
        return 1
    print('SAME: veto list and dog side unchanged on all %d bouts' % len(pairs)); return 0

if __name__ == '__main__':
    if len(sys.argv) != 3: die(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
