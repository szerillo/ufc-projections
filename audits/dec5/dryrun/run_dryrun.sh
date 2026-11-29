#!/usr/bin/env bash
# run_dryrun.sh <work dir> : Dec 5 dry run, D1-D8. Uses /tmp/locked_out.json and the locked after-window grader copy.
set -u; W=$1; S=ufc-fight-night-adesanya-vs-magomedov; T=2026-12-06; export NODE_PATH=/tmp/jsd/node_modules
set -a; . ${BOOK_REF_ENV:?private config}; set +a
rm -rf $W && mkdir -p $W && git clone -q ${REPO_SRC:?local clone of ufc-projections} $W/repo && git -C $W/repo checkout -q c4/grading-launch
cd $W/repo; python3 -I ${DRY:?this folder}/build_sandbox.py . $W/results.txt
r(){ echo "== $1"; shift; "$@"; echo "   exit=$?"; }
r "D1 preflight" python3 -I scripts/official_close_preflight.py --list /tmp/dec5_draft.txt --date 2026-12-05 --sharp ${SHARP:?sharp-tracker checkout} --repo . --ref HEAD
r "D2 flip" python3 -I scripts/post_card_rebuild.py --today $T
r "D2 guard" bash -c "python3 -I scripts/guard_card_status.py --today $T --official-dir data/official | grep -c 'G1 stale' ; true"
git -c user.name=dry -c user.email=d@x commit -qam "dry: flip" >/dev/null 2>&1
r "D3 official close" python3 -I scripts/official_close_card.py --sharp ${SHARP:?sharp-tracker checkout} --ref HEAD --today $T
python3 - <<'E'
import json
c = json.load(open('data/cards/ufc-fight-night-adesanya-vs-magomedov.json')); st = c.get('close_official_status')
print('   status:', json.dumps(st)[:300])
for f in c['fights']:
    co = f.get('close_official') or {}
    print(f"   #{f['order']:<2} {f['bout'][:44]:44s} p_a={co.get('p_a')} books={co.get('n_books')} ref={co.get('ref_book')}  card A odds {f['fighters'][0]['market_odds']}")
E
git -c user.name=dry -c user.email=d@x commit -qam "dry: close" >/dev/null 2>&1
r "D4 results" python3 -I scripts/post_card_rebuild.py --today $T --results $W/results.txt
git -c user.name=dry -c user.email=d@x commit -qam "dry: results" >/dev/null 2>&1
git -C ${REPO_SRC:?local clone of ufc-projections} show origin/c4/card11-grading-runbook:audits/dec5/card11_grading/card_state_check.py > $W/card_state_check.py
r "D5 card state" python3 -I $W/card_state_check.py --slug $S --repo .
r "D6 G3" node audits/launch/grading_page_check.js --locked /tmp/locked_out.json --root .
r "D7 grader" python3 -I ${AW_LOCK:?locked after-window files}/grade_after_window.py --repo . --out $W/c11_out.json
r "D7 A-E" node ${AW_LOCK:?locked after-window files}/check_after_window.js --locked /tmp/locked_out.json --root . --after-json $W/c11_out.json --g3 audits/launch/grading_page_check.js
r "D7 visual" python3 -I audits/launch/grading_page_visual_check.py --root . --label dec5 --out $W/shots
git -c user.name=dry -c user.email=d@x commit -qam "dry: done" >/dev/null 2>&1
r "D8 rerun flip" python3 -I scripts/post_card_rebuild.py --today $T --results $W/results.txt
r "D8 rerun close" python3 -I scripts/official_close_card.py --sharp ${SHARP:?sharp-tracker checkout} --ref HEAD --today $T
echo "D8 files changed by the rerun: $(git status --short | wc -l)"
