#!/usr/bin/env python3
"""Reader-facing lint for served Markov files (markov/*.md, *.flags.json, *_Raw_Stats.csv).

    python3 -I scripts/served_text_lint.py markov/UFC_335_Oliveira_vs_Lopes_*      # named files
    python3 -I scripts/served_text_lint.py --changed [REF]                         # markov/ files changed since REF (default origin/main)

Files under markov/ are served on Pages, so they follow the reader-facing rule: no notes to people or chats, no open
questions or to-dos, no edit history, no sheet-column labels. On Dec 7 2026 this took seven review rounds by hand because
each round used a slightly wider grep. This is that final pattern list in one place, so a doc is checked once, before the
wiring commit. Exit 0 = clean, 1 = hits (each printed as file:line: rule: text).

The one exempt line is the parser anchor heading "## SHEET INPUT TABLE: ..." (markov_md_to_json.SHEET_HEAD). Lines that
state a fact and happen to match (rare) are reworded, not exempted: an exemption list is how the grep drifted.
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RULES = [
    ("person or chat", r"\b(?:kirk|sean|claude)\b|\bC[0-9]\b"),
    ("open question or to-do", r"open question|\bTODO\b|confirm"),
    ("edit history", r"swap|earlier run|re-?run|previously|updated|fixed|unchanged"),
    ("sheet-column label", r"\bcol [A-Z]\b|Calculator [A-Z]\b|\bAP/AQ\b"),   # plus "sheet input table" off the anchor line
]
COLS = RULES[3][1]
ANCHOR = re.compile(r"^## SHEET INPUT TABLE\b")


def lint_text(text, name="<text>"):
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        for rule, pat in RULES:
            # people, to-dos and edit history match in any case; column labels are case-sensitive on the letter ("col J")
            m = re.search(pat, line, 0 if rule == "sheet-column label" else re.I)
            if rule == "sheet-column label":
                m = m or re.search(r"sheet input table", line, re.I)
                if m and ANCHOR.match(line) and not re.search(COLS, line):
                    m = None
            if m:
                hits.append((name, i, rule, line.strip()[:160]))
    return hits


def changed_files(ref="origin/main"):
    out = subprocess.run(["git", "-C", str(REPO), "diff", "--name-only", "--diff-filter=AM", ref, "--", "markov/"],
                         capture_output=True, text=True, check=True).stdout.split()
    return [REPO / p for p in out]


def main(argv):
    if "--changed" in argv:
        i = argv.index("--changed"); ref = argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith("--") else "origin/main"
        files = changed_files(ref); argv = [a for a in argv if a not in ("--changed", ref)]
    else:
        files = [Path(a) for a in argv if not a.startswith("--")]
    if not files:
        print("served_text_lint: no files to check"); return 0
    hits = []
    for f in files:
        hits += lint_text(Path(f).read_text(encoding="utf-8"), str(f))
    for name, i, rule, line in hits:
        print(f"{name}:{i}: {rule}: {line}")
    print(f"served_text_lint: {len(files)} files, {len(hits)} hits")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
