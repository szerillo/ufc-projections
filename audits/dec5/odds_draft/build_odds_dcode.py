"""DRAFT Dec 5 odds + D-code check. 4-book median (FanDuel, Caesars, BetRivers, Unibet; pipeline Step 1a), median of the
books present when fewer than 4 post; no-vig by multiplicative de-vig of the two medians (display only; the sheet does its own).
D-code (pipeline §4): DOG + 3 or fewer UFC/DWCS bouts + last pre-UFC promotion minor = auto-veto of the dog. Veto only.
Usage: python3 -I build_odds_dcode.py bfo_raw.txt sherdog.txt kdstats.txt out_prefix [card_list.txt]
card_list.txt (optional, Nov 29): the card list (data/official/2026-12-05.DRAFT.txt or the official file, main event first).
When given, fight numbers follow that list (main event = 1), matched on both fighters; 0 or 2+ matches fail loud.
Without it, numbers follow BFO page order (the Nov 27 behaviour, byte for byte)."""
import json, re, statistics, sys
raw, sher, kd, out = sys.argv[1:5]
order = sys.argv[5] if len(sys.argv) > 5 else None
import unicodedata
def norm(n): return "".join(c for c in unicodedata.normalize("NFKD", n) if not unicodedata.combining(c)).lower().strip()
COL = ["Polymarket", "Kalshi", "FanDuel", "Caesars", "BetRivers", "BetWay", "Unibet", "BetMGM", "DraftKings"]
MED4 = ["FanDuel", "Caesars", "BetRivers", "Unibet"]
def imp(o): return 100 / (o + 100) if o > 0 else -o / (-o + 100)
def med(xs):
    xs = sorted(xs); n = len(xs)
    return None if not n else xs[n // 2] if n % 2 else round((xs[n // 2 - 1] + xs[n // 2]) / 2)
rows = []
for l in open(raw):
    if l.startswith("#") or "|" not in l: continue
    n, v = l.rstrip("\n").split("|"); p = dict(zip(COL, [int(x) if x else None for x in v.split(",")])); rows.append((n, p))
feed = {}; ufcn = {}
for l in open(sher):
    m = re.match(r'"([^"]+)":\s*(\{.*?\})', l)
    if m: feed[m.group(1).lower()] = json.loads(m.group(2))["d_code_feeder"],
for l in open(kd):
    m = re.match(r'"([^"]+)":\s*(\{.*?\})', l)
    if m: ufcn[m.group(1).lower()] = json.loads(m.group(2))["ufc_fights"]
ufcn.setdefault("ivan gnizditskiy", 0)
def key(n):
    n = n.lower().replace("junyong", "junyong")
    for k in set(feed) | set(ufcn):
        if k.split()[-1] == n.split()[-1] and k.split()[0][:3] == n.split()[0][:3]: return k
    return n
def same(a, b):
    a, b = norm(a).split(), norm(b).split()
    return a == b or (a[-1] == b[-1] and a[0][:3] == b[0][:3])
card = []
if order:
    for l in open(order, encoding="utf-8"):
        if l.startswith("#") or " vs " not in l: continue
        card.append(tuple(x.strip() for x in l.strip().split(" vs ")))
def fight_no(i, pair):
    if not order: return i // 2 + 1
    hits = [k + 1 for k, (x, y) in enumerate(card) if {0, 1} == {j for j, (n, _) in enumerate(pair) for z in (x, y) if same(n, z)}
            and all(any(same(n, z) for z in (x, y)) for n, _ in pair)]
    if len(hits) != 1: sys.exit(f"ORDER FAIL: {pair[0][0]} vs {pair[1][0]} matches {len(hits)} lines of {order}")
    return hits[0]
L = ["fight|fighter|4-book median|books used|no-vig %|dog|UFC bouts|feeder|D-code"]; D = []; OUT = []
for i in range(0, len(rows), 2):
    pair = rows[i:i + 2]; ms = []
    for n, p in pair:
        used = [b for b in MED4 if p[b] is not None]; ms.append((n, med([p[b] for b in used]), used))
    ia, ib = imp(ms[0][1]), imp(ms[1][1]); nv = [ia / (ia + ib), ib / (ia + ib)]
    dog = 0 if nv[0] < nv[1] else 1
    for j, (n, m, used) in enumerate(ms):
        k = key(n); u = ufcn.get(k); f = feed.get(k, ("n/a (4+ UFC bouts)",))[0]
        is_dog = j == dog; dc = "VETO (D-code)" if is_dog and u is not None and u <= 3 and f == "minor" else ("exempt (major feeder)" if is_dog and u is not None and u <= 3 else "-")
        if dc.startswith("VETO"): D.append(n)
        OUT.append((fight_no(i, pair), j, f"{fight_no(i, pair)}|{n}|{m:+d}|{len(used)}|{nv[j] * 100:.1f}|{'DOG' if is_dog else 'fav'}|{u if u is not None else '4+'}|{f}|{dc}"))
L += [t for _, _, t in (sorted(OUT, key=lambda r: (r[0], r[2].split("|")[1])) if order else OUT)]
if order:
    if len({n for n, _, _ in OUT}) != len(card): sys.exit(f"ORDER FAIL: {len({n for n, _, _ in OUT})} bouts priced, {len(card)} in {order}")
    head = (f"# DRAFT card. BFO pull 2026-11-27 ~09:35 UTC. Fight numbers follow {order.split('/')[-1]} (UFC.com order, read Nov 29; main event = 1). "
            f"Bet card runs first prelim to main event: fight {len(card)} up to fight 1.\n")
else:
    head = "# DRAFT card (UFC.com not yet confirmed). BFO pull 2026-11-27 ~09:35 UTC. Fight numbers follow BFO page order, not UFC.com order.\n"
open(out + ".txt", "w").write(head + "\n".join(L) + "\n")
print("\n".join(L)); print("D-code vetoes:", D)
