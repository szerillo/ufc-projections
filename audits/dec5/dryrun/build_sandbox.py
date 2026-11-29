#!/usr/bin/env python3
"""Build the Dec 5 dry-run sandbox state in a git checkout (argv[1]) and write the results file (argv[2]).
Synthetic card 11 on card 10's structure; model numbers are placeholders. Commits the 'pre-card' state."""
import copy, json, glob, subprocess, sys
R, RES = sys.argv[1], sys.argv[2]
DRAFT = [l.split('#')[0].strip() for l in open('/tmp/dec5_draft.txt') if ' vs ' in l.split('#')[0]]
BOUTS = [tuple(x.strip() for x in l.split(' vs ')) for l in DRAFT]
FEED = {'Serghei Spivac': 'Sergey Spivak', 'Elves Brener': 'Elves Brenner', 'Ian Machado Garry': 'Ian Garry',
        'Shara Magomedov': 'Sharaputdin Magomedov', 'Mahammadali Osmanli': 'Mehemmedeli Osmanli',
        'Matthieu Duclos': 'Matthieu Letho Duclos', 'JunYong Park': 'Jun Yong Park'}
# prices for fighter A per bout (list order = DRAFT order, #1 main event); B gets the mirrored side with vig
A_ODDS = [-150, -120, 130, -200, -300, 110, -140, 105, -160, 120, -110, 150, 200, -125]  # #5 M. Santos -300, #13 Riley +200
SLUG, DATE, EV = 'ufc-fight-night-adesanya-vs-magomedov', '2026-12-05', '2026-12-05-ufc-fight-night-adesanya-vs-magomedov'
def opp(o):  # other side with about 4.5% hold
    p = (-o / (-o + 100)) if o < 0 else 100 / (o + 100); q = 1.045 - p
    return round(-100 * q / (1 - q)) if q > 0.5 else round(100 * (1 - q) / q)
c10 = json.load(open(f'{R}/data/cards/ufc-fight-night-prochazka-vs-stirling.json'))
card = {k: copy.deepcopy(v) for k, v in c10.items() if k not in ('grading_window_index', 'close_official_status', 'raw_csv', 'source_csv', 'source_doc', 'archive_tsv')}
card.update(slug=SLUG, title='UFC Fight Night: Adesanya vs. Magomedov (DRY RUN)', date=DATE, venue='Riyadh (dry run)',
            notes=['Dry run card: placeholder model numbers.'], ml_flags=[], duration_flags=[], prop_notes=[],
            vetoes=[{'fight_order': 10, 'side': 'Mahammadali Osmanli', 'market_odds': opp(120), 'code': 'D', 'reason': 'dry run'}],
            archive_tsv='')
tmpl = c10['fights'][1]; fights = []
for i, (a, b) in enumerate(BOUTS):
    n = len(BOUTS) - i  # DRAFT lists main event first; card order 1 = first prelim
    f = copy.deepcopy(tmpl); f.pop('close_official', None)
    f.update(order=n, bout=f'{a} vs {b}', is_main_event=(i == 0), rounds=5 if i < 2 else 3, result=None)
    oa = A_ODDS[i]; f['fighters'][0].update(name=a, market_odds=oa, model_win_shrunk=55.0, model_win_raw=57.0)
    f['fighters'][1].update(name=b, market_odds=opp(oa), model_win_shrunk=45.0, model_win_raw=43.0)
    f['duration'].update(p_dec=40.0, market_gtd_devig=45.0)
    fights.append(f)
card['fights'] = sorted(fights, key=lambda f: f['order'])
card['ml_flags'] = [{'fight_order': card['fights'][0]['order'], 'side': card['fights'][0]['fighters'][1]['name'], 'market_odds': card['fights'][0]['fighters'][1]['market_odds'],
                     'model_shrunk': 45.0, 'model_raw': 43.0, 'market_implied': 40.0, 'edge_pts': 5.0, 'mechanism': 'dry run', 'counter': 'dry run', 'confidence': 'lean'}]
json.dump(card, open(f'{R}/data/cards/{SLUG}.json', 'w'), indent=1, ensure_ascii=False)
m = json.load(open(f'{R}/data/manifest.json'))
m['cards'].insert(0, {'slug': SLUG, 'title': card['title'], 'date': DATE, 'status': 'upcoming', 'fights': 14, 'partial': False, 'summary': 'dry run'})
json.dump(m, open(f'{R}/data/manifest.json', 'w'), indent=1)
ev10 = json.load(open(glob.glob(f'{R}/form/data/events/2026-11-21-*.json')[0])); ft = ev10['fights'][1]
ev = {k: copy.deepcopy(v) for k, v in ev10.items() if k != 'fights'}
ev.update(name='UFC Fight Night: Adesanya vs. Magomedov', slug=EV, date=DATE, status='upcoming', location='Riyadh')
evf = []
for i, (a, b) in enumerate(BOUTS):
    x = copy.deepcopy(ft); x.update(n=len(BOUTS) - i, result=None); x['a'] = dict(x['a'], name=a, slug=None); x['b'] = dict(x['b'], name=b, slug=None); evf.append(x)
ev['fights'] = sorted(evf, key=lambda x: x['n'])
json.dump(ev, open(f'{R}/form/data/events/{EV}.json', 'w'), separators=(',', ':'))
ix = json.load(open(f'{R}/form/data/index.json'))
ix.setdefault('upcoming', []).insert(0, {'name': ev['name'], 'slug': EV, 'date': DATE, 'loc': 'Riyadh', 'nf': 14, 'model': False, 'main': f'{BOUTS[0][0]} vs {BOUTS[0][1]}'})
json.dump(ix, open(f'{R}/form/data/index.json', 'w'), ensure_ascii=True, separators=(',', ':'))
bot = {'card': 'UFC Fight Night: Adesanya vs. Magomedov', 'updated_at': '2026-11-29T12:00:00+00:00', 'source': 'dry-run stand-in', 'books_included': ['draftkings', 'fanduel', 'betmgm', 'caesars'], 'fights': []}
for i, (a, b) in enumerate(BOUTS):
    n = len(BOUTS) - i; hh, mm = divmod(15 * 60 + (len(BOUTS) - n) * 20, 60)
    fa, fb = FEED.get(a, a), FEED.get(b, b); oa = A_ODDS[i]; ob = opp(oa)
    books = lambda o: {k: {'cost': o, 'line': 1, 'updated': '2026-11-29 12:00:00'} for k in ('draftkings', 'fanduel', 'betmgm', 'caesars')}
    bot['fights'].append({'n': n, 'scheduled_utc': f'{DATE} {hh:02d}:{mm:02d}:00', 'fighter_a': {'name': fa}, 'fighter_b': {'name': fb},
                          'markets': {'moneyline': [{'label': fa, 'books': books(oa)}, {'label': fb, 'books': books(ob)}]}})
json.dump(bot, open(f'{R}/data/fn_adesanya_magomedov_odds.json', 'w'), indent=1)
# results: A wins odd-indexed bouts, B wins even; #1 decision (goes the distance), one draw for coverage
with open(RES, 'w') as fh:
    fh.write('# dry-run results (synthetic)\n')
    for i, (a, b) in enumerate(BOUTS):
        if i == 7: fh.write(f'{DATE}|draw|{a}|{b}|U-DEC|3|5:00\n'); continue
        w, l = (a, b) if i % 2 == 0 else (b, a)
        meth, rd, t = ('U-DEC', 5 if i < 2 else 3, '5:00') if i % 3 == 0 else ('KO/TKO', 2, '3:10')
        fh.write(f'{DATE}|win|{w}|{l}|{meth}|{rd}|{t}\n')
subprocess.check_call(['git', '-C', R, 'add', '-A']); subprocess.check_call(['git', '-C', R, '-c', 'user.name=dry', '-c', 'user.email=d@x', 'commit', '-qm', 'DRY RUN: Dec 5 pre-card state'])
print('sandbox built:', SLUG, len(card['fights']), 'bouts; bot file with feed spellings committed')
