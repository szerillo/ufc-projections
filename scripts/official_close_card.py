#!/usr/bin/env python3
"""
Official pre-start close for fought cards (grading basis set by Sean, Nov 29 2026: US books plus one sharp
reference book). Writes fights[].close_official = {p_a, n_books, ref_book, mins_before} into data/cards/<slug>.json
so the Duration Model grading page can score new cards.

Same rule as the private build_close_official.py (cards 8-10 path), line for line:
  - US books (FanDuel, DraftKings, BetMGM, Caesars): from the odds bot's git history of data/*_odds.json, the last
    pull at or before the bout's scheduled_utc whose book prices were updated before it; multiplicative no-vig per book.
  - Reference book: its last moneyline pair (both sides from one timestamp) at or before the same scheduled_utc, from
    a sharp-tracker checkout (data/mma/live/*.jsonl.gz, data/mma/ticks/*.jsonl.gz, data/mma/schedule.json).
    The book is identified only by env BOOK_REF_VENUE (a secret); no book name is in this repo.
  - Consensus = median no-vig across the books present; the reference book counts as one book.

FAILS LOUD (exit 2, every missing bout named, nothing written) when a bout on a fought card has no reference-book
quote, no US-book close, or fewer than 2 books. A successful run stamps the card with close_official_status {run, missing, override}; the daily job skips stamped
cards (use --recompute to redo one). --allow-missing "<reason>" logs the reason to
audits/official_close/overrides.log and writes every bout the builder rule covers: full closes, plus bouts with 2+ US
books and no reference quote (ref_book false), exactly as the archive-era cards were built. Cards already carrying close_official on every fight are left alone unless
--recompute. Only cards dated 2026-11-02 or later are handled (earlier cards come from the archive lock).

Usage: BOOK_REF_VENUE=... python3 scripts/official_close_card.py --sharp <sharp-tracker checkout>
         [--slug <slug>] [--today YYYY-MM-DD] [--recompute] [--allow-missing "<reason>"] [--dry-run] [--repo .] [--ref origin/main]
"""
import argparse, datetime as dt, glob, gzip, json, os, re, statistics as st, subprocess, sys, unicodedata
from pathlib import Path

US_BOT = ('fanduel', 'draftkings', 'betmgm', 'caesars')
CUT = dt.date(2026, 11, 2)
P = lambda s: dt.datetime.strptime(s[:19].replace('T', ' '), '%Y-%m-%d %H:%M:%S')
am_imp = lambda o: (-float(o) / (-float(o) + 100)) if float(o) < 0 else 100 / (float(o) + 100)


def norm(s):
    return re.sub(r'[^a-z ]', ' ', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).split()


def same(x, y):
    a, b = norm(x), norm(y)
    return bool(a and b) and (a == b or a[-1] == b[-1] and a[0][0] == b[0][0])


# Bout join (card fighter names to odds-bot names): the grader's matcher and alias list (grade_window.py), so a new
# card is joined exactly as cards 1-10 were. The reference-book schedule join keeps the builder's strict same().
ALIAS = {'spivak': 'spivac', 'brenner': 'brener',  # Dec 5 odds-feed spellings (Sergey Spivak, Elves Brenner); cards 1-10 unchanged
         'assu': 'asu', 'gato': 'gatto', 'darya': 'daria', 'zheleznyakova': 'zhelezniakova', 'lourenco': 'lorenco',
         'kunitskaya': 'santos', 'kalinn': 'khaos', 'heili': 'alatengheili', 'alateng': ''}


def gnorm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return [ALIAS.get(t, t) for t in re.sub(r"[^a-z ]", ' ', s).split() if t not in ('jr', 'iii', 'ii') and ALIAS.get(t, t)]


def gsame(x, y):
    a, b = gnorm(x), gnorm(y)
    return bool(a and b) and (a[-1] == b[-1] or set(a) & set(b) and (a[-1] in b or b[-1] in a) or a == b or ' '.join(a) in ' '.join(b) or ' '.join(b) in ' '.join(a))


def load_ref(sharp, venue):
    quotes = {}
    for fp in sorted(glob.glob(f'{sharp}/data/mma/live/*.jsonl.gz') + glob.glob(f'{sharp}/data/mma/ticks/*.jsonl.gz')):
        for line in gzip.open(fp, 'rt'):
            q = json.loads(line)
            if q.get('venue') != venue or q.get('market') != 'ml' or q.get('american') is None:
                continue
            quotes.setdefault((q['event_id'], q['ts']), {})[q['side']] = q['american']
    ref = {}
    for (eid, ts), sides in quotes.items():
        if 'home' in sides and 'away' in sides:
            h, a = am_imp(sides['home']), am_imp(sides['away'])
            ref.setdefault(eid, []).append((P(ts), h / (h + a)))
    sched = json.load(open(f'{sharp}/data/mma/schedule.json'))
    return ref, sched


def ref_close(ref, sched, A, B, cut):
    for eid, e in sched.items():
        hn, an = e['home_team']['displayName'], e['away_team']['displayName']
        if same(hn, A) and same(an, B): flip = False
        elif same(hn, B) and same(an, A): flip = True
        else: continue
        qs = [x for x in ref.get(eid, []) if x[0] <= cut]
        if not qs: return None
        t, ph = max(qs)
        return ((1 - ph) if flip else ph, t)
    return None


def sched_has(sched, A, B):
    """True when the reference schedule has a bout matching A and B with the strict builder matcher."""
    return any((same(e['home_team']['displayName'], A) and same(e['away_team']['displayName'], B))
               or (same(e['home_team']['displayName'], B) and same(e['away_team']['displayName'], A)) for e in sched.values())


def load_bot(repo, gitref):
    files = [f for f in subprocess.check_output(['git', '-C', repo, 'ls-tree', '--name-only', gitref, 'data/']).decode().split() if f.endswith('_odds.json')]
    bot = {}
    for f in files:
        for line in reversed(subprocess.check_output(['git', '-C', repo, 'log', '--format=%H %ct', gitref, '--', f]).decode().splitlines()):
            sha, ct = line.split(); pulled = dt.datetime.fromtimestamp(int(ct), dt.timezone.utc).replace(tzinfo=None)
            try: d = json.loads(subprocess.check_output(['git', '-C', repo, 'show', sha + ':' + f], stderr=subprocess.DEVNULL))
            except Exception: continue
            for x in d.get('fights', []):
                s = x.get('scheduled_utc')
                if not s or pulled > P(s) or P(s).date() < CUT: continue
                A, B = x['fighter_a']['name'], x['fighter_b']['name']; m = x.get('markets', {}).get('moneyline') or []
                ra = next((r for r in m if r.get('label') == A), None); rb = next((r for r in m if r.get('label') == B), None)
                if not ra or not rb: continue
                per = {}
                for k in US_BOT:
                    if k in ra['books'] and k in rb['books'] and max(P(ra['books'][k]['updated']), P(rb['books'][k]['updated'])) <= P(s):
                        pa, pb = am_imp(ra['books'][k]['cost']), am_imp(rb['books'][k]['cost']); per[k] = pa / (pa + pb)
                if per: bot[(A, B)] = dict(a=A, b=B, sched=s, per=per, pulled=pulled)
    return bot


def close_for(bot, ref, sched, A, B, card_date, name_fallback=False):
    """Returns (record or None, reason). record = dict for fighter A as listed on the card."""
    hit = [(r, False) for (a, b), r in bot.items() if gsame(a, A) and gsame(b, B)]
    hit += [(r, True) for (a, b), r in bot.items() if gsame(a, B) and gsame(b, A) and not (gsame(a, A) and gsame(b, B))]
    hit = [(r, fl) for r, fl in hit if 0 <= (P(r['sched']).date() - card_date).days <= 1]
    if len(hit) != 1:
        return None, 'no US-book close in the odds bot history' if not hit else 'more than one odds-bot bout matches'
    r, flip = hit[0]
    rows = dict(r['per']); rc = ref_close(ref, sched, r['a'], r['b'], P(r['sched']))
    if name_fallback and rc is None and not sched_has(sched, r['a'], r['b']):
        # Cards after the locked window only (cards 1-10 keep the locked builder's join exactly).
        # The odds bot's spelling is not in the reference schedule (e.g. "Sergey Spivak" vs "Serghei Spivac"): retry with
        # the card's official names, then turn the result back to the bot's fighter_a.
        rc2 = ref_close(ref, sched, A, B, P(r['sched']))
        if rc2: rc = ((1 - rc2[0]) if flip else rc2[0], rc2[1])
    if rc: rows['REF'] = rc[0]
    if len(rows) < 2: return None, 'fewer than 2 books' + ('' if rc else ' (no reference-book quote at or before the scheduled start)')
    p_bot_a = st.median(rows.values())  # for the bot's fighter_a
    mins = round((P(r['sched']) - max([r['pulled']] + ([rc[1]] if rc else []))).total_seconds() / 60, 1)
    rec = {'p_a': round(round(p_bot_a, 4) if not flip else 1 - round(p_bot_a, 4), 4), 'n_books': len(rows), 'ref_book': bool(rc), 'mins_before': mins}
    # Same as the builder: a bout with 2+ US books and no reference quote still has an official close (ref_book false),
    # but it is reported as missing a quote, so it is written only under --allow-missing.
    return rec, '' if rc else 'no reference-book quote at or before the scheduled start (US books only: written only with --allow-missing)'


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--sharp', required=True); ap.add_argument('--repo', default='.'); ap.add_argument('--ref', default='HEAD')
    ap.add_argument('--slug'); ap.add_argument('--today'); ap.add_argument('--recompute', action='store_true')
    ap.add_argument('--allow-missing', metavar='REASON'); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args(argv)
    venue = os.environ.get('BOOK_REF_VENUE')
    repo = Path(a.repo); today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date()
    man = json.loads((repo / 'data' / 'manifest.json').read_text())
    cards = [c for c in man['cards'] if (not a.slug or c['slug'] == a.slug) and dt.date.fromisoformat(c['date']) >= CUT and dt.date.fromisoformat(c['date']) < today]
    if a.slug and not cards:
        print(f'FAIL: {a.slug} is not a fought card dated {CUT} or later in data/manifest.json'); return 2
    todo = []
    for c in cards:
        p = repo / 'data' / 'cards' / f"{c['slug']}.json"; d = json.loads(p.read_text())
        if a.recompute or 'close_official_status' not in d:  # a card is done once a run has succeeded on it
            todo.append((c, p, d))
    if not todo:
        print('official close: every fought card has been processed; nothing to do'); return 0
    if not venue:  # checked only when a card needs it, so the daily run stays green until then
        print('FAIL: BOOK_REF_VENUE is not set (repository secret) and these fought cards need an official close: '
              + ', '.join(c['slug'] for c, _, _ in todo) + '. No official close was written.'); return 2
    ref, sched = load_ref(a.sharp, venue); bot = load_bot(str(repo), a.ref)
    missing, changed = [], []
    for c, p, d in todo:
        cd = dt.date.fromisoformat(c['date']); t = p.read_text(); n = 0; miss_here = []
        for f in d['fights']:
            A, B = f['fighters'][0]['name'], f['fighters'][1]['name']
            g = d.get('grading_window_index')
            rec, why = close_for(bot, ref, sched, A, B, cd, name_fallback=not (isinstance(g, int) and 1 <= g <= 10))
            if why:
                missing.append(f"{c['slug']} #{f['order']} {f['bout']}: {why}"); miss_here.append(f"#{f['order']} {f['bout']}: {why}")
            if rec is None or (why and not a.allow_missing):
                continue
            if f.get('close_official') != rec:
                f['close_official'] = rec; n += 1
        status = {'run': str(today), 'missing': miss_here, 'override': a.allow_missing if miss_here else None}
        old_status = d.get('close_official_status')
        if not old_status or {k: v for k, v in old_status.items() if k != 'run'} != {k: v for k, v in status.items() if k != 'run'}:
            d['close_official_status'] = status; n += 1
        if n:
            indent = 1 if t.startswith('{\n "') else (2 if t.startswith('{\n  "') else None)
            changed.append((p, json.dumps(d, indent=indent, ensure_ascii=False) + ('\n' if t.endswith('\n') else ''), n, c['slug']))
    if missing and not a.allow_missing:
        print(f'FAIL: {len(missing)} bout(s) on fought cards have no official close. Nothing was written.')
        for m in missing: print('  MISSING ' + m)
        print('Fix the source, or rerun with --allow-missing "<reason>" to write the rest.'); return 2
    if missing:
        log = repo / 'audits' / 'official_close' / 'overrides.log'
        if not a.dry_run:
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open('a') as fh:
                fh.write(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%MZ} allow-missing: {a.allow_missing}\n" + ''.join(f'  {m}\n' for m in missing))
        print(f'WARNING: {len(missing)} bout(s) left without an official close (override: {a.allow_missing})')
        for m in missing: print('  MISSING ' + m)
    for p, text, n, slug in changed:
        if not a.dry_run: p.write_text(text)
        print(f'{slug}: official close updated ({n} change(s) incl. status){" (dry run)" if a.dry_run else ""}')
    if not changed: print('official close: no changes')
    return 0


if __name__ == '__main__':
    sys.exit(main())
