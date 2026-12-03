#!/usr/bin/env python3
"""Tests T1-T5 for compare_dcode_vetoes.py (synthetic C4 sheet_inputs files built from the Nov 27 draft)."""
import csv, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, 'compare_dcode_vetoes.py')
N27 = os.path.join(H, '..', 'odds_draft', 'fn_adesanya_magomedov_odds_dcode.DRAFT.txt')
HDR = ['fight', 'bout', 'dog', 'fav', 'Calc J dog win % (shrunk)', 'dog win % raw (archive only)', 'fav win % (shrunk)', 'fav win % raw',
       'tab AP dog DEC% of wins', 'tab AQ fav DEC% of wins', 'dog P(win by DEC)', 'dog P(win by KO)', 'dog P(win by SUB)',
       'fav P(win by DEC)', 'fav P(win by KO)', 'fav P(win by SUB)', 'P(dec) fight', 'note']
def base():
    rows = {}
    for l in open(N27, encoding='utf-8'):
        if l.startswith('#') or l.startswith('fight|') or not l.strip(): continue
        c = [x.strip() for x in l.split('|')]; r = rows.setdefault(int(c[0]), {'note': []})
        r['dog' if c[5] == 'DOG' else 'fav'] = c[1]
        if c[8].upper().startswith('VETO'): r['note'].append('D-code dog (veto)')
    return rows
def write(rows, d):
    p = os.path.join(d, 'x_sheet_inputs.csv')
    with open(p, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(HDR)
        for n in sorted(rows):
            r = rows[n]; w.writerow([n, f"{r.get('dog','')}_vs_{r['fav']}", r.get('dog', ''), r['fav']] + ['50.0'] * 13 + ['; '.join(r['note']) or ('' if r.get('dog') else 'FILL IN: no market line, so no dog')])
    return p
def run(rows):
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run([sys.executable, '-I', S, N27, write(rows, d)], capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
ok = True
def check(name, cond, out):
    global ok; print(('PASS ' if cond else 'FAIL ') + name); ok &= cond
    if not cond: print(out)
rc, out = run(base()); check('T1 unchanged -> exit 0 SAME', rc == 0 and 'SAME' in out and 'Gnizditskiy' in out, out)
r = base(); r[11] = {'dog': 'Pavel Andrusca', 'fav': 'Mahammadali Osmanli', 'note': ['D-code dog (veto)']}
rc, out = run(r); check('T2 Osmanli flips to favorite -> exit 1, switch + dropped + added', rc == 1 and 'dog switched Mahammadali Osmanli -> Pavel Andrusca' in out and 'Osmanli veto DROPPED' in out and 'Andrusca veto ADDED' in out, out)
r = base(); r[2]['note'] = []
rc, out = run(r); check('T3 Amosov veto removed -> exit 1 DROPPED', rc == 1 and 'Yaroslav Amosov veto DROPPED' in out, out)
r = base(); r[5]['fav'] = 'Akbar Abdulaev'
rc, out = run(r); check('T4 name differs -> exit 2 UNMATCHED', rc == 2 and 'UNMATCHED fight 5' in out, out)
r = base(); r[7] = {'fav': r[7]['fav'], 'note': []}
rc, out = run(r); check('T5 no market line -> exit 2', rc == 2 and 'no dog' in out, out)
sys.exit(0 if ok else 1)
