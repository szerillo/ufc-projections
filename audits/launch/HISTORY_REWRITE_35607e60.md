# History rewrite to remove the stake figure in 35607e60 (PREPARED, NOT RUN)

Sean decides; Kirk runs it. It is a destructive remote action (force-push), so nothing here has been run against GitHub.

## What and why
- **The commit:** 35607e60 (branch methodology-page, Nov 29) added audits/launch/methodology_review_2026-11-29.md. That file held a unit-stake figure that the public scan blocks.
- **Already fixed:** a8681c6f fixed the text, but the figure stays readable in 35607e60's diff because the repo is public.
- **What the rewrite does:** squash 35607e60 + a8681c6f into one commit whose tree is byte-identical to a8681c6f, then rebuild the one branch that sits on top.

## Refs affected (checked Nov 29 ~11:05Z; recheck both heads before running)

| Ref | Contains 35607e60 | Action |
|---|---|---|
| origin/methodology-page (a8681c6f) | yes | Replace with the squashed commit |
| origin/public-claims (bbbd9af0) | yes (built on methodology-page) | Rebase its 3 commits onto the squashed commit |
| Any other branch, tag or PR ref | no (`git branch -r --contains`, no tags, no PR refs) | none |
| main, audit-locks | no | none |

## Before running
- **public-claims has a local, unpushed commit 159b5190** (two more post-hoc labels). If Sean approves it, push it first. Then recheck the head and use its full SHA in the step 1 check and the force-with-lease line. Otherwise the remote head bbbd9af0 stays as written.
- **Replay with this rewrite applied (Nov 29 ~11:40Z):** squashed methodology-page 4ac130be and rebased public-claims 393374b2 (rebuilt as ef51ff3c to include local 159b5190), both built with commit-tree in the local repo and never pushed. Then the full launch order merged on a scratch copy of main. Trees identical; 35607e60 not in the merged history; the stake figure appears 0 times. Results are in GO_PUBLIC_CHECKLIST.md section 2.

## Dry run (Nov 29, throwaway clone, nothing pushed)
- **methodology-page:** 1 commit; tree identical to a8681c6f; the stake figure appears 0 times in its history.
- **public-claims:** its commits on top of the squashed one; tree identical to the original head (dry run on 044c0269); the stake figure appears 0 times; 35607e60 is no longer an ancestor.

## Commands (run from a clean clone; check both remote heads first)
```bash
git fetch origin
test "$(git rev-parse origin/methodology-page)" = a8681c6fc04f795124b5798d12030ac58e687145 || echo STOP   # use the full SHA; stop if the branch moved
test "$(git rev-parse origin/public-claims)"   = bbbd9af0ec2c9a882cbd28fb13df94cfb6a85065 || echo STOP

# 1. Backup, kept locally only (pushing a backup ref would publish the figure again)
git bundle create ~/rewrite-backup-35607e60.bundle origin/methodology-page origin/public-claims

# 2. Squashed methodology-page
git switch -c mp-clean 6e2d8a25
git restore --source=a8681c6f --staged --worktree :/
git commit -m "Launch item 7 DRAFT: How the numbers work page, About slimmed, card notes off public pages, stale Markov claims fixed; review doc"
test "$(git rev-parse HEAD^{tree})" = "$(git rev-parse a8681c6f^{tree})" || echo STOP

# 3. public-claims onto it
git switch -c pc-clean origin/public-claims
git rebase --onto mp-clean a8681c6f pc-clean
test "$(git rev-parse HEAD^{tree})" = "$(git rev-parse origin/public-claims^{tree})" || echo STOP
git log -p 6e2d8a25..pc-clean | grep -cE '0\.05[u]'     # must print 0 (the old history prints 2)

# 4. Force-push both, only if the remote still has the old heads
git push --force-with-lease=methodology-page:a8681c6fc04f795124b5798d12030ac58e687145 origin mp-clean:methodology-page
git push --force-with-lease=public-claims:bbbd9af0ec2c9a882cbd28fb13df94cfb6a85065 origin pc-clean:public-claims
git ls-remote origin methodology-page public-claims     # confirm the new SHAs
```

## Rollback
```bash
git fetch ~/rewrite-backup-35607e60.bundle 'refs/remotes/origin/*:refs/restore/*'
git push --force-with-lease=methodology-page:<new SHA> origin refs/restore/methodology-page:methodology-page
git push --force-with-lease=public-claims:<new SHA> origin refs/restore/public-claims:public-claims
```

## Limits and follow-ups
- **GitHub can still serve the old commit by SHA for a while after the force-push.** A direct URL to 35607e60 works until GitHub garbage-collects unreachable objects. For a full purge, Sean asks GitHub Support to remove cached views of that commit. Existing clones and forks keep it regardless.
- **Every worktree on those two branches must reset after the rewrite:** `git fetch && git reset --hard origin/<branch>`. That is C1's /tmp/meth and /tmp/pclaims; C4 has none.
- **Docs that quote a8681c6f or the public-claims head will point to old SHAs.** Those are LAUNCH_WEEK.md, GO_PUBLIC_CHECKLIST.md, public_claims_2026-11-29.md and the merge rehearsal report. Update them to the new SHAs after the push. The merge order and version plan don't change (same trees).
- **Timing:** do it before noindex comes off (G10), and before methodology-page or public-claims merge to main. After a merge, main's history would need rewriting too, which is much bigger.
