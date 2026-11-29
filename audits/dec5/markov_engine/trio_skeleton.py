#!/usr/bin/env python3
"""Skeleton of the weekly trio (analysis MD, Raw_Stats CSV, flags JSON) from the engine output alone.

Numbers come only from parse_out.py's JSON, the engine file's data blocks and its market_odds; nothing is
recomputed from the engine. Every prose section (mechanisms, vetoes, D-code, 5R rule, props, MANUAL INPUTS) is a
FILL IN marker for the hand step. The flags JSON never carries grading_window_index.

  python3 trio_skeleton.py <parsed.json> <sim.py> <stem> <title> <date line> [--label DRYRUN] [--dcode MANUAL_INPUTS.md]

Also writes <stem>_sheet_inputs.csv (Sean's paste: Calculator J dog win % shrunk, Main Card / Prelims AP and AQ
decision shares), in the Nov 21 column layout. Dog = the side with the longer market price, chosen per bout, so it
does not matter which corner the fight key names first (the Nov 21 builder assumed A = dog). With --dcode, a dog
listed as a minor feeder in that file's D-code table gets the note "D-code dog (veto)".
"""
import csv, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine_keys as EK  # noqa: E402  (same folder on the staging branch; copied next to this file in a sandbox)

parsed, sim, stem, title, dateline = sys.argv[1:6]
label = sys.argv[sys.argv.index('--label') + 1] if '--label' in sys.argv else ''
P = json.load(open(parsed)); B = EK.load_blocks(sim); text = open(sim).read()
SHORT = {'Light Heavyweight': 'LHW', 'Heavyweight': 'HW', 'Middleweight': 'MW', 'Welterweight': 'WW', 'Lightweight': 'LW',
         'Featherweight': 'FW', 'Bantamweight': 'BW', 'Flyweight': 'FLW'}
last = lambda n: n.split()[-1]
fmt = lambda o: f'+{o}' if o > 0 else f'{o}'
imp = lambda o: (-o / (-o + 100)) if o < 0 else 100 / (o + 100)


def record(name):
    m = re.search(rf'^    "{re.escape(name)}": {{"slpm".*?# bout \d+; ([\d-]+(?: \(\d+ NC\))?);', text, re.M)
    return m.group(1) if m else ''


def ob_tape(fight, side):
    raw = B['fights_raw'][fight]['f1' if side == 0 else 'f2'].split('~')
    return raw[3], raw[4], raw[5]          # height, reach, stance as Oddsbreaker prints them ('--' on SYN rows)


rows, srows, drows, arch = [], [], [], []
for i, r in enumerate(P, 1):
    a, b, fight = r['a'], r['b'], r['fight']
    syn = 'SYN' in (re.search(r'"' + re.escape(fight) + r'": \{  # (\w+)', text) or [None, ''])[1]
    mo = B['market_odds'].get(fight, {})
    dog = None
    if mo:
        dog = 0 if mo['f1'] > mo['f2'] else 1
    win = (r['a_win'], r['b_win']); raw = (r['a_win_raw'], 100 - r['a_win_raw']); fin = (r['a_fin'], r['b_fin'])
    dec = [round(100 * (w - f) / w) if w else 0 for w, f in zip(win, fin)]
    names = (a, b)
    if dog is None:
        srows.append(f'| {i} | (no line) | | | {last(a)} {dec[0]}% | {last(b)} {dec[1]}% | FILL IN |')
    else:
        o = mo['f1'] if dog == 0 else mo['f2']
        tags = ' [SYN]' if syn else ''
        srows.append(f'| {i} | {last(names[dog])} ({fmt(o)}){tags} | {win[dog]:.1f}% | {raw[dog]:.1f}% | {dec[dog]}% | '
                     f'{last(names[1 - dog])} {dec[1 - dog]}% | FILL IN |')
    gtd = ''  # market GTD comes from the BFO props pull (step 2); left blank in the skeleton
    rd = r['rounds_pct'] + [0.0] * (5 - len(r['rounds_pct']))
    drows.append(f"| {last(a)}-{last(b)} ({SHORT.get(r['wc'], r['wc'])} {r['rounds']}R) | {r['p_dec']} | {gtd} | | "
                 + ' | '.join(f'{x}' for x in rd) + f" | {r['exp_min']} |")
    arch.append(r['archive'])
    for side, nm in enumerate(names):
        u = B['ufc_stats'].get(nm, {}); k = B['kd_stats'].get(nm, {})  # no UFCStats row: cells left blank
        h, rch, st = ob_tape(fight, side)
        thin = (k.get('ufc_fights', 0) or 0) <= 3
        dq = '; '.join(x for x in ('SYN' if syn else '', 'THIN SAMPLE' if thin else '', '§1d' if 'pre_ufc' in k else '') if x) or 'OK'
        side_lbl = '' if dog is None else ('Dog' if side == dog else 'Fav')
        mkt = '' if not mo else fmt(mo['f1'] if side == 0 else mo['f2'])
        rows.append({'Fight#': i, 'Fighter': nm, 'Side': side_lbl, 'WeightClass': r['wc'], 'Rounds': r['rounds'],
                     'Age': k.get('age', ''), 'Height': h if h != '--' else '', 'Reach': rch.replace('in', '') if rch != '--' else '',
                     'Stance': st if st != '--' else '', 'CareerRecord': record(nm),
                     'SLpM': u.get('slpm', ''), 'SApM': u.get('sapm', ''), 'StrAcc': u.get('str_acc', ''), 'StrDef': u.get('str_def', ''), 'TDAvg': u.get('td_avg', ''),
                     'TDAcc': u.get('td_acc', ''), 'TDDef': u.get('td_def', ''), 'SubAvg': u.get('sub_avg', ''),
                     'ModelWin%Shrunk': win[side], 'ModelWin%Raw': raw[side], 'MarketOdds': mkt, 'Pdec%': r['p_dec'],
                     'ProjSS': r['a_ss'] if side == 0 else r['b_ss'], 'ProjTD': (r['a_td'] if side == 0 else r['b_td'])[0],
                     'DataQuality': (f'{label}; ' if label else '') + dq})

tag = f' | {label}' if label else ''
md = [f'# {title}, V4.1b MARKOV OUTPUT',
      f'**{dateline} | V4.1b + §1d | 100K sims | market-blind | dual shrunk/RAW archived | seed PYTHONHASHSEED=0{tag}**',
      f'{len(P)} bouts in the official (UFC.com) order. FILL IN: card note, SYN and THIN SAMPLE disclosures.', '',
      '## SHEET INPUT TABLE: DOG WIN % + DECISION SHARE OF EACH FIGHTER\'S WINS', '',
      '| Fight | Underdog | Dog Win % (shrunk) | Dog Win % (raw sim) | Dog DEC% of wins | Fav DEC% of wins | Flags |',
      '|---|---|---|---|---|---|---|', *srows, '',
      '## 1. P(DECISION) + ROUND DISTRIBUTION', '',
      '| Fight | P(dec) | Mkt GTD (devig) | Gap | R1 | R2 | R3 | R4 | R5 | ExpMin |', '|---|---|---|---|---|---|---|---|---|---|', *drows, '',
      '**5R rule check:** FILL IN (needs the BFO GTD and O4.5 props).', '**Duration flags (8+ points, with mechanism):** FILL IN.', '',
      '## 2-7. KEY PROPS', '', 'FILL IN', '', '## 8. ML (weight 0.15; 8+ points + mechanism; sheet rules v4.7)', '', 'FILL IN', '',
      '## MANUAL INPUTS', '', 'FILL IN (carry over audits/dec5/markov_engine/MANUAL_INPUTS.md)', '',
      '## FIGHT BY FIGHT (first prelim to main event)', '', 'FILL IN', '',
      '## ARCHIVE (paste block: fight, P(A) shrunk, P(A) RAW, P(dec), exp_min, R1-R5)', '', '```', *arch, '```', '']
Path(f'{stem}_V41b_Output.md').write_text('\n'.join(md))
with open(f'{stem}_Raw_Stats.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
minor = set()
if '--dcode' in sys.argv:
    for l in open(sys.argv[sys.argv.index('--dcode') + 1]):
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) == 4 and c[3].startswith('minor'): minor.add(c[0])
with open(f'{stem}_sheet_inputs.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['fight', 'bout', 'dog', 'fav', 'Calc J dog win % (shrunk)', 'dog win % raw (archive only)', 'fav win % (shrunk)', 'fav win % raw',
                'tab AP dog DEC% of wins', 'tab AQ fav DEC% of wins', 'dog P(win by DEC)', 'dog P(win by KO)', 'dog P(win by SUB)',
                'fav P(win by DEC)', 'fav P(win by KO)', 'fav P(win by SUB)', 'P(dec) fight', 'note'])
    for i, r in enumerate(P, 1):
        mo = B['market_odds'].get(r['fight'], {})
        if not mo:
            w.writerow([i, r['fight']] + [''] * 15 + ['FILL IN: no market line, so no dog']); continue
        side = {'a': (r['a'], r['a_win'], r['a_win_raw'], r['a_fin'], r['a_ko'], r['a_sub']),
                'b': (r['b'], r['b_win'], 100 - r['a_win_raw'], r['b_fin'], r['b_ko'], r['b_sub'])}
        dk, fk = ('a', 'b') if mo['f1'] > mo['f2'] else ('b', 'a')
        (dn, dw, dr, dfin, dko, dsub), (fn, fw, fr, ffin, fko, fsub) = side[dk], side[fk]
        note = []
        if dn in minor: note.append('D-code dog (veto)')
        if re.search(r'"' + re.escape(r['fight']) + r'": \{  # SYN', text): note.append('SYN')
        if mo['f1'] < 0 and mo['f2'] < 0: note.append(f"near pickem (dog {fmt(max(mo['f1'], mo['f2']))} / fav {fmt(min(mo['f1'], mo['f2']))})")
        w.writerow([i, r['fight'], dn, fn, f'{dw:.1f}', f'{dr:.1f}', f'{fw:.1f}', f'{fr:.1f}',
                    f'{round(100 * (dw - dfin) / dw):.1f}' if dw else '', f'{round(100 * (fw - ffin) / fw):.1f}' if fw else '',  # whole-number shares, Nov 21 layout
                    f'{dw - dfin:.1f}', f'{dko:.1f}', f'{dsub:.1f}', f'{fw - ffin:.1f}', f'{fko:.1f}', f'{fsub:.1f}', f"{r['p_dec']:.1f}", '; '.join(note)])
Path(f'{stem}_V41b_Output.flags.json').write_text(json.dumps(
    {'_doc': f'{label} skeleton: flags, vetoes and prop notes are hand work (FILL IN).', 'duration_flags': [], 'ml_flags': [],
     'vetoes': [], 'prop_notes': [], 'notes_extra': []}, indent=1) + '\n')
print(f'skeleton trio written for {len(P)} bouts: {stem}_V41b_Output.md, _Raw_Stats.csv, _V41b_Output.flags.json, _sheet_inputs.csv')
