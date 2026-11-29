#!/usr/bin/env bash
# make_c11.sh <repo checkout> <out dir> : copy of the site with a synthetic card 11 (card 10 under a new slug, no window index)
set -e; R=$1; O=$2; rm -rf $O; mkdir -p $O; cp -r $R/index.html $R/form $R/data $O/
python3 - "$O" <<'P'
import json, sys
O = sys.argv[1]; s10 = 'ufc-fight-night-prochazka-vs-stirling'; s11 = 'zz-synthetic-card-11'
c = json.load(open(f'{O}/data/cards/{s10}.json')); c.pop('grading_window_index', None); c['slug'] = s11
json.dump(c, open(f'{O}/data/cards/{s11}.json', 'w'))
m = json.load(open(f'{O}/data/manifest.json')); e = dict(next(x for x in m['cards'] if x['slug'] == s10)); e['slug'] = s11
m['cards'].insert(0, e); json.dump(m, open(f'{O}/data/manifest.json', 'w'), indent=1)
print('synthetic card 11 added:', s11)
P
