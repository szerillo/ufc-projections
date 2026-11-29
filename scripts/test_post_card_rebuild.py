#!/usr/bin/env python3
"""Synthetic tests for post_card_rebuild.py (temp tree; nothing real is read). Dec 5 dry run, Nov 29 2026."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
N = F = 0
def check(name, ok):
    global N, F
    N += 1; F += not ok; print(('PASS ' if ok else 'FAIL ') + name)

def tree(t, status, date='2026-12-05'):
    os.makedirs(f'{t}/form/data/events'); os.makedirs(f'{t}/data')
    ev = {'name': 'T', 'slug': f'{date}-t', 'date': date, 'status': status,
          'fights': [{'n': 1, 'a': {'name': 'Ana Silva'}, 'b': {'name': 'Bea Costa'}, 'result': None},
                     {'n': 2, 'a': {'name': 'Cid Santos'}, 'b': {'name': 'Dan Moura'}, 'result': None}]}
    json.dump(ev, open(f'{t}/form/data/events/{date}-t.json', 'w'), separators=(',', ':'))
    up = [{'slug': f'{date}-t', 'date': date}] if status == 'upcoming' else []
    json.dump({'events': [] if up else [{'slug': f'{date}-t', 'date': date}], 'upcoming': up}, open(f'{t}/form/data/index.json', 'w'))
    json.dump({'cards': []}, open(f'{t}/data/manifest.json', 'w'), indent=1)
    return f'{t}/form/data/events/{date}-t.json'

def run(t, *extra):
    return subprocess.run([sys.executable, '-I', f'{HERE}/post_card_rebuild.py', '--root', t, '--today', '2026-12-06'] + list(extra),
                          capture_output=True, text=True).returncode

def res(t, lines):
    p = f'{t}/res.txt'; open(p, 'w').write('\n'.join(lines) + '\n'); return p

FULL = ['2026-12-05|win|Bea Costa|Ana Silva|KO/TKO|2|3:10', '2026-12-05|win|Cid Santos|Dan Moura|U-DEC|3|5:00']
with tempfile.TemporaryDirectory() as t:
    p = tree(t, 'upcoming'); run(t); e = json.load(open(p))
    check('upcoming fought event, no results: awaiting_results', e['status'] == 'awaiting_results')
    run(t, '--results', res(t, FULL)); e = json.load(open(p))
    check('B1 awaiting_results event takes later results and goes final',
          e['status'] == 'final' and [f['result']['winner'] for f in e['fights']] == ['b', 'a'])
    b = open(p).read(); run(t, '--results', res(t, FULL))
    check('B4 second run changes nothing', open(p).read() == b)
with tempfile.TemporaryDirectory() as t:
    p = tree(t, 'awaiting_results'); run(t, '--results', res(t, FULL[:1])); e = json.load(open(p))
    check('B1 partial results stay awaiting_results', e['status'] == 'awaiting_results' and e['fights'][0]['result']['winner'] == 'b' and e['fights'][1]['result'] is None)
with tempfile.TemporaryDirectory() as t:
    p = tree(t, 'awaiting_results'); m0 = os.stat(p).st_mtime_ns; b = open(p).read(); run(t)
    check('B2 awaiting_results event with nothing new is not rewritten', open(p).read() == b and os.stat(p).st_mtime_ns == m0)
with tempfile.TemporaryDirectory() as t:
    p = tree(t, 'final'); b = open(p).read(); run(t, '--results', res(t, ['2026-12-05|win|Ana Silva|Bea Costa|SUB|1|1:00']))
    check('B2 final event untouched even with a conflicting result line', open(p).read() == b)
with tempfile.TemporaryDirectory() as t:
    p = tree(t, 'upcoming', date='2026-12-06'); b = open(p).read(); run(t, '--results', res(t, [l.replace('12-05', '12-06') for l in FULL]))
    check('B2 event dated today untouched', open(p).read() == b)
with tempfile.TemporaryDirectory() as t:
    p = tree(t, 'upcoming'); run(t, '--results', res(t, FULL)); e = json.load(open(p))
    check('upcoming fought event with results: final in one run (Nov 25 behaviour)', e['status'] == 'final')
print(f'{N - F}/{N} passed'); sys.exit(1 if F else 0)
