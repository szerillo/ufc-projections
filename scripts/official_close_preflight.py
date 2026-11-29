#!/usr/bin/env python3
"""Official-close preflight for an upcoming card (read-only; writes nothing).

Run before a card so the post-card official close (scripts/official_close_card.py) will not fail loud the morning
after. Uses the same joins as that step:
  - reference book: the sharp-tracker schedule join (strict same()) and two-sided ml quotes for the bout;
  - US books: the odds-bot file for the card date, joined with the grader's gsame();
  - collisions: a list bout that matches 2+ schedule or odds-bot bouts (the Almabayev case), or two list bouts that
    match each other's fighters (same-surname pairs).
The reference book is never named: it is read from BOOK_REF_VENUE.

  BOOK_REF_VENUE=... python3 -I scripts/official_close_preflight.py --list FILE --date YYYY-MM-DD --sharp DIR [--repo .] [--ref origin/main]

FILE: one "A vs B" per line, # comments allowed (the data/official list format). Exit 0 READY, 1 NOT READY, 2 cannot run.
"""
import argparse, collections, datetime as dt, glob, gzip, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import official_close_card as OC
from official_close_card import same, gsame


def read_list(p):
    out = []
    for line in open(p, encoding='utf-8'):
        line = line.split('#')[0].strip()
        if ' vs ' in line:
            a, b = [x.strip() for x in line.split(' vs ', 1)]
            out.append((a, b))
    return out


def ref_quotes(sharp, venue, ids):
    n = collections.Counter()
    for fp in sorted(glob.glob(f'{sharp}/data/mma/live/*.jsonl.gz') + glob.glob(f'{sharp}/data/mma/ticks/*.jsonl.gz')):
        seen = {}
        for line in gzip.open(fp, 'rt'):
            q = json.loads(line)
            if q.get('event_id') in ids and q.get('venue') == venue and q.get('market') == 'ml' and q.get('american') is not None:
                seen.setdefault((q['event_id'], q['ts']), set()).add(q['side'])
        for (eid, _), sides in seen.items():
            if {'home', 'away'} <= sides: n[eid] += 1
    return n


def bot_fights(repo, ref, day):
    """Odds-bot file at ref with a fight on day or the day after; every distinct name pair across the file's history
    (the post-card step reads the history, so a respelled fighter shows up as a second bout, as in the Almabayev case)."""
    on = lambda x: x.get('scheduled_utc') and 0 <= (dt.date.fromisoformat(x['scheduled_utc'][:10]) - day).days <= 1
    files = [f for f in subprocess.check_output(['git', '-C', repo, 'ls-tree', '--name-only', ref, 'data/']).decode().split() if f.endswith('_odds.json')]
    for f in files:
        d = json.loads(subprocess.check_output(['git', '-C', repo, 'show', f'{ref}:{f}']))
        if not any(on(x) for x in d.get('fights', [])): continue
        pairs = {}
        for sha in subprocess.check_output(['git', '-C', repo, 'log', '--format=%H', ref, '--', f]).decode().split():
            try: v = json.loads(subprocess.check_output(['git', '-C', repo, 'show', f'{sha}:{f}'], stderr=subprocess.DEVNULL))
            except Exception: continue
            for x in v.get('fights', []):
                if on(x): pairs[(x['fighter_a']['name'], x['fighter_b']['name'])] = x
        return f, list(pairs.values())
    return None, []


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', required=True); ap.add_argument('--date', required=True); ap.add_argument('--sharp', required=True)
    ap.add_argument('--repo', default='.'); ap.add_argument('--ref', default='origin/main')
    a = ap.parse_args(argv)
    venue = os.environ.get('BOOK_REF_VENUE')
    if not venue: print('CANNOT RUN: BOOK_REF_VENUE is not set'); return 2
    day = dt.date.fromisoformat(a.date); bouts = read_list(a.list)
    if not bouts: print('CANNOT RUN: no "A vs B" lines in ' + a.list); return 2
    sched = json.load(open(f'{a.sharp}/data/mma/schedule.json'))
    sched = {k: e for k, e in sched.items() if 0 <= (dt.date.fromisoformat(e['start'][:10]) - day).days <= 1}
    nq = ref_quotes(a.sharp, venue, set(sched))
    bf, bot = bot_fights(a.repo, a.ref, day)
    # The post-card step's own join (odds bot history, bot-name schedule join, card-name fallback for cards after the
    # window), so this preflight cannot say READY when the step would fail.
    if bf:
        oref, osched = OC.load_ref(a.sharp, venue); obot = OC.load_bot(a.repo, a.ref)
    problems = []
    print(f'Official-close preflight {a.date}: {len(bouts)} list bouts | reference schedule {len(sched)} bouts | '
          f'odds bot {"file " + bf + " with " + str(len(bot)) + " bouts" if bf else "NO FILE for this date at " + a.ref}')
    for i, (A, B) in enumerate(bouts, 1):
        notes = []
        sh = [e for e in sched.values() if (same(e['home_team']['displayName'], A) and same(e['away_team']['displayName'], B))
              or (same(e['home_team']['displayName'], B) and same(e['away_team']['displayName'], A))]
        if len(sh) != 1: notes.append(f'reference schedule matches {len(sh)}')
        q = nq.get(sh[0]['event_id'], 0) if len(sh) == 1 else 0
        if len(sh) == 1 and not q: notes.append('no two-sided reference quote yet')
        if bf:
            bh = [x for x in bot if (gsame(x['fighter_a']['name'], A) and gsame(x['fighter_b']['name'], B))
                  or (gsame(x['fighter_a']['name'], B) and gsame(x['fighter_b']['name'], A))]
            if len(bh) != 1: notes.append(f'odds-bot matches {len(bh)}')
        clash = [j for j, (C, D) in enumerate(bouts, 1) if j != i and ((gsame(A, C) and gsame(B, D)) or (gsame(A, D) and gsame(B, C)))]
        if clash: notes.append('list bout also matches #' + ','.join(map(str, clash)))
        if bf:
            rec, why = OC.close_for(obot, oref, osched, A, B, day, name_fallback=True)
            if why and not (rec and 'no reference-book quote' in why and not q):
                notes.append('post-card step: ' + why)
        if notes: problems.append((i, A, B, notes))
        print(f'  {"ok  " if not notes else "FIX "} #{i:<2} {A} vs {B} | ref quotes {q}' + (' | ' + '; '.join(notes) if notes else ''))
    extra = [e for e in sched.values() if not any((same(e['home_team']['displayName'], A) and same(e['away_team']['displayName'], B))
             or (same(e['home_team']['displayName'], B) and same(e['away_team']['displayName'], A)) for A, B in bouts)]
    for e in extra: print(f'  NOTE reference schedule bout not on the list: {e["home_team"]["displayName"]} vs {e["away_team"]["displayName"]}')
    if not bf: problems.append((0, '', '', ['no odds-bot file for the card date: no US-book close can be built']))
    print(('READY' if not problems else f'NOT READY: {len(problems)} item(s)') + ' (the reference quote count keeps growing until the start; rerun Friday)')
    return 0 if not problems else 1


if __name__ == '__main__':
    sys.exit(main())
