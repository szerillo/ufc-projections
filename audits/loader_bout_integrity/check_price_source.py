"""Run the Projections check's opponent guard (scripts/verify_projections.py opponent_errs, OPP-1 / OPP-2) on a publish
export, offline: every fight's price_source dog/fav must strict-match the fight's dog/fav (fighter_names.strict_match),
its price must equal the Feed row's best (or consensus) price, and the bout must exist in the odds file.
python3 -I check_price_source.py <repo> <export.json> <odds.json>"""
import json, sys
repo, exp_p, odds_p = sys.argv[1:4]
sys.path.insert(0, repo + '/scripts')
import verify_projections as V
doc = json.load(open(exp_p)); doc.pop('published_at', None)   # offline: no MP-1 archive lookup
odds = json.load(open(odds_p))
errs = V.opponent_errs(doc, doc['fights'], odds)
for f in doc['fights']:
    ps = f['price_source'] or {}
    print(f"{f['tab']:9} row {f['row']:>2}  {f['dog']} vs {f['fav']}  <- Feed {ps.get('order')}: {ps.get('dog')} vs {ps.get('fav')}")
print(f"fights {len(doc['fights'])}, compared {V.COMPARED['n']}, OPP errors {len(errs)}")
for e in errs: print('  ' + e)
sys.exit(1 if errs else 0)
