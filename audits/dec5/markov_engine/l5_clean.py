#!/usr/bin/env python3
"""Clean BestFightOdds L5 closing-odds history before momentum is set (Dec 5 card, C4).

BFO fighter pages carry rows that are not fights the fighter had:
  - hypothetical matchups filed under BFO's "Unconfirmed Fights" event;
  - cancelled bouts and replacements left on a UFC event (Filho vs Lucas Rocha, Garry vs Geoff Neal Aug 2023);
  - the same bout twice under two spellings (Yizha / Zha Yi) or two event pages a day apart (Abdullaev);
  - a namesake's bouts (BFO's Bruno Silva page mixes the flyweight and the middleweight);
  - bouts outside the UFC while under contract that never happened (Magomedov vs Tsarukyan, Hype FC).
and some fighters' history is split across two BFO pages (Park: a stub under "Junyong" and the full page).

Rules, applied in this order (UFCStats is the record of UFC and DWCS bouts):
  R0  drop the card being projected (its event slug), and anything dated after it.
  R1  drop rows on an "unconfirmed-fights" event.
  R2  a row on a UFC or DWCS event must match a UFCStats bout: opponent names match and dates within +/-2 days.
      No match: dropped (cancelled, replacement, namesake). Two rows matching one bout: keep the closer name.
  R3  other rows within +/-2 days of each other are one bout: keep the one with prices, else the first.
  R4  a non-UFC row dated inside the fighter's UFC run (between the first and last UFCStats UFC bout) is dropped as
      unconfirmed when his previous UFC bout was a win (still under contract: Magomedov vs Tsarukyan, Hype FC).
      After a UFC loss it is kept and flagged CHECK (a released fighter can fight regionally: G. Santos, WOW FC 2024).
Then the newest 5 kept rows are the L5. Flags: NONE (0 rows), SHORT (fewer than 3), MISSING (UFCStats bouts in
the L5 span that BFO lacks), CHECK (an R4 row kept for a hand check).

  python3 l5_clean.py <bfo_rows.txt> [more_bfo_rows.txt ...] --ufcstats <bouts.txt> --event <slug> --date YYYY-MM-DD
Input formats: see test_l5_clean.py. Output: JSON on stdout (kept L5, every dropped row with its rule, flags).
"""
import argparse, datetime as dt, difflib, json, re, sys, unicodedata

MONTHS = {m: i for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], 1)}
UFC_EVENT = re.compile(r'^(ufc|dana|dwcs|the-ultimate-fighter)')


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z ]', ' ', s.replace('-', ' ')).split()


def pdate(s):
    """'Dec 5th 2026' (BFO) or 'Dec. 05, 2026' (UFCStats)."""
    m = re.match(r'([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})', s.strip())
    return dt.date(int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2))) if m else None


def name_score(a, b):
    """0 = different fighter; 3 exact; 2 same surname or a shared long token; 1 close spelling."""
    A, B = norm(a), norm(b)
    if not A or not B: return 0
    if A == B or ''.join(A) == ''.join(B): return 3
    if A[-1] == B[-1] or any(len(t) >= 4 and t in B for t in A): return 2
    return 1 if difflib.SequenceMatcher(None, ' '.join(A), ' '.join(B)).ratio() >= 0.8 else 0


def read_sections(path, parse):
    out, cur = {}, None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('#'):
            cur = re.sub(r'\s*\(.*\)$', '', line[1:]).strip(); out.setdefault(cur, []); continue
        if cur and line.strip():
            out[cur].append(parse(line))
    return out


def bfo_row(line):
    slug, date, opp, op, lo, hi = (line.split('|') + [''] * 6)[:6]
    return {'event_slug': slug, 'date': date, 'd': pdate(date), 'opponent': opp, 'open': op, 'close_lo': lo, 'close_hi': hi}


def ufc_row(line):
    res, opp, date, kind = (line.split('|') + [''] * 4)[:4]
    return {'result': res, 'opponent': opp, 'd': pdate(date), 'kind': kind or 'UFC'}


def priced(r):
    return bool(re.fullmatch(r'[+-]\d+', r['close_lo'] or '')) and bool(re.fullmatch(r'[+-]\d+', r['close_hi'] or ''))


def key_of(name, keys):
    best = max(keys, key=lambda k: name_score(name, k), default=None)
    return best if best is not None and name_score(name, best) >= 2 else None


def clean(rows, bouts, event_slug, card_date, n=5):
    drops, seen = [], set()
    rows = [r for r in rows if not (r['event_slug'], r['date'], r['opponent']) in seen and not seen.add((r['event_slug'], r['date'], r['opponent']))]
    rows = sorted(rows, key=lambda r: r['d'] or dt.date.min, reverse=True)
    keep = []
    for r in rows:
        if r['event_slug'] == event_slug or (r['d'] and r['d'] >= card_date): drops.append((r, 'R0 this card or later')); continue
        if r['event_slug'].startswith('unconfirmed-fights'): drops.append((r, 'R1 unconfirmed-fights event (hypothetical matchup)')); continue
        keep.append(r)
    ufc_bouts = [b for b in bouts if b['d']]
    run = [b['d'] for b in ufc_bouts if b['kind'] == 'UFC']
    first_ufc, last_ufc = (min(run), max(run)) if run else (None, None)
    claimed, out, checks = {}, [], []
    for r in keep:
        if UFC_EVENT.match(r['event_slug']):
            cands = [(name_score(r['opponent'], b['opponent']), i) for i, b in enumerate(ufc_bouts)
                     if r['d'] and abs((r['d'] - b['d']).days) <= 2 and name_score(r['opponent'], b['opponent']) >= 2]
            if not cands:
                drops.append((r, 'R2 UFC/DWCS row with no UFCStats bout (cancelled, replacement or namesake)')); continue
            sc, i = max(cands)
            if i in claimed:
                prev_sc, prev = claimed[i]
                if sc > prev_sc:
                    out.remove(prev); drops.append((prev, 'R2 duplicate of one UFCStats bout (closer name kept)')); claimed[i] = (sc, r); out.append(r)
                else:
                    drops.append((r, 'R2 duplicate of one UFCStats bout (closer name kept)'))
                continue
            claimed[i] = (sc, r); out.append(r)
        else:
            if first_ufc and r['d'] and first_ufc < r['d'] < last_ufc:
                prev = max((b for b in ufc_bouts if b['kind'] == 'UFC' and b['d'] < r['d']), key=lambda b: b['d'])
                if prev['result'] == 'Win':
                    drops.append((r, 'R4 non-UFC row inside the UFC run after a UFC win (unconfirmed)')); continue
                checks.append(f"CHECK non-UFC bout {r['opponent']} {r['d']} after a UFC {prev['result'].lower()} (possible release; kept)")
            twin = next((o for o in out if not UFC_EVENT.match(o['event_slug']) and o['d'] and r['d'] and abs((o['d'] - r['d']).days) <= 2), None)
            if twin:
                if priced(r) and not priced(twin):
                    out.remove(twin); drops.append((twin, 'R3 same bout listed twice (priced row kept)')); out.append(r)
                else:
                    drops.append((r, 'R3 same bout listed twice (priced row kept)'))
                continue
            out.append(r)
    out.sort(key=lambda r: r['d'] or dt.date.min, reverse=True)
    l5 = out[:n]
    flags = []
    if not l5: flags.append('NONE')
    elif len(l5) < 3: flags.append('SHORT')
    oldest = l5[-1]['d'] if l5 else None
    missing = [b for b in ufc_bouts if b['d'] < card_date and (oldest is None or b['d'] >= oldest)
               and not any(abs((b['d'] - r['d']).days) <= 2 and name_score(r['opponent'], b['opponent']) >= 2 for r in out if r['d'])]
    if missing:
        flags.append('MISSING ' + '; '.join(f"{b['opponent']} {b['d']}" for b in missing))
    return l5, drops, flags + checks


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('bfo', nargs='+'); ap.add_argument('--ufcstats', required=True)
    ap.add_argument('--event', required=True); ap.add_argument('--date', required=True)
    a = ap.parse_args(argv)
    rows = {}
    for p in a.bfo:   # extra files add pages for the same fighter (Park's stub + full page); rows are merged
        for k, v in read_sections(p, bfo_row).items(): rows.setdefault(k, []).extend(v)
    ufc = read_sections(a.ufcstats, ufc_row)
    card = dt.date.fromisoformat(a.date)
    res = {}
    for name, rs in rows.items():
        k = key_of(name, ufc)
        l5, drops, flags = clean(rs, ufc.get(k, []) if k else [], a.event, card)
        if k is None: flags.append('NO UFCSTATS PAGE MATCHED')
        res[name] = {'ufcstats_name': k,
                     'l5': [{x: r[x] for x in ('event_slug', 'date', 'opponent', 'open', 'close_lo', 'close_hi')} for r in l5],
                     'dropped': [{'date': r['date'], 'opponent': r['opponent'], 'event_slug': r['event_slug'], 'rule': why} for r, why in drops if not why.startswith('R0')],
                     'flags': flags}
    json.dump(res, sys.stdout, indent=1, default=str); print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
