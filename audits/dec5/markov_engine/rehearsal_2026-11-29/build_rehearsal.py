#!/usr/bin/env python3
"""REHEARSAL ONLY (Nov 29): fill fights_raw in sim.py from the Oddsbreaker pull + SYN rows, in UFC.com order.
SYN rows (bouts the app has not posted) use only the staged UFCStats blocks: UFC record and minutes from the kd_stats
comment, age from kd_stats, SLpM/SApM/TD from ufc_stats; every other field is '--' (the engine reads '--' as 0)."""
import re, sys
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import engine_keys as EK
SIM = 'sim.py'
ORDER = [("Israel Adesanya", "Shara Magomedov", "Middleweight", 5), ("Ian Machado Garry", "Yaroslav Amosov", "Welterweight", 5),
         ("Levan Chokheli", "Islam Dulatov", "Welterweight", 3), ("Serghei Spivac", "Mario Pinto", "Heavyweight", 3),
         ("Mairon Santos", "Akbar Abdullaev", "Lightweight", 3), ("Magomed Tuchalov", "Ion Cutelaba", "Light Heavyweight", 3),
         ("Luke Riley", "Gabriel Santos", "Featherweight", 3), ("Bruno Silva", "Jafel Filho", "Flyweight", 3),
         ("Uran Satybaldiev", "Ivan Gnizditskiy", "Light Heavyweight", 3), ("Marco Tulio", "JunYong Park", "Middleweight", 3),
         ("Pavel Andrusca", "Mahammadali Osmanli", "Bantamweight", 3), ("Modestino Rodrigues", "Matthieu Duclos", "Middleweight", 3),
         ("Abdul Hussein", "Hecher Sosa", "Bantamweight", 3), ("Mateusz Rebecki", "Elves Brener", "Lightweight", 3)]
ob, cur = {}, None
for l in open('ob_2026-11-29.txt'):
    m = re.match(r'\[Option \d+\] (.+)$', l.strip())
    if m: cur = m.group(1); ob[cur] = {}; continue
    if l[:2] in ('A:', 'B:'): ob[cur][l[0]] = '~'.join(x.strip() for x in l[3:].strip().split(' ; '))
B = EK.load_blocks(SIM); text = open(SIM).read()
def syn(name):
    L = text.splitlines(); ka = next(i for i, l in enumerate(L) if l.startswith('kd_stats = {'))
    i = next(j for j in range(ka, len(L)) if L[j].startswith(f'    "{name}": {{'))
    com = ' '.join(L[i:i + 2])  # UFC debut (no prior bouts): no match, record 0-0 and 0 minutes
    m = re.search(r'(\d+) bouts, ([\d.]+) min.*?finW (\d+)/(\d+), finL (\d+)/(\d+)', com)
    w, l_ = (int(m.group(4)), int(m.group(6))) if m else (0, 0); mins = float(m.group(2)) if m else 0.0
    u, k = B['ufc_stats'][name], B['kd_stats'][name]
    f = ['--'] * 25
    f[0], f[1], f[2] = f'{w}-{l_}-0', f'{mins:.0f}', f"{k['age']} years"
    f[14], f[15], f[16] = f"{u['slpm']}", f"{u['sapm']}", f"{u['slpm'] - u['sapm']:+.1f}"
    f[17], f[18], f[19], f[20], f[22], f[24] = f"{round(u['td_acc'] * 100)}%", f"{u['td_avg'] / 3:.1f}", f"{round(u['td_def'] * 100)}%", '0.0', '0.0', '0.0'
    return '~'.join(f)
fr, src = {}, {}
for a, b, wc, r in ORDER:
    k = f'{a} vs {b}'
    if k in ob: f1, f2, src[k] = ob[k]['A'], ob[k]['B'], 'OB'
    else: f1, f2, src[k] = syn(a), syn(b), 'SYN'
    fr[k] = (wc, r, f1, f2)
body = 'fights_raw = {\n    # REHEARSAL Nov 29: Oddsbreaker app Dec 5 tab (9 posted) + SYN rows for the 5 not posted; UFC.com order\n' + ''.join(
    f'    "{k}": {{  # {src[k]}\n        "wc": "{wc}", "rounds": {r},\n        "f1": "{f1}",\n        "f2": "{f2}",\n    }},\n' for k, (wc, r, f1, f2) in fr.items()) + '}\n'
a0, z0 = EK._span('\n' + text, 'fights_raw')
open(SIM, 'w').write((('\n' + text)[:a0] + body + ('\n' + text)[z0:])[1:])
print({s: sum(1 for v in src.values() if v == s) for s in ('OB', 'SYN')}, [k for k, v in src.items() if v == 'SYN'])
