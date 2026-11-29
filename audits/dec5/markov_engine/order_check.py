#!/usr/bin/env python3
"""Does the staged Dec 5 data block follow the UFC.com order? argv: data_block.py, ufccom_check.md"""
import re, sys
sys.path.insert(0, 'audits/dec5/markov_engine'); import engine_keys as EK
blk, rep = sys.argv[1:3]
want = [tuple(l.split(' vs ')) for l in open(rep).read().split('```')[1].strip().splitlines()]
text = open(blk).read(); B = EK.load_blocks(blk)
print('fights_raw entries:', len(B['fights_raw']), '(empty = order not set yet)')
for blkname in ('ufc_stats', 'kd_stats', 'career_context'):
    keys = list(B[blkname]); got = [(keys[i], keys[i + 1]) for i in range(0, len(keys), 2)]
    print(f'{blkname}: key-pair order == UFC.com order: {got == want}; same pairs: {sorted(got) == sorted(want)}')
num = {}
for m in re.finditer(r'^    "([^"]+)": \{"slpm".*# bout (\d+);', text, re.M): num[m.group(1)] = int(m.group(2))
bad = [(i + 1, a, num.get(a)) for i, (a, b) in enumerate(want) if num.get(a) != i + 1 or num.get(b) != i + 1]
print('ufc_stats "# bout N" comments matching the UFC.com position:', 14 - len(bad), 'of 14; off:', bad)
print('other order-carrying text:', [l.strip()[:90] for l in text.splitlines() if 'DRAFT' in l or 'order' in l.lower()][:6])
