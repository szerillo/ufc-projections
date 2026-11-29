#!/usr/bin/env python3
"""Tests for l5_clean.py on synthetic fixtures shaped like the Dec 5 cases.
Run: python3 -I audits/dec5/markov_engine/test_l5_clean.py"""
import datetime as dt, json, subprocess, sys, tempfile
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import l5_clean as L  # noqa: E402

CARD, EV = dt.date(2026, 12, 5), 'ufc-saudi-arabia-4453'
ok = 0


def t(name, cond):
    global ok
    assert cond, name
    ok += 1
    print('ok', name)


def run(bfo, ufc):
    rows = [L.bfo_row(x) for x in bfo]; bouts = [L.ufc_row(x) for x in ufc]
    l5, drops, flags = L.clean(rows, bouts, EV, CARD)
    return [r['opponent'] for r in l5], {r['opponent']: why[:2] for r, why in drops}, flags


# Adesanya-like: three hypothetical rows on "Unconfirmed Fights", and the card itself
l5, d, f = run([f'{EV}|Dec 5th 2026|Shara M|-163|-178|-157', 'ufc-seattle-1|Mar 29th 2026|Joe Pyfer|-110|-145|-130',
                'unconfirmed-fights-3781|Dec 31st 2025|Sean Strickland|-129|-129|-129', 'unconfirmed-fights-3781|Dec 31st 2025|Khamzat Chimaev|+480|+480|+480'],
               ['Loss|Joe Pyfer|Mar. 28, 2026|UFC'])
t('R1 drops unconfirmed-fights rows; R0 drops the card; the real bout matches 1 day off', l5 == ['Joe Pyfer'] and d == {'Sean Strickland': 'R1', 'Khamzat Chimaev': 'R1', 'Shara M': 'R0'})

# Filho-like: a replacement and a cancelled bout on UFC events
l5, d, f = run(['ufc-vegas-116|Apr 25th 2026|Cody Durden|-400|-715|-549', 'ufc-vegas-116|Apr 25th 2026|Lucas Rocha||n/a|',
                'ufc-3741|Jun 1st 2025|Allan Nascimento|-110|-105|+104', 'ufc-3406|Aug 10th 2024|Allan Nascimento|+180|+165|+165'],
               ['Loss|Cody Durden|Apr. 25, 2026|UFC', 'Loss|Allan Nascimento|May. 31, 2025|UFC'])
t('R2 drops a replacement and a cancelled bout; the rematch date within 2 days is kept', l5 == ['Cody Durden', 'Allan Nascimento'] and d == {'Lucas Rocha': 'R2', 'Allan Nascimento': 'R2'})

# G. Santos / Abdullaev-like: one bout listed twice, two spellings or two event pages a day apart
l5, d, f = run(['ufc-3415|Sep 7th 2024|Yizha|-298|-290|-250', 'ufc-3415|Sep 7th 2024|Zha Yi|-225|-275|-275',
                'dana-4359|Sep 16th 2026|Ednilson Barros|-2200|-2200|-2200', 'dwcs-week-6|Sep 15th 2026|Ednilson Santos|-800|-5000|-2000'],
               ['Win|Yizha|Sep. 07, 2024|UFC', 'Win|Ednilson Santos|Sep. 15, 2026|DWCS'])
t('R2 keeps one row per UFCStats bout, the closer name (Zha Yi and Ednilson Barros dropped)',
  sorted(l5) == ['Ednilson Santos', 'Yizha'] and set(d) == {'Zha Yi', 'Ednilson Barros'})

# a duplicate listed in the other order (the farther name first) still keeps the closer one
l5, d, f = run(['dana-4359|Sep 16th 2026|Ednilson Barros|-2200|-2200|-2200', 'dwcs-week-6|Sep 16th 2026|Ednilson Santos|-800|-5000|-2000'],
               ['Win|Ednilson Santos|Sep. 15, 2026|DWCS'])
t('R2 duplicate: the closer name wins whatever the row order', l5 == ['Ednilson Santos'] and set(d) == {'Ednilson Barros'})

# Bruno Silva-like: a namesake's UFC bout on the same BFO page
l5, d, f = run(['ufc-315|May 10th 2025|Marc Andre Barriault|+110|+130|+145', 'ufc-3684|Jun 8th 2025|Joshua van|+240|+450|+525'],
               ['Loss|Joshua Van|Jun. 07, 2025|UFC'])
t('R2 drops a namesake bout that is not on this fighter\'s UFCStats record', l5 == ['Joshua van'] and d == {'Marc Andre Barriault': 'R2'})

# Magomedov-like: non-UFC row mid-run after a UFC win
l5, d, f = run(['ufc-1|Jun 27th 2026|Michel Pereira|-300|-435|-350', 'hype-fc-4003|Dec 30th 2025|Arman Tsarukyan|+300|+500|+500',
                'ufc-3592|Feb 1st 2025|Michael Page|+100|-220|-188'],
               ['Win|Michel Pereira|Jun. 27, 2026|UFC', 'Win|Marc-Andre Barriault|Jul. 26, 2025|UFC', 'Loss|Michael Page|Feb. 01, 2025|UFC'])
t('R4 drops a non-UFC row inside the run after a UFC win', 'Arman Tsarukyan' not in l5 and d == {'Arman Tsarukyan': 'R4'})
t('MISSING flags a UFCStats bout in the L5 span that BFO lacks', any(x.startswith('MISSING Marc-Andre Barriault') for x in f))

# G. Santos-like: non-UFC row mid-run after a UFC loss is kept and flagged
l5, d, f = run(['ufc-3415|Sep 7th 2024|Yizha|-298|-290|-250', 'wow-fc-3207|Mar 2nd 2024|Pepe Torres|+240|+375|+375',
                'ufc-228|Jun 24th 2023|David Onama|-235|-235|-210'],
               ['Win|Yizha|Sep. 07, 2024|UFC', 'Loss|David Onama|Jun. 24, 2023|UFC'])
t('R4 keeps a non-UFC row after a UFC loss and flags CHECK', 'Pepe Torres' in l5 and any(x.startswith('CHECK') for x in f))

# R3: a non-UFC bout listed twice, a day apart; the priced row is kept
l5, d, f = run(['oktagon-1|Feb 10th 2024|John Palaiologos||n/a|', 'oktagon-2|Feb 11th 2024|John Palaiologos|-350|-500|-500'], [])
t('R3 keeps the priced row of a non-UFC bout listed twice', len(l5) == 1 and l5 == ['John Palaiologos'] and list(d.values()) == ['R3'])

# Osmanli / Gnizditskiy-like: nothing usable
l5, d, f = run([f'{EV}|Dec 5th 2026|Pavel Andrusca|+254|+110|+122'], ['Loss|Ilimbek Akylbek|Sep. 26, 2026|UFC'])
t('NONE plus MISSING when BFO has no history but UFCStats has a bout', l5 == [] and 'NONE' in f and any('Ilimbek Akylbek' in x for x in f))
l5, d, f = run(['ufc-1|Mar 29th 2026|Joe Pyfer|-110|-145|-130'], ['Loss|Joe Pyfer|Mar. 28, 2026|UFC'])
t('SHORT when fewer than 3 rows remain', f == ['SHORT'])

# CLI: Park-like merge of a stub page and the full page, keyed to the UFCStats spelling
with tempfile.TemporaryDirectory() as d_:
    d_ = Path(d_)
    (d_ / 'stub.txt').write_text(f'#Junyong Park\n{EV}|Dec 5th 2026|Marco Tulio|+157|+140|+150\nufc-321|Oct 25th 2025|Ikram Aliskerov|+285|+140|+190\n')
    (d_ / 'full.txt').write_text('#Junyong Park (full page)\nufc-1|Jun 21st 2025|Ismail Naurdiev|-225|-190|-175\nufc-2|Oct 13th 2024|Brad Tavares|-175|-240|-225\n'
                                 'ufc-3|Dec 10th 2023|Andre Muniz|-250|-205|-182\n')
    (d_ / 'ufc.txt').write_text('#JunYong Park\nLoss|Ikram Aliskerov|Oct. 25, 2025|UFC\nWin|Ismail Naurdiev|Jun. 21, 2025|UFC\n'
                                'Win|Brad Tavares|Oct. 12, 2024|UFC\nLoss|Andre Muniz|Dec. 09, 2023|UFC\n')
    r = subprocess.run([sys.executable, '-I', str(H / 'l5_clean.py'), str(d_ / 'stub.txt'), str(d_ / 'full.txt'), '--ufcstats', str(d_ / 'ufc.txt'),
                        '--event', EV, '--date', '2026-12-05'], capture_output=True, text=True)
    out = json.loads(r.stdout)['Junyong Park']
    t('CLI merges two BFO pages for one fighter and matches "JunYong Park" on UFCStats',
      r.returncode == 0 and out['ufcstats_name'] == 'JunYong Park' and [x['opponent'] for x in out['l5']] == ['Ikram Aliskerov', 'Ismail Naurdiev', 'Brad Tavares', 'Andre Muniz'] and out['flags'] == [])
print(f'{ok}/{ok} passed')
