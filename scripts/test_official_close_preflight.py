#!/usr/bin/env python3
"""Synthetic tests for official_close_preflight.py (temp git repo + temp sharp dir; nothing real is read)."""
import gzip, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import official_close_preflight as P

N = 0; F = 0
def check(name, ok):
    global N, F
    N += 1; F += not ok; print(('PASS ' if ok else 'FAIL ') + name)

def setup(t, quotes=True, bot=True, bot_names=None):
    sharp, repo = os.path.join(t, 'sharp'), os.path.join(t, 'repo')
    os.makedirs(f'{sharp}/data/mma/live'); os.makedirs(f'{repo}/data')
    sched = {'1': {'event_id': '1', 'start': '2026-12-05T15:00Z', 'home_team': {'displayName': 'Ana Silva'}, 'away_team': {'displayName': 'Bea Costa'}},
             '2': {'event_id': '2', 'start': '2026-12-05T18:00Z', 'home_team': {'displayName': 'Cid Santos'}, 'away_team': {'displayName': 'Dan Moura'}}}
    json.dump(sched, open(f'{sharp}/data/mma/schedule.json', 'w'))
    with gzip.open(f'{sharp}/data/mma/live/2026-12-04.jsonl.gz', 'wt') as fh:
        for eid in (['1', '2'] if quotes else ['1']):
            for side, am in (('home', -150), ('away', 130)):
                fh.write(json.dumps({'event_id': eid, 'ts': '2026-12-04T10:00:00', 'venue': 'REF', 'market': 'ml', 'side': side, 'american': am}) + '\n')
            fh.write(json.dumps({'event_id': eid, 'ts': '2026-12-04T10:00:00', 'venue': 'OTHER', 'market': 'ml', 'side': 'home', 'american': -110}) + '\n')
    git = lambda *a: subprocess.check_output(['git', '-C', repo] + list(a), stderr=subprocess.DEVNULL)
    git('init', '-q'); open(f'{repo}/data/README', 'w').write('x'); git('add', '.'); git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'init')
    if bot:
        for names in (bot_names or [[('Ana Silva', 'Bea Costa'), ('Cid Santos', 'Dan Moura')]]):
            bk = lambda o: {k: {'cost': o, 'updated': '2026-11-29 12:00:00'} for k in ('draftkings', 'fanduel', 'betmgm', 'caesars')}
            d = {'fights': [{'scheduled_utc': '2026-12-05 15:00:00', 'fighter_a': {'name': a}, 'fighter_b': {'name': b},
                             'markets': {'moneyline': [{'label': a, 'books': bk(-150)}, {'label': b, 'books': bk(130)}]}} for a, b in names]}
            json.dump(d, open(f'{repo}/data/fn_test_odds.json', 'w')); git('add', '.'); git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'bot')
    return sharp, repo

def run(t, lines, **kw):
    sharp, repo = setup(t, **kw); lst = os.path.join(t, 'list.txt'); open(lst, 'w').write('# draft\n' + '\n'.join(lines) + '\n')
    os.environ['BOOK_REF_VENUE'] = 'REF'
    return P.main(['--list', lst, '--date', '2026-12-05', '--sharp', sharp, '--repo', repo, '--ref', 'HEAD'])

L = ['Ana Silva vs Bea Costa', 'Cid Santos vs Dan Moura']
with tempfile.TemporaryDirectory() as t: check('clean card is READY (exit 0)', run(t, L) == 0)
with tempfile.TemporaryDirectory() as t: check('missing reference quote is NOT READY', run(t, L, quotes=False) == 1)
with tempfile.TemporaryDirectory() as t: check('no odds-bot file is NOT READY', run(t, L, bot=False) == 1)
with tempfile.TemporaryDirectory() as t: check('bout not in the reference schedule is NOT READY', run(t, ['Ana Silva vs Zoe Lima', L[1]]) == 1)
with tempfile.TemporaryDirectory() as t:
    check('respelled fighter in odds-bot history (2 matches) is NOT READY',
          run(t, L, bot_names=[[('Ana Silva', 'Bea Costa'), ('Cid Santos', 'Dan Moura')], [('Anna Silva', 'Bea Costa'), ('Cid Santos', 'Dan Moura')]]) == 1)
with tempfile.TemporaryDirectory() as t:
    os.environ.pop('BOOK_REF_VENUE', None); sharp, repo = setup(t); lst = os.path.join(t, 'l.txt'); open(lst, 'w').write(L[0] + '\n')
    check('no BOOK_REF_VENUE cannot run (exit 2)', P.main(['--list', lst, '--date', '2026-12-05', '--sharp', sharp, '--repo', repo, '--ref', 'HEAD']) == 2)
print(f'{N - F}/{N} passed'); sys.exit(1 if F else 0)
