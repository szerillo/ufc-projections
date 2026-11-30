# Option 2 / 3 split of the locked 10-card grade (C4, Nov 30 2026).
# Runs the locked grade_window.py (sha256 225e7147..., MANIFEST) VERBATIM, then calls its own block() on cards 9-10
# (forward: projections committed before the first fight) and summarises the D-code shadow by group.
# No grading code is new: every number comes from functions in grade_window.py. It also checks that the same run
# reproduces the locked out.json byte for byte, and refuses to write if it does not.
# Usage (from analysis/markov_grading_2026-11-29): python3 -I forward_9_10/run_forward.py <ufc-projections> forward_9_10/out_forward.json
import sys, json, io, contextlib, os, tempfile, hashlib
repo, outp = sys.argv[1:3]
src = open('grade_window.py', 'rb').read()
assert hashlib.sha256(src).hexdigest().startswith('225e7147'), 'grade_window.py is not the locked script'
tmp = os.path.join(tempfile.mkdtemp(), 'out_full.json')
sys.argv = ['grade_window.py', repo, 'arch', 'UFC_FN_Prochazka_vs_Stirling_V41b_Output.md', '../model_review_2026-11-24/close.json', tmp, 'close_official.json']
ns = {'__name__': 'locked'}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'grade_window.py', 'exec'), ns)
if json.load(open(tmp)) != json.load(open('out.json')): sys.exit('STOP: this run does not reproduce the locked out.json')
R, use, block = ns['R'], ns['use'], ns['block']
def dsum(lst):
    g = [d for d in lst if d['won'] is not None]
    return dict(n=len(g), w=sum(d['won'] for d in g), units=round(sum(d['pl'] for d in g), 2), list=lst)
dc = R['dcode_shadow']['list']
O = {'note': 'forward = cards 9-10 (projections committed before the first fight); retro = cards 1-8 (added after the fights)',
     'forward_cards9_10': block([b for b in use if b['card'] >= 9], 'cards 9-10'),
     'retro_cards1_8': R['cards1_8'],
     'dcode_forward': dsum([d for d in dc if d['card'] >= 9]), 'dcode_retro': dsum([d for d in dc if d['card'] <= 8]),
     'flags_forward': R['flags'],
     'gtd_mkt_forward_excl_c10_b11': ns['summarize']([b for b in use if b['card'] >= 9 and not (b['card'] == 10 and 'Lorenz' in b['a'] + b['b'])], ['pdec', 'mkt_gtd'], 'went_dist')}
json.dump(O, open(outp, 'w'), indent=1, default=str)
print('reproduced locked out.json; forward fights', O['forward_cards9_10']['ml_all'][0], '| retro', O['retro_cards1_8']['ml_all'][0],
      '| D-code fwd %d-%d %+.2fu, retro %d-%d %+.2fu' % (O['dcode_forward']['w'], O['dcode_forward']['n'] - O['dcode_forward']['w'], O['dcode_forward']['units'],
      O['dcode_retro']['w'], O['dcode_retro']['n'] - O['dcode_retro']['w'], O['dcode_retro']['units']))
