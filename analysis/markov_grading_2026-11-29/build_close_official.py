# Official closing-line basis (Sean, Nov 29 2026): US books plus the sharp reference book he named.
# Per bout: multiplicative no-vig per book, consensus = median across the books present (2+ needed, the
# reference book counts as one book). US books = the four in the locked close.json (FanDuel, DraftKings, BetMGM, Caesars).
#
# Two sources, because no single file covers the whole window:
#  A. Odds API archive (sharp-tracker data/oddsapi/mma/*.json.gz, ends Nov 1 2026): last snapshot at or before the
#     event's commence_time; the four US books and the reference book read from that one snapshot.
#  B. Bouts on or after Nov 2 2026 (cards 8-10): the four US books per book from the odds bot's git history in
#     ufc-projections (same pull rule as close.json: last pull at or before scheduled_utc whose book prices were
#     updated before it), plus the reference book's last moneyline pair (both sides from one timestamp) at or before
#     the same scheduled_utc, from sharp-tracker data/mma/live/*.jsonl.gz and data/mma/ticks/*.jsonl.gz.
# Usage: set -a; . book_ref.env; set +a; python3 -I build_close_official.py <ufc-projections repo> <sharp-tracker checkout> <out.json>
import sys, json, gzip, glob, subprocess, statistics as st, datetime as dt, unicodedata, re
REPO, ST_, OUT = sys.argv[1:4]
US_API = ('draftkings', 'fanduel', 'betmgm', 'williamhill_us')
US_BOT = ('fanduel', 'draftkings', 'betmgm', 'caesars')
import os
REF_API, REF_VENUE = os.environ['BOOK_REF_KEY'], os.environ['BOOK_REF_VENUE']  # private config (book_ref.env), hashed in MANIFEST, not committed
CUT = dt.datetime(2026, 11, 2)
P = lambda s: dt.datetime.strptime(s[:19].replace('T', ' '), '%Y-%m-%d %H:%M:%S')
dec_imp = lambda o: 1 / o
am_imp = lambda o: (-float(o) / (-float(o) + 100)) if float(o) < 0 else 100 / (float(o) + 100)
def norm(s): return re.sub(r'[^a-z ]', ' ', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).split()
def same(x, y):
    a, b = norm(x), norm(y); return bool(a and b) and (a == b or a[-1] == b[-1] and a[0][0] == b[0][0])
out = []
# ---- A: archive
best = {}
for fp in sorted(glob.glob(ST_ + '/data/oddsapi/mma/*.json.gz')):
    try: d = json.load(gzip.open(fp))
    except Exception: continue
    t = P(d['timestamp'])
    for ev in d.get('data', []):
        start = P(ev['commence_time'])
        if t > start or start >= CUT: continue
        if ev['id'] in best and best[ev['id']]['t'] >= t: continue
        rows = {}
        for bm in ev.get('bookmakers', []):
            if bm['key'] not in US_API + (REF_API,): continue
            for m in bm.get('markets', []):
                if m['key'] == 'h2h' and len(m.get('outcomes', [])) == 2:
                    px = {o['name']: o['price'] for o in m['outcomes']}
                    if ev['home_team'] in px and ev['away_team'] in px:
                        h, a = px[ev['home_team']], px[ev['away_team']]; rows[bm['key']] = dec_imp(h) / (dec_imp(h) + dec_imp(a))
        best[ev['id']] = dict(t=t, start=start, a=ev['home_team'], b=ev['away_team'], rows=rows)
for e in best.values():
    if len(e['rows']) >= 2:
        out.append(dict(src='archive', a=e['a'], b=e['b'], start=str(e['start']), p_a=round(st.median(e['rows'].values()), 4), n=len(e['rows']),
                        books=sorted('REF' if k == REF_API else k for k in e['rows']), mins_before=round((e['start'] - e['t']).total_seconds() / 60, 1)))
# ---- B: odds bot per-book US + reference book quotes
sched = json.load(open(ST_ + '/data/mma/schedule.json'))
ref = {}  # event_id -> list of (ts, home_p_novig)
quotes = {}
for fp in sorted(glob.glob(ST_ + '/data/mma/live/*.jsonl.gz') + glob.glob(ST_ + '/data/mma/ticks/*.jsonl.gz')):
    for l in gzip.open(fp, 'rt'):
        q = json.loads(l)
        if q.get('venue') != REF_VENUE or q.get('market') != 'ml' or q.get('american') is None: continue
        quotes.setdefault((q['event_id'], q['ts']), {})[q['side']] = q['american']
for (eid, ts), sides in quotes.items():
    if 'home' in sides and 'away' in sides:
        h, a = am_imp(sides['home']), am_imp(sides['away']); ref.setdefault(eid, []).append((P(ts), h / (h + a)))
def ref_close(A, B, cut):
    for eid, e in sched.items():
        hn, an = e['home_team']['displayName'], e['away_team']['displayName']
        if same(hn, A) and same(an, B): flip = False
        elif same(hn, B) and same(an, A): flip = True
        else: continue
        qs = [x for x in ref.get(eid, []) if x[0] <= cut]
        if not qs: return None
        t, ph = max(qs); return ((1 - ph) if flip else ph, t)
    return None
files = [f for f in subprocess.check_output(['git', '-C', REPO, 'ls-tree', '--name-only', 'origin/main', 'data/']).decode().split() if f.endswith('_odds.json')]
bot = {}
for f in files:
    for line in reversed(subprocess.check_output(['git', '-C', REPO, 'log', '--format=%H %ct', 'origin/main', '--', f]).decode().splitlines()):
        sha, ct = line.split(); pulled = dt.datetime.utcfromtimestamp(int(ct))
        try: d = json.loads(subprocess.check_output(['git', '-C', REPO, 'show', sha + ':' + f], stderr=subprocess.DEVNULL))
        except Exception: continue
        for x in d.get('fights', []):
            s = x.get('scheduled_utc')
            if not s or pulled > P(s) or P(s) < CUT: continue
            A, B = x['fighter_a']['name'], x['fighter_b']['name']; m = x.get('markets', {}).get('moneyline') or []
            ra = next((r for r in m if r.get('label') == A), None); rb = next((r for r in m if r.get('label') == B), None)
            if not ra or not rb: continue
            per = {}
            for k in US_BOT:
                if k in ra['books'] and k in rb['books'] and max(P(ra['books'][k]['updated']), P(rb['books'][k]['updated'])) <= P(s):
                    pa, pb = am_imp(ra['books'][k]['cost']), am_imp(rb['books'][k]['cost']); per[k] = pa / (pa + pb)
            if per: bot[(A, B)] = dict(a=A, b=B, sched=s, per=per, pulled=pulled)
for (A, B), r in bot.items():
    rows = dict(r['per']); rc = ref_close(A, B, P(r['sched']))
    if rc: rows['REF'] = rc[0]
    if len(rows) < 2: continue
    out.append(dict(src='bot+ref', a=A, b=B, start=r['sched'], p_a=round(st.median(rows.values()), 4), n=len(rows), books=sorted(rows),
                    mins_before=round((P(r['sched']) - max([r['pulled']] + ([rc[1]] if rc else []))).total_seconds() / 60, 1),
                    ref_mins_before=None if not rc else round((P(r['sched']) - rc[1]).total_seconds() / 60, 1)))
json.dump(out, open(OUT, 'w'), indent=0)
print('bouts', len(out), 'archive', sum(x['src'] == 'archive' for x in out), 'bot+ref', sum(x['src'] == 'bot+ref' for x in out),
      'with REF', sum('REF' in x['books'] for x in out))
