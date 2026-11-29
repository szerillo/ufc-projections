#!/usr/bin/env python3
"""Tests for engine_keys.py. Run: python3 -I audits/dec5/markov_engine/test_engine_keys.py (from the repo root)."""
import shutil, sys, tempfile
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import engine_keys as EK  # noqa: E402

R = H.parents[2]
BLOCK = H / 'fn_adesanya_magomedov_data_block.py'
# Official order = UFC.com (audits/dec5/ufccom_check_2026-11-29.md); this branch's DRAFT file still has the old order
OFF = [tuple(l.split(' vs ')) for l in (R / 'audits/dec5/ufccom_check_2026-11-29.md').read_text().split('```')[1].strip().splitlines()]
# The BFO pull as it reads (BFO's own bout order and spellings: "Junyong Park")
BFO = [(('Israel Adesanya', -166), ('Shara Magomedov', 132)), (('Ian Machado Garry', -182), ('Yaroslav Amosov', 145)),
       (('Mario Pinto', -348), ('Serghei Spivac', 258)), (('Islam Dulatov', -177), ('Levan Chokheli', 142)),
       (('Akbar Abdullaev', -308), ('Mairon Santos', 230)), (('Ion Cutelaba', 138), ('Magomed Tuchalov', -175)),
       (('Gabriel Santos', 116), ('Luke Riley', -144)), (('Bruno Silva', 118), ('Jafel Filho', -148)),
       (('Junyong Park', 141), ('Marco Tulio', -178)), (('Mahammadali Osmanli', 105), ('Pavel Andrusca', -127)),
       (('Matthieu Duclos', -146), ('Modestino Rodrigues', 116)), (('Abdul Hussein', -180), ('Hecher Sosa', 143)),
       (('Ivan Gnizditskiy', 102), ('Uran Satybaldiev', -127)), (('Elves Brener', 108), ('Mateusz Rebecki', -134))]
ok = 0


def t(name, cond):
    global ok
    assert cond, name
    ok += 1
    print('ok', name)


B = EK.load_blocks(BLOCK)
t('staged block: 28 fighters, every official name an exact key', not EK.check(B, OFF) and len(B['ufc_stats']) == 28)

mo, probs = EK.fill_market_odds(B, BFO, OFF)
t('fill: all 14 bouts, no problems', len(mo) == 14 and not probs)
t('fill: BFO "Junyong Park" lands on the engine key "Marco Tulio vs JunYong Park", right sides',
  mo.get('Marco Tulio vs JunYong Park') == {'f1': -178, 'f2': 141})
t('fill: flipped BFO order is turned to the key order (Spivac f1)', mo['Serghei Spivac vs Mario Pinto'] == {'f1': 258, 'f2': -348})

feedish = [(('Sergey Spivak', 257), ('Mario Pinto', -335))] + [b for b in BFO if 'Spivac' not in b[1][0]]
mo2, p2 = EK.fill_market_odds(B, feedish, OFF)
t('fill: odds-feed spelling "Sergey Spivak" still joins Serghei Spivac', not p2 and mo2['Serghei Spivac vs Mario Pinto'] == {'f1': 257, 'f2': -335})

no_gs = [b for b in BFO if b[0][0] != 'Gabriel Santos']
mo3, p3 = EK.fill_market_odds(B, no_gs, OFF)
t('fill: Riley vs G. Santos missing from BFO fails loud, Mairon Santos bout is not borrowed',
  'Luke Riley vs Gabriel Santos' not in mo3 and any('Luke Riley vs Gabriel Santos' in p for p in p3)
  and mo3['Mairon Santos vs Akbar Abdullaev'] == {'f1': 230, 'f2': -308})

dup = BFO + [(('Israel Adesanya', -170), ('Shara Magomedov', 140))]
t('fill: two BFO bouts for one engine bout fails loud', any('2 BFO bouts' in p for p in EK.fill_market_odds(B, dup, OFF)[1]))

stray = BFO + [(('Some Fighter', -150), ('Other Fighter', 120))]
t('fill: a BFO bout that joins nothing fails loud', any('joined no engine bout' in p for p in EK.fill_market_odds(B, stray, OFF)[1]))

B4 = {k: dict(v) for k, v in B.items()}
B4['fights_raw'] = {f'{a} vs {b}': {'wc': 'X', 'rounds': 3, 'f1': '', 'f2': ''} for a, b in OFF}
t('check: fights_raw on the official names passes', not EK.check(B4, OFF))
B5 = {k: dict(v) for k, v in B4.items()}
B5['fights_raw'] = {('Marco Tulio vs Junyong Park' if k == 'Marco Tulio vs JunYong Park' else k): v for k, v in B4['fights_raw'].items()}
p5 = EK.check(B5, OFF)
t('check: fights_raw "Junyong Park" (engine would run him on division means) fails and names the block key',
  any('no exact key "Junyong Park"' in p and '"JunYong Park"' in p for p in p5))
B6 = {k: dict(v) for k, v in B4.items()}
B6['market_odds'] = {'Marco Tulio vs Junyong Park': {'f1': -178, 'f2': 141}}
t('check: a market_odds key the engine would never read fails', any('is not a fights_raw key' in p for p in EK.check(B6, OFF)))

with tempfile.TemporaryDirectory() as d:
    p = Path(d) / 'block.py'; shutil.copy(BLOCK, p)
    (Path(d) / 'bfo.txt').write_text(''.join(f'{i}|{a}|{ma:+d}|4|0|x|0|x|-\n{i}|{b}|{mb:+d}|4|0|x|0|x|-\n' for i, ((a, ma), (b, mb)) in enumerate(BFO, 1)))
    rc = EK.main(['fill', str(Path(d) / 'bfo.txt'), str(p), '--official', str(R / 'data/official/2026-12-05.DRAFT.txt')])
    before, after = BLOCK.read_text(), p.read_text()
    a0, z0 = EK._span('\n' + before, 'market_odds'); a1, z1 = EK._span('\n' + after, 'market_odds')
    t('fill CLI: exit 0, and only the market_odds literal changed', rc == 0 and ('\n' + before)[:a0] == ('\n' + after)[:a1] and ('\n' + before)[z0:] == ('\n' + after)[z1:])
    t('fill CLI: written block loads back with 14 bouts', len(EK.load_blocks(p)['market_odds']) == 14)


import re
t_ = t
def _refuses(p):
    try: EK.reorder(p, OFF[:13]); return False
    except SystemExit as e: return 'not on the official list' in str(e)

# --- order (Nov 29): the Duration page numbers bouts in fights_raw order, which must be the official (UFC.com) order
DRAFT_ORDER = OFF[:2] + [OFF[3], OFF[2]] + OFF[4:6] + OFF[7:13] + [OFF[6], OFF[13]]   # the pre-UFC.com DRAFT order
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / 'block.py'; shutil.copy(BLOCK, p)
    EK.reorder(p, DRAFT_ORDER)                       # put the block back into the old order
    t = p.read_text(); a, z = EK._span('\n' + t, 'fights_raw')
    fr = 'fights_raw = {\n' + ''.join(f'    "{x} vs {y}": {{"wc": "X", "rounds": 3, "f1": "", "f2": ""}},\n' for x, y in DRAFT_ORDER) + '}\n'
    p.write_text((('\n' + t)[:a] + fr + ('\n' + t)[z:])[1:])
    t_('check: fights_raw in the old DRAFT order fails on order', any('not in the official order' in q for q in EK.check(EK.load_blocks(p), OFF)))
    before = EK.load_blocks(p)
    EK.reorder(p, OFF); after = EK.load_blocks(p)
    t_('order: same values, fights_raw now official order, check passes',
       {k: dict(v) for k, v in after.items()} == {k: dict(v) for k, v in before.items()} and list(after['fights_raw']) == [f'{x} vs {y}' for x, y in OFF] and not EK.check(after, OFF))
    nums = dict(re.findall(r'^    "([^"]+)": \{"slpm".*# bout (\d+);', p.read_text(), re.M))
    t_('order: every ufc_stats "# bout N" is the official position', all(int(nums[n]) == i + 1 for i, pr in enumerate(OFF) for n in pr))
    t_('order: a fighter not on the list refuses, nothing written', _refuses(p))

# --- orientation (Nov 29): keys may name either corner first (Nov 21 keyed A = underdog); order logic must not care
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / 'block.py'; shutil.copy(BLOCK, p)
    t = p.read_text(); a, z = EK._span('\n' + t, 'fights_raw')
    flip = [(y, x) if i % 2 else (x, y) for i, (x, y) in enumerate(DRAFT_ORDER)]
    fr = 'fights_raw = {\n' + ''.join(f'    "{x} vs {y}": {{"wc": "X", "rounds": 3, "f1": "", "f2": ""}},\n' for x, y in flip) + '}\n'
    p.write_text((('\n' + t)[:a] + fr + ('\n' + t)[z:])[1:])
    t_('check: dog-first keys out of order still fail on order', any('not in the official order' in q for q in EK.check(EK.load_blocks(p), OFF)))
    EK.reorder(p, OFF); after = EK.load_blocks(p)
    t_('order: dog-first keys move into official order, orientation kept, check passes',
       [frozenset(k.split(' vs ')) for k in after['fights_raw']] == [frozenset(x) for x in OFF] and not EK.check(after, OFF)
       and set(after['fights_raw']) == {f'{x} vs {y}' for x, y in flip})

print(f'{ok}/{ok} passed')
