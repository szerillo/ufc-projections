#!/usr/bin/env python3
"""Tests for trio_skeleton.py on a synthetic two-bout fixture (no engine output from a real card).
Run: python3 -I audits/dec5/markov_engine/test_trio_skeleton.py"""
import csv, json, subprocess, sys, tempfile
from pathlib import Path

H = Path(__file__).resolve().parent
ok = 0


def t(name, cond):
    global ok
    assert cond, name
    ok += 1
    print('ok', name)


SIM = '''fights_raw = {
    "Al Alpha vs Bo Beta": {  # OB
        "wc": "Lightweight", "rounds": 5,
        "f1": "5-1-0~120~30.0 years~5ft 10in~70in~Orthodox~--~--~--~--~--~--~--~--~4.0~3.0~+1.0~--~1.0~--~1.0~--~0.5~--~0.0",
        "f2": "3-2-0~60~28.0 years~6ft 0in~72in~Southpaw~--~--~--~--~--~--~--~--~3.0~4.0~-1.0~--~2.0~--~1.0~--~0.5~--~0.0",
    },
    "Cy Gamma vs Di Delta": {  # SYN
        "wc": "Flyweight", "rounds": 3,
        "f1": "1-0-0~15~25.0 years~--~--~--~--~--~--~--~--~--~--~--~3.0~3.0~+0.0~--~0.0~--~0.0~--~0.0~--~0.0",
        "f2": "8-3-0~150~33.0 years~--~--~--~--~--~--~--~--~--~--~--~4.0~3.5~+0.5~--~1.0~--~1.0~--~0.5~--~0.0",
    },
}

ufc_stats = {
    "Al Alpha": {"slpm": 4.0, "str_acc": 0.5, "sapm": 3.0, "str_def": 0.6, "td_avg": 1.0, "td_acc": 0.4, "td_def": 0.7, "sub_avg": 0.2},  # bout 1; 15-2-0; 6 UFC/DWCS bouts
    "Bo Beta": {"slpm": 3.0, "str_acc": 0.4, "sapm": 4.0, "str_def": 0.5, "td_avg": 2.0, "td_acc": 0.3, "td_def": 0.6, "sub_avg": 0.5},  # bout 1; 10-2-0; 5 UFC/DWCS bouts
    "Cy Gamma": {"slpm": 3.0, "str_acc": 0.5, "sapm": 3.0, "str_def": 0.5, "td_avg": 0.0, "td_acc": 0.0, "td_def": 0.5, "sub_avg": 0.0},  # bout 2; 9-0-0; 1 UFC/DWCS bouts
    "Di Delta": {"slpm": 4.0, "str_acc": 0.5, "sapm": 3.5, "str_def": 0.5, "td_avg": 1.0, "td_acc": 0.4, "td_def": 0.6, "sub_avg": 0.4},  # bout 2; 18-3-0; 11 UFC/DWCS bouts
}

kd_stats = {
    "Al Alpha": {"age": 30.0, "ufc_fights": 6},
    "Bo Beta": {"age": 28.0, "ufc_fights": 5},
    "Cy Gamma": {"age": 25.0, "ufc_fights": 1,
        "pre_ufc": {"pre_bouts": 8}},
    "Di Delta": {"age": 33.0, "ufc_fights": 11},
}

market_odds = {
    "Al Alpha vs Bo Beta": {"f1": -200, "f2": 165},
    "Cy Gamma vs Di Delta": {"f1": 150, "f2": -180},
}

career_context = {
    "Al Alpha": {"momentum": 0.0},
    "Bo Beta": {"momentum": 0.0},
    "Cy Gamma": {"momentum": 0.0},
    "Di Delta": {"momentum": 0.0},
}
'''
# Bout 1: dog is the B corner (Bo Beta); bout 2: dog is the A corner (Cy Gamma). All numbers distinct per side.
P = [{'fight': 'Al Alpha vs Bo Beta', 'a': 'Al Alpha', 'b': 'Bo Beta', 'wc': 'Lightweight', 'rounds': 5, 'p_dec': 50.0,
      'rounds_pct': [15.0, 12.0, 10.0, 8.0, 5.0], 'a_fin': 30.0, 'a_ko': 22.0, 'a_sub': 8.0, 'b_fin': 20.0, 'b_ko': 14.0, 'b_sub': 6.0,
      'exp_min': 17.0, 'a_ss': 60.0, 'b_ss': 50.0, 'a_td': [0.8, 40, 15, 5], 'b_td': [1.5, 60, 30, 10],
      'a_win': 62.0, 'b_win': 38.0, 'a_win_raw': 66.0, 'archive': 'Al Alpha vs Bo Beta\t62.0\t66.0\t50.0\t17.0\t15.0\t12.0\t10.0\t8.0\t5.0'},
     {'fight': 'Cy Gamma vs Di Delta', 'a': 'Cy Gamma', 'b': 'Di Delta', 'wc': 'Flyweight', 'rounds': 3, 'p_dec': 40.0,
      'rounds_pct': [25.0, 20.0, 15.0], 'a_fin': 18.0, 'a_ko': 10.0, 'a_sub': 8.0, 'b_fin': 42.0, 'b_ko': 30.0, 'b_sub': 12.0,
      'exp_min': 10.0, 'a_ss': 30.0, 'b_ss': 40.0, 'a_td': [0.2, 15, 2, 0], 'b_td': [1.0, 50, 20, 5],
      'a_win': 35.0, 'b_win': 65.0, 'a_win_raw': 30.0, 'archive': 'Cy Gamma vs Di Delta\t35.0\t30.0\t40.0\t10.0\t25.0\t20.0\t15.0\t0.0\t0.0'}]
DCODE = '| Fighter | Prior UFC/DWCS bouts | Last pre-UFC promotion | Feeder |\n|---|---|---|---|\n| Cy Gamma | 1 | LFA (2025) | minor |\n| Bo Beta | 5 | Bellator | major: exempt |\n'

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / 'sim.py').write_text(SIM); (d / 'parsed.json').write_text(json.dumps(P)); (d / 'mi.md').write_text(DCODE)
    r = subprocess.run([sys.executable, str(H / 'trio_skeleton.py'), 'parsed.json', 'sim.py', 'T', 'Test Card', 'Jan 1, 2027 | X',
                        '--label', 'TEST', '--dcode', 'mi.md'], cwd=d, capture_output=True, text=True)
    t('runs and writes four files', r.returncode == 0 and all((d / f'T{x}').exists() for x in
      ('_V41b_Output.md', '_Raw_Stats.csv', '_V41b_Output.flags.json', '_sheet_inputs.csv')))
    S = list(csv.DictReader(open(d / 'T_sheet_inputs.csv')))
    b1, b2 = S
    t('bout 1: dog is the B corner (longer price), fav the A corner', b1['dog'] == 'Bo Beta' and b1['fav'] == 'Al Alpha')
    t('bout 1: dog KO/SUB come from the B side, not A', (b1['dog P(win by KO)'], b1['dog P(win by SUB)']) == ('14.0', '6.0')
      and (b1['fav P(win by KO)'], b1['fav P(win by SUB)']) == ('22.0', '8.0'))
    t('bout 1: Calc J = dog shrunk win %, raw = 100 - A raw', b1['Calc J dog win % (shrunk)'] == '38.0' and b1['dog win % raw (archive only)'] == '34.0')
    t('bout 1: AP/AQ = DEC share of each side\'s wins, whole numbers', b1['tab AP dog DEC% of wins'] == '47.0' and b1['tab AQ fav DEC% of wins'] == '52.0')
    t('bout 2: dog is the A corner', b2['dog'] == 'Cy Gamma' and (b2['dog P(win by KO)'], b2['dog P(win by DEC)']) == ('10.0', '17.0'))
    t('bout 2: minor-feeder dog gets the D-code note, SYN noted', b2['note'] == 'D-code dog (veto); SYN')
    t('bout 1: a major-feeder dog gets no D-code note', 'D-code' not in b1['note'])
    md = (d / 'T_V41b_Output.md').read_text()
    t('MD ARCHIVE block = parsed archive lines, in order', md.split('```')[1].strip().split('\n') == [p['archive'] for p in P])
    t('MD prose is marked FILL IN; flags file has no grading_window_index',
      'FILL IN' in md and 'grading_window_index' not in (d / 'T_V41b_Output.flags.json').read_text())
# Frozen for Dec 5: C1's compare_dcode_vetoes.py reads this header and the two note strings. A change here is a C1 change.
FROZEN_HEADER = ['fight', 'bout', 'dog', 'fav', 'Calc J dog win % (shrunk)', 'dog win % raw (archive only)', 'fav win % (shrunk)',
                 'fav win % raw', 'tab AP dog DEC% of wins', 'tab AQ fav DEC% of wins', 'dog P(win by DEC)', 'dog P(win by KO)',
                 'dog P(win by SUB)', 'fav P(win by DEC)', 'fav P(win by KO)', 'fav P(win by SUB)', 'P(dec) fight', 'note']
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / 'sim.py').write_text(SIM.replace('{"f1": -200, "f2": 165}', '{"f1": -105, "f2": -115}'))
    (d / 'parsed.json').write_text(json.dumps(P)); (d / 'mi.md').write_text(DCODE)
    r = subprocess.run([sys.executable, str(H / 'trio_skeleton.py'), 'parsed.json', 'sim.py', 'T', 'Test Card', 'Jan 1, 2027 | X',
                        '--label', 'TEST', '--dcode', 'mi.md'], cwd=d, capture_output=True, text=True)
    hdr = next(csv.reader(open(d / 'T_sheet_inputs.csv')))
    t('FROZEN: sheet_inputs header is the 18 columns C1 reads, in order', hdr == FROZEN_HEADER)
    S = list(csv.DictReader(open(d / 'T_sheet_inputs.csv')))
    t('FROZEN: both-minus prices give the note "near pickem (dog -105 / fav -115)"', S[0]['note'] == 'near pickem (dog -105 / fav -115)')
    t('FROZEN: the D-code note is exactly "D-code dog (veto)", joined to others with "; "', S[1]['note'].split('; ')[0] == 'D-code dog (veto)')
print(f'{ok}/{ok} passed')
