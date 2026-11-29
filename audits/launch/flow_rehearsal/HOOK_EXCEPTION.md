# Pre-push hook: named exception, and the audit-locks push sequence (Nov 29 2026, C1, Kirk's call)

**Kirk's call:** a named exception, no re-lock.

**Where it lives:** the local branch **hook-config fc6fbc4b**. It is never pushed and has no upstream.
- `pre-push-exceptions.tsv`: path, marker, reason.
- `pre-push.sh`: the hook, installed byte-identical as `.git/hooks/pre-push`. The old hook is kept as `.git/hooks/pre-push.before-exception-2026-11-29`.

**What changed in the hook:** it reads the exceptions from `refs/heads/hook-config`, never from the commit being pushed, so a push can't exempt itself. A listed file passes the content rule only if every marker match in it is one of its listed markers. The allowlist rule (read from GitHub's audit-locks) is unchanged and has no exceptions.

**The exception:** these three files, for the markers "KO grid" and "ARCHIVE" only:
- analysis/markov_grading_2026-11-29/README.md
- analysis/markov_grading_2026-11-29/UFC_FN_Prochazka_vs_Stirling_V41b_Output.md
- analysis/markov_grading_2026-11-29/grade_window.py

Reason: the same words are already public in main's markov/UFC_FN_Prochazka_vs_Stirling_V41b_Output.md, and a re-lock would change the lock shas the grading-page check reads.

## Pass rules and dry run (sandbox origin = local bare copy, audit-locks at 4b483497)
| Rule | Result |
|---|---|
| H1 the 3 files pass the content rule, exception logged | PASS (3 "named exception used") |
| H2 a listed file with another marker (sapm_factor) still blocks | PASS (blocked) |
| H3 an unlisted allowlisted file with "KO grid" still blocks | PASS (blocked) |
| H4 the allowlist rule is unchanged | PASS: dac570b2 blocks on the 13 unlisted name-join files |
| H5 with no hook-config branch, the hook behaves like the old one | PASS: both block the same 3 files |
| H6 staged push of the real chain | b7c293a1, fa86146a, b372064b, 268ac808 push clean, one per push. dac570b2 is blocked (H4) |

**Real hook vs GitHub's audit-locks (read-only):**
- Every branch on the push list passes (pages-exclude, launch-week, gate-g2-prep, dec5-golive, noindex-flip-prep, prepublic-qa, public-claims, c4/grading-launch ea6595b2).
- 8c4ed501 as one push fails 46 allowlist lines, while the content rule passes via the 3 exceptions.

## What still has to happen (C4, then Kirk)
1. **The PUBLIC_OK commit for the 13 name-join files must come BEFORE dac570b2, not on top of 8c4ed501.** A commit on top would carry 8c4ed501's tree, and the hook would check it against the old remote list. Proof in the sandbox:
   - an allowlist-only commit on 268ac808, then dac570b2's tree, then 8c4ed501's tree, each with that list;
   - all three push clean;
   - the final tree differs from 8c4ed501 only in analysis/PUBLIC_OK.txt;
   - locked out.json stays b3b3e083.
2. So C4 rebuilds the last two lock commits on a new allowlist-only commit after 268ac808. Every locked file keeps its content and sha256; only the commit shas change. Slot 7 then becomes the new tip in place of 8c4ed501.
3. **Kirk pushes audit-locks one commit at a time, in order:** b7c293a1, fa86146a, b372064b, 268ac808, then the new PUBLIC_OK commit and the two rebuilt locks. Check `git ls-remote` after each push. A single push of the tip fails the allowlist rule by design.
