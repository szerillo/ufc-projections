#!/usr/bin/env python3
"""Is a card after the window ready to grade? Read-only; prints counts only (no Brier or units: those are quoted only
after a locked recompute, per the reproducibility rule).

S1 card file exists, is in data/manifest.json, and is graded (not upcoming)
S2 it is outside the locked window: no grading_window_index, or one above 10 (1-10 would mix it into the locked tiles)
S3 the post-card official close ran on it: close_official_status present, and every bout either has close_official or is
   listed in status.missing with an override reason
S4 results: the Fight Form event file for the card date is final and every bout on the card matches a bout with a result
   (same name matching as the page), or the card file carries the result itself
Exit 0 READY, 1 NOT READY, 2 cannot run.

  python3 -I audits/dec5/card11_grading/card_state_check.py --slug <card slug> [--repo .]
"""
import argparse, datetime as dt, json, os, sys
from pathlib import Path

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--slug', required=True); ap.add_argument('--repo', default='.')
    a = ap.parse_args(argv); R = Path(a.repo)
    sys.path.insert(0, str(R / 'scripts'))
    try: from guard_card_status import same
    except Exception as e: print(f'CANNOT RUN: scripts/guard_card_status.py not importable ({e})'); return 2
    bad = []
    def ok(name, cond, extra=''):
        if not cond: bad.append(name)
        print(f"  {'ok  ' if cond else 'FAIL'} {name}{(' (' + extra + ')') if extra else ''}")
    p = R / 'data' / 'cards' / f'{a.slug}.json'
    if not p.exists(): print(f'NOT READY: no card file data/cards/{a.slug}.json (C4 builds it from the Markov trio)'); return 1
    C = json.loads(p.read_text()); man = json.loads((R / 'data' / 'manifest.json').read_text())
    m = next((c for c in man['cards'] if c['slug'] == a.slug), None)
    print(f"Card state: {a.slug} ({C.get('date')}, {len(C['fights'])} bouts)")
    ok('S1 in manifest and graded', bool(m) and m.get('status') == 'graded', (m or {}).get('status', 'not in manifest'))
    g = C.get('grading_window_index')
    ok('S2 outside the locked window', g is None or (isinstance(g, int) and g > 10), f'grading_window_index={g}')
    st = C.get('close_official_status'); miss = (st or {}).get('missing') or []
    have = [f for f in C['fights'] if f.get('close_official') and f['close_official'].get('p_a') is not None]
    listed = lambda f: any(x.startswith(f"#{f['order']} ") for x in miss)
    gaps = [f for f in C['fights'] if f not in have and not listed(f)]
    ok('S3 official close ran', st is not None, f"run {st.get('run')}" if st else 'no close_official_status: post-card step has not processed this card')
    if st:
        ok('S3 every bout closed or listed missing', not gaps, f'{len(have)} closed, {len(miss)} listed missing' + (f", unexplained: {', '.join(f['bout'] for f in gaps)}" if gaps else ''))
        ok('S3 missing bouts carry an override reason', not miss or bool(st.get('override')), st.get('override') or ('none needed' if not miss else 'no reason'))
    idx = json.loads((R / 'form' / 'data' / 'index.json').read_text()); d0 = dt.date.fromisoformat(C['date'])
    evs = [e for e in idx.get('events', []) + idx.get('upcoming', []) if e.get('date') and abs((dt.date.fromisoformat(e['date']) - d0).days) <= 1]
    ev = json.loads((R / 'form' / 'data' / 'events' / f"{evs[0]['slug']}.json").read_text()) if evs else None
    ok('S4 event file found', ev is not None, evs[0]['slug'] if evs else 'none within a day of the card date')
    if ev:
        ok('S4 event final', ev.get('status') == 'final', ev.get('status'))
        nores = []
        for f in C['fights']:
            if (f.get('result') or {}).get('winner'): continue
            A, B = [x['name'] for x in f['fighters']]
            x = next((x for x in ev.get('fights', []) if (same(x['a']['name'], A) and same(x['b']['name'], B)) or (same(x['a']['name'], B) and same(x['b']['name'], A))), None)
            if not x or not (x.get('result') or {}).get('kind'): nores.append(f['bout'] + (' (no matching bout)' if not x else ' (no result)'))
        ok('S4 every bout has a result', not nores, f"{len(C['fights']) - len(nores)}/{len(C['fights'])}" + (': ' + '; '.join(nores) if nores else ''))
    print(f'Expected on the page: after-window section with this card; {len(have)} bouts with an official close (minimum for colour is 100).')
    print('READY' if not bad else f'NOT READY: {len(bad)} item(s)')
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main())
