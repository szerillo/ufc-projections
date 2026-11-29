#!/usr/bin/env bash
# Usage: run_sim.sh <sandbox dir> <label> [noset]   Runs post_card.yml's steps in order against a local origin.
set -u; S=$1; L=$2; T=2026-11-22; W=$S/run_$L; rm -rf $W; mkdir -p $W; cd $W
step(){ echo "== $1"; shift; "$@"; rc=$?; echo "   exit=$rc"; return $rc; }
step checkout git clone -q --depth 1 --branch sim file://$S/origin.git repo || exit 1
cd repo; export GITHUB_REF_NAME=sim
step self-tests bash -c 'python3 -I scripts/test_guard_card_status.py >/dev/null && python3 -I scripts/test_embed_gate.py >/dev/null && python3 -I scripts/test_official_close_card.py | tail -1' || exit 1
step flip python3 -I scripts/post_card_rebuild.py --today $T || exit 1
step guard bash -c "python3 -I scripts/guard_card_status.py --today $T --official-dir data/official > ../guard.txt; ! grep -q 'G1 stale card' ../guard.txt" || exit 1
step commit-status bash -c 'git -c user.name=post-card-bot -c user.email=b@x add data/manifest.json form/data/index.json form/data/events/ && if git diff --cached --quiet; then echo "   no status change"; else git -c user.name=post-card-bot -c user.email=b@x commit -qm "post-card rebuild (sim)" && git pull -q --rebase && git push -q; fi' || exit 1
step fetch-history bash -c 'git fetch --quiet --shallow-since="$(date -u -d "21 days ago" +%Y-%m-%d)" origin sim; echo "   commits $(git log --oneline | wc -l)"' || exit 1
step sharp-checkout bash -c 'git clone -q --depth 1 --filter=blob:none --sparse https://github.com/szerillo/sharp-tracker.git _sharp && git -C _sharp sparse-checkout set data/mma' || exit 1
if [ "${3:-}" = noset ]; then unset BOOK_REF_VENUE; else set -a; . "${BOOK_REF_ENV:?set BOOK_REF_ENV to the private config path}"; set +a; fi
if [ -n "${ALLOW_MISSING:-}" ]; then step official-close python3 -I scripts/official_close_card.py --sharp _sharp --ref HEAD --today $T --allow-missing "$ALLOW_MISSING"; else step official-close python3 -I scripts/official_close_card.py --sharp _sharp --ref HEAD --today $T; fi; oc=$?
[ $oc = 0 ] || { echo "official close failed ($oc)"; exit $oc; }
step commit-close bash -c 'git add data/cards/ audits/official_close/ 2>/dev/null; if git diff --cached --quiet; then echo "   no close change"; else git -c user.name=post-card-bot -c user.email=b@x commit -qm "official close (sim)" && git pull -q --rebase && git push -q; fi' || exit 1
echo "RUN $L DONE"
