#!/usr/bin/env python3
"""Parse ufcqatar_sim_v41b_output.txt into a JSON of every printed number (no recomputation of engine values)."""
import re, json, sys
txt = open(sys.argv[1]).read()
blocks = re.split(r'\n=+\n  (?=\S[^\n]* vs [^\n]*\n  \S+.*\| \dR \|)', txt)
res = []
for b in blocks[1:]:
    b = b.split('\n' + '=' * 90)[0]
    L = b.splitlines()
    name = L[0].strip()
    a, bb = [x.strip() for x in name.split(' vs ')]
    g = lambda pat, s=b: re.search(pat, s)
    hdr = L[1]
    wc, rounds = re.match(r'\s*(.+?) \| (\d)R', hdr).groups()
    d = {'fight': name, 'a': a, 'b': bb, 'wc': wc, 'rounds': int(rounds), 'header': hdr.strip(),
         'thin': (g(r'THIN SAMPLE: (.+?) \(') or [None, ''])[1]}
    d['p_dec'] = float(g(r'P\(DECISION\): ([\d.]+)%').group(1))
    d['rounds_pct'] = [float(x) for x in re.findall(r'R\d: ([\d.]+)%', g(r'Finish by round:.*').group(0))]
    o = g(r'O1\.5: ([\d.]+)%  U1\.5: ([\d.]+)%  \|  O2\.5: ([\d.]+)%  U2\.5: ([\d.]+)%')
    d['o15'], d['u15'], d['o25'], d['u25'] = map(float, o.groups())
    fa = g(r'P\(' + re.escape(a) + r' finishes\): ([\d.]+)%  \(KO ([\d.]+)% / Sub ([\d.]+)%\)')
    fb = g(r'P\(' + re.escape(bb) + r' finishes\): ([\d.]+)%  \(KO ([\d.]+)% / Sub ([\d.]+)%\)')
    d['a_fin'], d['a_ko'], d['a_sub'] = map(float, fa.groups())
    d['b_fin'], d['b_ko'], d['b_sub'] = map(float, fb.groups())
    d['itd'] = float(g(r'\n     ITD ([\d.]+)%').group(1))
    d['exp_min'] = float(g(r'EXPECTED MINUTES: ([\d.]+)').group(1))
    ss = g(r'SIG STRIKES: .+?: mean ([\d.]+) / median ([\d.]+)   \|   .+?: mean ([\d.]+) / median ([\d.]+)')
    d['a_ss'], d['a_ss_med'], d['b_ss'], d['b_ss_med'] = map(float, ss.groups())
    tds = re.findall(r'TAKEDOWNS (.+?): proj ([\d.]+)  P\(>=1\) (\d+)%  P\(>=2\) (\d+)%  P\(>=3\) (\d+)%', b)
    d['a_td'] = list(map(float, tds[0][1:])); d['b_td'] = list(map(float, tds[1][1:]))
    kd = g(r'P\(SCORES A KD\): .+? (\d+)%   \|   .+? (\d+)%')
    d['a_kd'], d['b_kd'] = map(int, kd.groups())
    d['fav_spread'] = g(r'fav = (.+?):').group(1)
    d['p_fav_35'] = float(g(r'P\(fav -3\.5\) = ([\d.]+)%').group(1))
    ml = g(r'     ' + re.escape(a) + r': ([\d.]+)% \(\s*([+-]?\d+|N/A)\)   \|   ' + re.escape(bb) + r': ([\d.]+)% \(\s*([+-]?\d+|N/A)\)   \[conf (\d+)%')
    d['a_win'], d['b_win'], d['conf'] = float(ml.group(1)), float(ml.group(3)), int(ml.group(5))
    mk = g(r'market \(de-vig\): .+? ([\d.]+)% / .+? ([\d.]+)%  \|  model edge ([+-][\d.]+)pt')
    d['mkt_a'], d['mkt_b'], d['edge_a'] = float(mk.group(1)), float(mk.group(2)), float(mk.group(3))
    arch = g(r'  ARCHIVE\t(.+)').group(1).split('\t')
    d['archive'] = '\t'.join(arch)
    d['a_win_raw'] = float(arch[2])
    res.append(d)
json.dump(res, open(sys.argv[2], 'w'), indent=1)
print(len(res), 'fights parsed')
for d in res:
    s = d['p_dec'] + sum(d['rounds_pct'])
    print(f"{d['fight']:<40} Pdec+R={s:.1f}  win sum={d['a_win']+d['b_win']:.1f}  fin+dec chk A {d['a_fin']<=d['a_win']} B {d['b_fin']<=d['b_win']}  ITD {d['itd']} vs fin sum {d['a_fin']+d['b_fin']:.1f}")
