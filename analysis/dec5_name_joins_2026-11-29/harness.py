#!/usr/bin/env python3
"""Dec 5 name-join audit harness (PREREG.md). argv: repo, sharp-tracker clone, feed json [, event-names out].
Reads the DRAFT list from origin/dec5-golive and the Markov keys from origin/c4/dec5-card11-staging. Prints join, bout, status, note."""
import json, sys, glob, re, difflib, datetime as dt, subprocess  # noqa
R, ST, FEEDF = sys.argv[1:4]
sys.path.insert(0, f'{R}/scripts')
import official_close_card as OC, build_form as BF, guard_card_status as GCS, card_overrides as CO, check_site_projections as CSP
import markov_blocks as MB
DRAFT = subprocess.check_output(['git', '-C', R, 'show', 'origin/dec5-golive:data/official/2026-12-05.DRAFT.txt']).decode()
OFF = [tuple(x.strip() for x in l.split('#')[0].split(' vs ')) for l in DRAFT.splitlines() if ' vs ' in l.split('#')[0]]
feed = json.load(open(FEEDF))['fights']
sched = [e for e in json.load(open(f'{ST}/data/mma/schedule.json')).values() if str(e.get('start','')).startswith('2026-12-05')]
REF = [(e['home_team']['displayName'], e['away_team']['displayName']) for e in sched]
BFO = {}
for l in subprocess.check_output(['git','-C',R,'show','origin/dec5-odds-draft:audits/dec5/odds_draft/fn_adesanya_magomedov_odds_dcode.DRAFT.txt']).decode().splitlines():
    p = l.split('|')
    if len(p) > 3 and p[0].isdigit(): BFO.setdefault(int(p[0]), []).append(p[1])
MK = sorted(set(re.findall(r'^    "([^"]+)": \{', subprocess.check_output(['git', '-C', R, 'show', 'origin/c4/dec5-card11-staging:audits/dec5/markov_engine/fn_adesanya_magomedov_data_block.py']).decode(), re.M)))
DB = {}
for fp in glob.glob(f'{R}/form/data/fighters/*.json'):
    d = json.load(open(fp)); ds = [f['d'] for f in d.get('fights', [])]
    if ds: DB[d['name']] = max(ds)
EDATE = dt.date(2026, 12, 5)
def resolve(nm):  # verbatim copy of build_form's upcoming resolve(), fighters -> DB (name: last fight date)
    best, bs = None, 0
    for cand in DB:
        sc = BF.name_match(nm, cand)
        if sc > bs: best, bs = cand, sc
    if bs >= 2: return best
    n0 = BF.norm(nm).split(); cands = []
    for cand, last in DB.items():
        c0 = BF.norm(cand).split()
        if not c0 or not n0 or c0[0][0] != n0[0][0]: continue
        if (EDATE - dt.date.fromisoformat(last)).days > 1100: continue
        if difflib.SequenceMatcher(None, c0[-1], n0[-1]).ratio() >= 0.83 and \
           (c0[0].startswith(n0[0][:4]) or n0[0].startswith(c0[0][:4]) or difflib.SequenceMatcher(None, c0[0], n0[0]).ratio() >= 0.6):
            cands.append(cand)
    if not cands: return None
    full = BF.norm(nm); cands.sort(key=lambda c: difflib.SequenceMatcher(None, BF.norm(c), full).ratio(), reverse=True)
    return cands[0]
def pair(fn, A, B, rows):
    """rows: list of (x, y). Returns list of (index, flipped) that match."""
    return [(i, False) for i, (x, y) in enumerate(rows) if fn(x, A) and fn(y, B)] + [(i, True) for i, (x, y) in enumerate(rows) if fn(x, B) and fn(y, A)]
FEEDP = [(f['fighter_a']['name'], f['fighter_b']['name']) for f in feed]
out = []
def rec(j, k, status, note=''): out.append((j, k, status, note))
for k, (A, B) in enumerate(OFF, 1):
    # J1 bot to card (gsame); unique hit
    h = pair(OC.gsame, A, B, FEEDP); rec('J1', k, 'PASS' if len(h) == 1 else 'MISS', f'{FEEDP[h[0][0]] if h else "-"}')
    fa, fb = FEEDP[h[0][0]] if h else (None, None)
    # J2 ref schedule: strict same with bot names, then card names
    hs = pair(OC.same, fa or '', fb or '', REF); hc = pair(OC.same, A, B, REF)
    rec('J2', k, 'PASS' if len(hs) == 1 else ('FALLBACK' if len(hc) == 1 else 'MISS'), f'bot names {len(hs)} hit, card names {len(hc)} hit')
    # J4 resolve each feed name to a site fighter; expected = the official (UFCStats) name when it has a file
    for nm, off in ((fa, A), (fb, B)):
        if nm is None: continue
        r = resolve(nm)
        exp = off if off in DB else None
        st = 'PASS' if r == exp else ('WRONG' if r and r != exp else 'DROP')
        rec('J4', k, st, f'{nm} -> {r} (expected {exp})')
    # J5 feed ML labels: name_match(label, feed name) >= 1, first hit must be the right label
    f = feed[h[0][0]] if h else None
    if f:
        labels = [r_.get('label') for r_ in f['markets'].get('moneyline') or []]
        for nm in (fa, fb):
            got = next((l for l in labels if BF.name_match(l or '', nm) >= 1), None)
            rec('J5', k, 'PASS' if got == nm else 'WRONG' if got else 'DROP', f'{nm} -> {got}')
    # J6 Markov attach: event names (resolved or feed) vs Markov card names (official/MK), score >= 2
    ea, eb = (resolve(fa) or fa, resolve(fb) or fb) if f else (None, None)
    if f:
        hits = [(m, BF.pair_match_sq(ea, eb, *m)) for m in OFF]
        good = [m for m, (sc, fl) in hits if sc >= 2]
        rec('J6', k, 'PASS' if good == [(A, B)] else ('DROP' if not good else 'WRONG'), f'event "{ea} vs {eb}" -> {good}')
    # J7 markov_blocks site data by slug of the event name; sherdog/context same(); market_for(feed)
    if f:
        for nm, off in ((ea, A), (eb, B)):
            has = MB.fighter_file(nm) is not None
            rec('J7a', k, 'PASS' if has == (off in DB) else 'DROP', f'{nm}: file {has}, official has file {off in DB}')
            hitk = [x for x in MK if CO.same(x, nm)]
            rec('J7b', k, 'PASS' if hitk == [off] else ('DROP' if not hitk else 'WRONG'), f'{nm} -> {hitk}')
        mo = MB.market_for(FEEDF, ea, eb)
        rec('J7c', k, 'PASS' if mo else 'DROP', str(mo))
    # J8 results (UFCStats names = official) to event bout via GCS.same
    if f:
        ok = GCS.same(A, ea) and GCS.same(B, eb)
        rec('J8', k, 'PASS' if ok else 'DROP', f'{A}/{ea}, {B}/{eb}')
        # J9 official list to event bouts
        ev = [(resolve(x) or x, resolve(y) or y) for x, y in FEEDP]
        n9 = len(pair(GCS.same, A, B, ev)); rec('J9', k, 'PASS' if n9 == 1 else 'DROP' if n9 == 0 else 'WRONG', f'{n9} event bouts')
        # J10 sheet rows (assumed official/BFO spellings) to event names
        for nm_src, (x, y) in (('OFF', (A, B)), ('BFO', tuple(BFO.get(k, ['', ''])))):
            for fn, nmf in ((CO.same, 'card_overrides'), (CSP.same, 'check_site_projections')):
                n10 = len(pair(fn, x, y, ev)); rec('J10', k, 'PASS' if n10 == 1 else 'DROP' if n10 == 0 else 'WRONG', f'{nmf} {nm_src} "{x} vs {y}": {n10}')
    # J11 Markov market_odds keys: the BFO bout holding both official fighters (by name, BFO numbers its own order), exact key
    bfo_pairs = [v for v in BFO.values() if len(v) == 2]
    exact = [v for v in bfo_pairs if set(v) == {A, B}]
    ci = [v for v in bfo_pairs if {x.lower() for x in v} == {A.lower(), B.lower()}]
    rec('J11', k, 'PASS' if exact else ('EXACT-MISS' if ci else 'NOT-IN-BFO'), f'BFO {ci or "-"} vs keys {[A, B]}')
# cross-fighter false matches: every name in every source vs every other bout's official names
allnames = {s: [n for p in rows for n in p] for s, rows in (('FEED', FEEDP), ('REF', REF), ('OFF', OFF))}
for s, ns in allnames.items():
    for nm in ns:
        for k, (A, B) in enumerate(OFF, 1):
            for off in (A, B):
                for fn, lbl in ((OC.gsame, 'gsame'), (OC.same, 'same'), (GCS.same, 'guard.same'), (CO.same, 'co.same'), (CSP.same, 'csp.same')):
                    if fn(nm, off) and nm not in (A, B) and not any(fn(nm, o) and (nm, o) for o in ()) :
                        # count only matches to a fighter other than the intended one
                        own = [o for p in OFF for o in p if OC.gsame(nm, o) or o == nm]
                        if off not in own[:1]: rec('XF', k, 'WRONG', f'{s} "{nm}" ~ "{off}" by {lbl}')
for r in out: print('\t'.join(map(str, r)))
if len(sys.argv) > 4:  # write the event names build_form would bake (resolved, else the feed name), by feed n
    json.dump({str(f['n']): [resolve(f['fighter_a']['name']) or f['fighter_a']['name'], resolve(f['fighter_b']['name']) or f['fighter_b']['name']] for f in feed}, open(sys.argv[4], 'w'), indent=0)
