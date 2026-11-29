# Writes the official pre-start close (Sean, Nov 29: US books plus the sharp reference book) into each window card file
# as fights[].close_official = {"p_a": <no-vig win prob for fighters[0]>, "n_books": n, "ref_book": bool, "mins_before": m}.
# Source: grade_window.py's per-bout join of build_close_official.py output. Public files carry no book names.
# Usage: python3 attach_official_close.py <repo> <archdir> <qatar_md> <close.json> <close_official.json>
import sys, io, contextlib, json
REPO = sys.argv[1]
sys.argv = ['g', sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], '/tmp/attach_grade.json', sys.argv[5]]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(__file__.replace('attach_official_close.py', 'grade_window.py')).read(), 'grade_window', 'exec'))
SLUG = {1: 'ufc-331-van-vs-pantoja-2', 2: 'ufc-fight-night-rosas-jr-vs-barcelos', 3: 'ufc-332-silva-vs-wang', 4: 'ufc-fight-night-allen-vs-duncan',
        5: 'ufc-fight-night-buckley-vs-malott', 6: 'ufc-333-volkanovski-vs-evloev', 7: 'ufc-fight-night-moicano-vs-nolan',
        8: 'ufc-vegas-124-cortes-acosta-walker', 9: 'ufc-334-gane-vs-hokit', 10: 'ufc-fight-night-prochazka-vs-stirling'}
tot = 0
for c, slug in SLUG.items():
    p = f'{REPO}/data/cards/{slug}.json'; t = open(p, encoding='utf-8').read(); d = json.loads(t)
    cb = [b for b in bouts if b['card'] == c and not b.get('excluded')]
    n = 0
    for f in d['fights']:
        A, B = f['fighters'][0]['name'], f['fighters'][1]['name']
        hit = [b for b in cb if (same(b['a'], A) and same(b['b'], B)) or (same(b['a'], B) and same(b['b'], A))]
        f.pop('close_official', None)
        if len(hit) != 1 or hit[0].get('close_official') is None: continue
        b = hit[0]; pa = b['close_official'] if same(b['a'], A) else 1 - b['close_official']
        f['close_official'] = {'p_a': round(pa, 4), 'n_books': b['official_n'], 'ref_book': bool(b['official_has_ref']), 'mins_before': b['official_mins']}
        n += 1
    indent = 1 if t.startswith('{\n "') else (2 if t.startswith('{\n  "') else None)
    open(p, 'w', encoding='utf-8').write(json.dumps(d, indent=indent, ensure_ascii=False) + ('\n' if t.endswith('\n') else ''))
    print(c, slug, 'official close on', n, 'of', len(d['fights'])); tot += n
print('total', tot)
