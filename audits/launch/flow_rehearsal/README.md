# Go-public merge flow rehearsal (Nov 29 2026, C1; sandbox only, nothing reached GitHub)

Earlier replays used plain `git merge`. This run uses the real per-step flow from GO_PUBLIC_CHECKLIST for steps 1 to 10:
1. merge origin/main into the branch (index.html cache-line conflicts resolved to the planned version; app.js bumped when it changed);
2. served-set check (audits/fn_prochazka_stirling/served_set_check.py);
3. re-pin audits/MAIN_AT_CHECK.txt to that main, committed on the branch;
4. `BR=<branch> scripts/merge_main.sh`;
5. "push" `_merge:main`;
6. a local GitHub Pages build of the new main, served on 127.0.0.1, then `scripts/post_merge_check.py --base http://127.0.0.1:8897`.

**Sandbox.** "origin" is a bare copy of this repo (`git clone --bare --no-local`, so nothing is pushed out of the checkout). It has no GitHub URL. Its branches are set to the GO_PUBLIC heads, including the rewrite dry-run refs mp-clean 4ac130be and pc-clean ef51ff3c for steps 4 and 5. The slot-7 audit-locks fast-forward to 8c4ed501 is done before step 6.

**Rerun:** `bash audits/launch/flow_rehearsal/run.sh <source repo checkout>`. It needs /tmp/ghp (github-pages 233), /tmp/fixidx.py and the refs above. Log: log_2026-11-29.txt.

## Result (run 4; runs 1 to 3 stopped on harness bugs, all fixed: missing refs/tmp seed refs, a stale server, a stale worktree)
| Step | merge_main.sh | post_merge_check (local build) | Versions after |
|---|---|---|---|
| 1 dec5-cards-entry | MERGE READY | PASS | v38 / v26 |
| 1b pages-exclude | MERGE READY | PASS (excluded paths skipped) | v38 / v26 |
| 2 launch-week | MERGE READY | PASS | v38 / v26 |
| 3 mobile-fixes | MERGE READY | PASS | v39 / v27 |
| 4 methodology-page (rewritten) | index.html conflict resolved v40; MERGE READY | PASS | v40 / v27 |
| 5 public-claims (rewritten) | MERGE READY | PASS | v41 / v27 |
| 7 audit-locks fast-forward to 8c4ed501 | accepted (sandbox) | n/a | n/a |
| 6 c4/grading-launch d528be90 | index.html conflict resolved v43; MERGE READY | PASS | v43 / v27 |
| 8 prepublic-qa b631073c | v44 bump commit on the branch; MERGE READY | PASS | v44 / v27 |
| 9 dec5-golive 6a78b96a | **refused at the embed gate, as designed**: the Dec 5 embeds aren't built before Sean publishes (Friday). Card guard PASS | n/a | n/a |
| 10 noindex-flip-prep | MERGE READY | PASS | v44 / v27 |

- **Same result as the replay.** Final sandbox main 4116dbcd differs from the scratch replay 9e995af5 only in audits/ (re-pins, served-set notes) and step 9's two files (the DRAFT list and the rehearse_go_live.sh fix).
- **Step 9 order.** dec5-golive still merges clean on top of step 10 (merge-tree exit 0), so Friday's step 9 can follow step 10.
- **Re-pins.** Each step adds one re-pin commit on its branch, and the re-pins never conflict with each other. The push list shas will therefore change at merge time; this is expected.

## Found: Kirk's audit-locks fast-forward is blocked by this checkout's pre-push hook
The hook (.git/hooks/pre-push here) reads its allowlist from GitHub's audit-locks (4b483497). It refuses any pushed commit whose analysis/ files aren't on that list, and it refuses engine-output markers. Pushing 8c4ed501 would fail on both:
1. **Allowlist.** The two PUBLIC_OK-only commits in the chain (b7c293a1, b372064b) cover the first two locks. The name-join locks dac570b2 and 8c4ed501 add 13 files (analysis/dec5_name_joins_2026-11-29/*) that no PUBLIC_OK commit lists.
2. **Content.** Three locked files match the marker pattern ("KO grid", "ARCHIVE"): markov_grading README.md, UFC_FN_Prochazka_vs_Stirling_V41b_Output.md and grade_window.py. They have been in the chain since fa86146a. The same markers are already public in main's markov/UFC_FN_Prochazka_vs_Stirling_V41b_Output.md (6 hits; the locked copy differs from it in 11 lines).

The hook was not bypassed. The sandbox was seeded by a copy, not a push.
