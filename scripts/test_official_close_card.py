#!/usr/bin/env python3
"""Tests for official_close_card.py on a synthetic new card (temp git repo + temp sharp-tracker dir). No network."""
import datetime as dt, gzip, json, os, statistics as st, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import official_close_card as oc  # noqa: E402

VENUE = 'TESTREF'
imp = lambda o: (-o / (-o + 100)) if o < 0 else 100 / (o + 100)
nv = lambda a, b: imp(a) / (imp(a) + imp(b))


def git(repo, *args, date=None):
    env = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
    if date: env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    return subprocess.check_output(['git', '-C', str(repo)] + list(args), env=env, stderr=subprocess.STDOUT).decode()


def book(cost, upd): return {'cost': cost, 'updated': upd}


def build(tmp, ref_rows, us_updated='2026-12-05 17:00:00', bout2_us=None, bot_c='Charlie Three'):
    repo = Path(tmp) / 'repo'; sharp = Path(tmp) / 'sharp'
    (repo / 'data' / 'cards').mkdir(parents=True); (sharp / 'data' / 'mma' / 'live').mkdir(parents=True)
    git(repo, 'init', '-q')
    man = {'cards': [{'slug': 'test-card', 'title': 'Test', 'date': '2026-12-05', 'status': 'graded', 'fights': 2},
                     {'slug': 'future-card', 'title': 'Future', 'date': '2026-12-12', 'status': 'upcoming', 'fights': 0}]}
    (repo / 'data' / 'manifest.json').write_text(json.dumps(man, indent=1) + '\n')
    card = {'slug': 'test-card', 'date': '2026-12-05', 'fights': [
        {'order': 1, 'bout': 'Alpha One vs Bravo Two', 'fighters': [{'name': 'Alpha One'}, {'name': 'Bravo Two'}]},
        {'order': 2, 'bout': 'Charlie Three vs Delta Four', 'fighters': [{'name': 'Charlie Three'}, {'name': 'Delta Four'}]}]}
    (repo / 'data' / 'cards' / 'test-card.json').write_text(json.dumps(card, indent=1) + '\n')
    (repo / 'data' / 'cards' / 'future-card.json').write_text(json.dumps({'slug': 'future-card', 'fights': []}, indent=1) + '\n')
    us1 = {'fanduel': (-150, 130), 'draftkings': (-155, 135), 'betmgm': (-145, 125), 'caesars': (-160, 140)}
    us2 = bout2_us or {'fanduel': (120, -140), 'draftkings': (115, -135)}
    def bout(A, B, sched, us):
        return {'scheduled_utc': sched, 'fighter_a': {'name': A}, 'fighter_b': {'name': B}, 'markets': {'moneyline': [
            {'label': A, 'books': {k: book(v[0], us_updated) for k, v in us.items()}},
            {'label': B, 'books': {k: book(v[1], us_updated) for k, v in us.items()}}]}}
    odds = {'card': 'Test', 'fights': [bout('Alpha One', 'Bravo Two', '2026-12-05 19:00:00', us1),
                                       bout('Delta Four', bot_c, '2026-12-05 18:00:00', {k: (v[1], v[0]) for k, v in us2.items()})]}
    (repo / 'data' / 'test_odds.json').write_text(json.dumps(odds))
    git(repo, 'add', '-A'); git(repo, 'commit', '-q', '-m', 'odds pull', date='2026-12-05T17:30:00+00:00')
    odds2 = json.loads(json.dumps(odds)); odds2['fights'][0]['markets']['moneyline'][0]['books']['fanduel']['cost'] = -400
    (repo / 'data' / 'test_odds.json').write_text(json.dumps(odds2))  # a pull after both starts: must be ignored
    git(repo, 'add', '-A'); git(repo, 'commit', '-q', '-m', 'late pull', date='2026-12-05T21:00:00+00:00')
    sched = {'e1': {'home_team': {'displayName': 'Alpha One'}, 'away_team': {'displayName': 'Bravo Two'}},
             'e2': {'home_team': {'displayName': 'Charlie Three'}, 'away_team': {'displayName': 'Delta Four'}}}
    (sharp / 'data' / 'mma' / 'schedule.json').write_text(json.dumps(sched))
    with gzip.open(sharp / 'data' / 'mma' / 'live' / '2026-12-05.jsonl.gz', 'wt') as fh:
        for r in ref_rows: fh.write(json.dumps(r) + '\n')
    return repo, sharp, us1, us2


def q(eid, ts, side, am, venue=VENUE): return {'ts': ts, 'event_id': eid, 'market': 'ml', 'side': side, 'venue': venue, 'american': am}


FULL = [q('e1', '2026-12-05T18:40:00Z', 'home', -170), q('e1', '2026-12-05T18:40:00Z', 'away', 150),
        q('e1', '2026-12-05T19:30:00Z', 'home', -900), q('e1', '2026-12-05T19:30:00Z', 'away', 600),  # in-fight: ignored
        q('e2', '2026-12-05T17:50:00Z', 'home', 110), q('e2', '2026-12-05T17:50:00Z', 'away', -130),
        q('e2', '2026-12-05T17:55:00Z', 'home', 105, venue='OTHER'), q('e2', '2026-12-05T17:55:00Z', 'away', -125, venue='OTHER')]
results = []


def check(name, cond, detail=''):
    results.append(cond); print(('PASS ' if cond else 'FAIL ') + name + (f' ({detail})' if detail and not cond else ''))


def run(repo, sharp, *extra, venue=VENUE):
    if venue is None: os.environ.pop('BOOK_REF_VENUE', None)
    else: os.environ['BOOK_REF_VENUE'] = venue
    return oc.main(['--sharp', str(sharp), '--repo', str(repo), '--today', '2026-12-06'] + list(extra))


def card(repo): return json.loads((repo / 'data' / 'cards' / 'test-card.json').read_text())


with tempfile.TemporaryDirectory() as t:  # 1. full card: values equal an independent calculation
    repo, sharp, us1, us2 = build(t, FULL)
    rc = run(repo, sharp); c = card(repo)
    e1 = st.median([nv(a, b) for a, b in us1.values()] + [nv(-170, 150)])
    e2 = st.median([nv(a, b) for a, b in us2.values()] + [nv(110, -130)])  # card A = Charlie = bot fighter_b, schedule home
    f1, f2 = c['fights'][0].get('close_official'), c['fights'][1].get('close_official')
    check('full card exits 0', rc == 0)
    check('bout 1 p_a = median of 4 US + reference', f1 and f1['p_a'] == round(e1, 4) and f1['n_books'] == 5 and f1['ref_book'], f'{f1} vs {e1:.4f}')
    check('bout 2 p_a, card order flipped vs odds bot', f2 and f2['p_a'] == round(e2, 4) and f2['n_books'] == 3, f'{f2} vs {e2:.4f}')
    check('pull after start and in-fight reference quote ignored', f1 and f1['mins_before'] == 20.0, f'{f1}')
    before = (repo / 'data' / 'cards' / 'test-card.json').read_bytes()
    check('rerun is a no-op', run(repo, sharp) == 0 and (repo / 'data' / 'cards' / 'test-card.json').read_bytes() == before)
    check('card stamped with status', card(repo).get('close_official_status', {}).get('missing') == [])
    check('future card untouched', json.loads((repo / 'data' / 'cards' / 'future-card.json').read_text()) == {'slug': 'future-card', 'fights': []})

with tempfile.TemporaryDirectory() as t:  # 2. reference quote missing on bout 2: fail loud, write nothing
    repo, sharp, *_ = build(t, [r for r in FULL if r['event_id'] == 'e1'])
    before = (repo / 'data' / 'cards' / 'test-card.json').read_bytes()
    rc = run(repo, sharp)
    check('missing reference quote fails loud (exit 2)', rc == 2)
    check('nothing written on failure', (repo / 'data' / 'cards' / 'test-card.json').read_bytes() == before)
    rc = run(repo, sharp, '--allow-missing', 'test reason')
    c = card(repo); f2 = c['fights'][1].get('close_official')
    check('--allow-missing writes the rest', rc == 0 and c['fights'][0].get('close_official', {}).get('ref_book') is True)
    check('--allow-missing keeps the builder rule (2+ US books, ref_book false)', f2 is not None and f2['ref_book'] is False and f2['n_books'] == 2, f'{f2}')
    log = (repo / 'audits' / 'official_close' / 'overrides.log').read_text()
    check('override reason and bout logged', 'test reason' in log and 'Charlie Three vs Delta Four' in log)
    st_ = card(repo).get('close_official_status', {})
    check('status records the gap and override', st_.get('override') == 'test reason' and len(st_.get('missing', [])) == 1)
    b2 = (repo / 'data' / 'cards' / 'test-card.json').read_bytes()
    check('stamped card skipped by the daily run (no failure, no write)', run(repo, sharp) == 0 and (repo / 'data' / 'cards' / 'test-card.json').read_bytes() == b2)

with tempfile.TemporaryDirectory() as t:  # 3. reference quote only after the start = missing
    late = [r for r in FULL if r['event_id'] == 'e1'] + [q('e2', '2026-12-05T18:05:00Z', 'home', 110), q('e2', '2026-12-05T18:05:00Z', 'away', -130)]
    repo, sharp, *_ = build(t, late)
    check('reference quote after the start counts as missing', run(repo, sharp) == 2)

with tempfile.TemporaryDirectory() as t:  # 4. one US book and no reference quote: fewer than 2 books, never written
    repo, sharp, *_ = build(t, [r for r in FULL if r['event_id'] == 'e1'], bout2_us={'fanduel': (120, -140)})
    rc = run(repo, sharp, '--allow-missing', 'x')
    check('fewer than 2 books stays blank even with --allow-missing', rc == 0 and 'close_official' not in card(repo)['fights'][1])

with tempfile.TemporaryDirectory() as t:  # 5. US prices updated after the start are not used
    repo, sharp, *_ = build(t, FULL, us_updated='2026-12-05 19:30:00')
    rc = run(repo, sharp); f1 = card(repo)['fights'][0].get('close_official')
    check('US prices updated after the start are excluded', rc == 2 and f1 is None)

with tempfile.TemporaryDirectory() as t:  # 6. secret not set
    repo, sharp, *_ = build(t, FULL)
    # Fallback (Dec 5 dry run): the odds bot spells a fighter differently from the card and the reference schedule
    # ("Charlie Assu" vs "Charlie Asu"; joined to the card by the grader alias, but the strict schedule join misses).
    with tempfile.TemporaryDirectory() as t0:
        r0, s0, _, _ = build(t0, FULL); run(r0, s0); want = card(r0)['fights'][1]['close_official']
    for wi, label in ((None, 'card after the window'), (5, 'window card')):
        with tempfile.TemporaryDirectory() as t1:
            r1, s1, _, _ = build(t1, FULL, bot_c='Charlie Assu')
            cp = r1 / 'data' / 'cards' / 'test-card.json'; cj = json.loads(cp.read_text().replace('Charlie Three', 'Charlie Asu'))
            if wi: cj['grading_window_index'] = wi
            cp.write_text(json.dumps(cj, indent=1) + '\n')
            sp = s1 / 'data' / 'mma' / 'schedule.json'; sp.write_text(sp.read_text().replace('Charlie Three', 'Charlie Asu'))
            rc = run(r1, s1); got = card(r1)['fights'][1].get('close_official')
            if wi: check('bot spelling not in the reference schedule, window card: no fallback, fails loud', rc == 2 and got is None)
            else: check('bot spelling not in the reference schedule, card after the window: card-name fallback gives the same close', rc == 0 and got == want, f'{got} vs {want}')
    from official_close_card import gsame
    check('Dec 5 feed spellings join the card names (Sergey Spivak, Elves Brenner)', gsame('Serghei Spivac', 'Sergey Spivak') and gsame('Elves Brener', 'Elves Brenner') and not gsame('Serghei Spivac', 'Mario Pinto'))
    check('no BOOK_REF_VENUE fails loud when a card needs it', run(repo, sharp, venue=None) == 2 and 'close_official' not in card(repo)['fights'][0])
    run(repo, sharp)  # process the card with the secret set
    check('no BOOK_REF_VENUE and nothing to do: green (exit 0)', run(repo, sharp, venue=None) == 0)

print(f'{sum(results)}/{len(results)} passed')
sys.exit(0 if all(results) else 1)
