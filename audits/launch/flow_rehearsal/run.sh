#!/bin/bash
# Go-public flow rehearsal in a sandbox: a local bare repo stands in for GitHub; nothing reaches github.com.
export GIT_EDITOR=true GIT_MERGE_AUTOEDIT=no LANG=C.UTF-8
S=/tmp/sbx; SRC="${1:?usage: run.sh <source repo checkout>}"; LOG=$S/log.txt; : > $LOG
rm -rf $S/origin.git $S/work $S/site $S/mainwt; git worktree prune -C $SRC 2>/dev/null
git clone -q --bare --no-local $SRC $S/origin.git    # a copy, so no push (and no pre-push hook) is involved
cd $S/origin.git
git fetch -q $SRC 'refs/tmp/*:refs/tmp/*' 'refs/remotes/origin/*:refs/remotes/origin/*'
for r in $(git for-each-ref --format='%(refname)' refs/heads refs/tags); do git update-ref -d $r; done
setref(){ sha=$(git -C $SRC rev-parse $2) && git cat-file -e $sha && git update-ref refs/heads/$1 $sha || { echo "SEED FAIL: $1 <- $2"; exit 1; }; }
setref main origin/main; setref audit-locks origin/audit-locks; setref dec5-cards-entry origin/dec5-cards-entry
setref pages-exclude pages-exclude; setref launch-week launch-week; setref mobile-fixes origin/mobile-fixes
setref methodology-page refs/tmp/mp-clean; setref public-claims refs/tmp/pc-clean; setref c4/grading-launch origin/c4/grading-launch
setref prepublic-qa prepublic-qa; setref dec5-golive dec5-golive; setref noindex-flip-prep noindex-flip-prep
setref c4/audit-locks-name-joins-2026-11-29 origin/c4/audit-locks-name-joins-2026-11-29
for r in $(git for-each-ref --format='%(refname)' refs/tmp refs/remotes); do git update-ref -d $r; done
git symbolic-ref HEAD refs/heads/main; git config --unset remote.origin.url 2>/dev/null; ls hooks | grep -v sample
git clone -q $S/origin.git $S/work && cd $S/work && git config user.name rehearsal && git config user.email r@local
say(){ echo "$*" | tee -a $LOG; }
serve_check(){ pkill -f "http.server 8897" 2>/dev/null; sleep 1; git -C $S/work worktree prune;  # local Pages build of sandbox main, served, then the real post_merge_check against it
  rm -rf $S/site $S/mainwt; git worktree prune; git worktree add -q --detach $S/mainwt origin/main || { say "   STOP: worktree"; return 1; }
  bash /tmp/ghp/pages_build.sh $S/mainwt $S/site >/dev/null 2>&1 || { say "   PAGES BUILD FAILED"; return 1; }
  (python3 -m http.server 8897 --bind 127.0.0.1 --directory $S/site >/dev/null 2>&1 &); sleep 1
  [ "$(curl -s http://127.0.0.1:8897/index.html | sha256sum | cut -c1-12)" = "$(sha256sum $S/site/index.html | cut -c1-12)" ] || { say "   local server not serving the new build"; return 1; }
  out=$(python3 -I scripts/post_merge_check.py --base http://127.0.0.1:8897 --ref origin/main 2>&1); rc=$?
  say "   post_merge_check exit $rc: $(echo "$out" | tail -1)"; return $rc
}
step(){ n=$1; br=$2; v=$3
  say "== step $n: $br (planned app.js v$v)"
  git fetch -q origin; git checkout -q -B "$br" "origin/$br" || { say "   STOP: cannot check out origin/$br"; exit 1; }
  if ! git merge -q --no-edit origin/main >/dev/null 2>&1; then
    U=$(git diff --name-only --diff-filter=U | tr '\n' ' '); say "   merge origin/main conflicts: $U"
    for f in $U; do case $f in
      index.html) python3 /tmp/fixidx.py $v;;
      audits/MAIN_AT_CHECK.txt) git checkout --theirs -- $f;;
    esac; done
    left=""; for f in $U; do grep -q '<<<<<<<' "$f" && left="$left $f"; done
    [ -n "$left" ] && { say "   STOP: unresolved$left"; exit 1; }
    git add -A; git commit -q --no-edit
  fi
  cur=$(grep -o 'app.js?v=[0-9]*' index.html | cut -d= -f2)
  if ! git diff --quiet origin/main HEAD -- form/app.js && [ "$cur" -le "$(git show origin/main:index.html | grep -o 'app.js?v=[0-9]*' | cut -d= -f2)" ]; then
    sed -i "s/app.js?v=$cur/app.js?v=$v/" index.html; git commit -qam "cache: app.js v$v"; say "   bumped app.js to v$v on the branch"; fi
  ss=$(REPO=$PWD python3 audits/fn_prochazka_stirling/served_set_check.py 2>&1); say "   served-set: $(echo "$ss" | sed -n 2p | cut -c1-110) | $(echo "$ss" | sed -n 4p | cut -c1-60)"
  m=$(git rev-parse origin/main); echo "$m  origin/main at the go-public rehearsal step $n ($br), served-set re-check. Change only after re-running that check." > audits/MAIN_AT_CHECK.txt
  git commit -qam "re-pin MAIN_AT_CHECK to ${m:0:8} (step $n)"
  out=$(BR="$br" SLUG="${SLUG:-ufc_334}" bash scripts/merge_main.sh 2>&1); rc=$?
  echo "$out" > $S/merge_$n.txt
  say "   merge_main.sh exit $rc: $(echo "$out" | grep -E 'MERGE (READY|FAIL)|REFUSE' | head -2 | cut -c1-200)"
  [ $rc = 0 ] || { say "   STOP at step $n"; exit 1; }
  git push -q origin _merge:main && git fetch -q origin
  say "   pushed (sandbox) main = $(git rev-parse --short=8 origin/main); app.js v$(git show origin/main:index.html | grep -o 'app.js?v=[0-9]*' | cut -d= -f2) css v$(git show origin/main:index.html | grep -o 'style.css?v=[0-9]*' | cut -d= -f2)"
  serve_check || { say "   STOP at step $n (post_merge_check)"; exit 1; }
}
step 1 dec5-cards-entry 38
step 1b pages-exclude 38
step 2 launch-week 38
step 3 mobile-fixes 39
step 4 methodology-page 40
step 5 public-claims 41
say "== step 7 (slot): fast-forward audit-locks to 8c4ed501"
git push -q origin origin/c4/audit-locks-name-joins-2026-11-29:refs/heads/audit-locks && say "   audit-locks = $(git ls-remote origin refs/heads/audit-locks | cut -c1-8) (fast-forward accepted)"
step 6 c4/grading-launch 43
step 8 prepublic-qa 44
( SLUG=fn_adesanya_magomedov step 9 dec5-golive 44 ) || say "   step 9 not merged in the sandbox (see above); step 10 continues on main without it"
git fetch -q origin
step 10 noindex-flip-prep 44
say "== done: sandbox main $(git rev-parse --short=8 origin/main), tree $(git rev-parse --short=8 origin/main^{tree})"
