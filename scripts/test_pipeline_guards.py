#!/usr/bin/env python3
"""Tests for the Dec 8 pipeline guards (no network).
  1. markov_md_to_json.sheet_rows: both heading spellings parse; a renamed heading or a dropped row fails loudly.
  2. Every served Markov doc in markov/ parses with table rows == ARCHIVE lines (would have caught the Dec 7 rename).
  3. served_text_lint: a planted note to a person, an open question, edit history and a column label are each caught;
     the parser-anchor heading is not.
  4. fetch_odds.match_by_fighters: a renamed event is found by its fighters; an unrelated card is not.
  5. card_preflight: an empty repo reports every step MISSING with step 1 first; a complete fake repo is all OK.
  6. UFC 335 feed spellings join their card fighters; two different Santoses do not.
  python3 -I scripts/test_pipeline_guards.py     -> exit 0 when all pass
"""
import glob, json, re, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import markov_md_to_json as m2j, served_text_lint as lint, card_preflight as pf
import importlib.util
spec = importlib.util.spec_from_file_location("fetch_odds", HERE / "fetch_odds.py"); fo = importlib.util.module_from_spec(spec); spec.loader.exec_module(fo)
fails = []
def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name); ok or fails.append(name)

ROWS = "| Fight | Underdog |\n|---|---|\n| 1 | A (+100) |\n| 2 | B (+120) |\n\nnext\n"
for head in ("## SHEET INPUT TABLE: DOG WIN % + DECISION SHARE OF EACH FIGHTER'S WINS\n", "## DOG WIN % + DECISION SHARE OF EACH FIGHTER'S WINS\n"):
    check(f"1 heading parses: {head[:28]}", len(m2j.sheet_rows(head + ROWS, 2)) == 2)
try:
    m2j.sheet_rows("## DOG TABLE\n" + ROWS, 2); check("1 renamed heading raises", False)
except ValueError:
    check("1 renamed heading raises", True)
try:
    m2j.sheet_rows("## DOG WIN % X\n" + ROWS, 3); check("1 row-count mismatch raises", False)
except ValueError:
    check("1 row-count mismatch raises", True)
docs = sorted(glob.glob(str(HERE.parent / "markov" / "*_V41b_Output.md")))
for f in docs:
    try:
        n = len(m2j.convert(Path(f))["fights"]); check(f"2 {Path(f).name[:40]} parses ({n} bouts)", n > 0)
    except Exception as e:   # noqa: BLE001
        check(f"2 {Path(f).name[:40]} parses ({e})", False)
planted = ("Ask Kirk about this\nOpen question: rounds\nThe bout was rerun at 5R\nCalc col J holds it\n"
           "## SHEET INPUT TABLE: DOG WIN %\nPinas de-vigs to 84.9%\n")
hits = lint.lint_text(planted, "t")
check("3 lint catches the 4 planted lines", sorted(h[1] for h in hits) == [1, 2, 3, 4])
check("3 lint leaves the parser anchor alone", not any(h[1] == 5 for h in hits))
ev = lambda comp, a, b: {"comp_name": comp, "participants": [{"name": a}, {"name": b}], "scheduled": "2026-12-05T15:00:00"}
events = [ev("UFC Fight Night: Adesanya vs. Kopylov", "Israel Adesanya", "Roman Kopylov"),
          ev("UFC Fight Night: Adesanya vs. Kopylov", "Ian Machado Garry", "Yaroslav Amosov"),
          ev("UFC Fight Night: Adesanya vs. Kopylov", "Luke Riley", "Gabriel Santos"),
          ev("UFC 335: Oliveira vs. Lopes", "Charles Oliveira", "Diego Lopes")]
known = {fo._norm(n) for n in ("Israel Adesanya", "Ikram Magomedov", "Ian Machado Garry", "Yaroslav Amosov", "Luke Riley", "Gabriel Santos")}
comp, evs = fo.match_by_fighters(events, known)
check("4 renamed event found by fighters", comp == "UFC Fight Night: Adesanya vs. Kopylov" and len(evs) == 3)
check("4 unrelated card not matched", fo.match_by_fighters(events[3:], known) == (None, []))
check("4 no known fighters = no fallback", fo.match_by_fighters(events, set()) == (None, []))
with tempfile.TemporaryDirectory() as t:
    r = pf.check(Path(t), "ufc_999")
    check("5 empty repo: every step missing", all(not x[0] for x in r) and r[0][1] == "cards.yml entry")
    T = Path(t); (T / "data" / "pending").mkdir(parents=True); (T / "form" / "data" / "events").mkdir(parents=True)
    (T / "cards.yml").write_text('- name: "UFC 999: A vs. B"\n  slug: "ufc_999"\n  first_fight_utc: "2027-01-01T22:00:00+00:00"\n  main_event_utc: "2027-01-02T05:00:00+00:00"\n')
    (T / "data" / "ufc_999_odds.json").write_text(json.dumps({"fights": [{}]}))
    (T / "form" / "data" / "index.json").write_text(json.dumps({"upcoming": [{"slug": "ev999"}]}))
    (T / "form" / "data" / "events" / "ev999.json").write_text(json.dumps({"bp_file": "data/ufc_999_odds.json"}))
    (T / "data" / "card_overrides.json").write_text(json.dumps({"ufc_999": {}}))
    (T / "data" / "pending" / "ufc_999_projections.json").write_text("{}")
    check("5 complete fake repo: all OK", all(x[0] for x in pf.check(T, "ufc_999")))
import card_overrides as co, fighter_names as fn
check("6 feed full name = card name (Roque Conceicao Moreira Junior)", co.same("Roque Conceicao Moreira Junior", "Roque Conceicao"))
check("6 transliteration joins the bout (Sergey/Sergei Pavlovich)", fn.bout_slots("Alex Pereira", "Sergey Pavlovich", "Alex Pereira", "Sergei Pavlovich") == "same")
check("6 feed first name = card name (Bobby/King Green)", co.same("Bobby Green", "King Green") and fn.bout_slots("Bobby Green", "Jared Gordon", "King Green", "Jared Gordon") == "same")
check("6 Green pair does not join other Greens (Gabe Green)", not co.same("Gabe Green", "King Green"))
check("6 different fighters stay apart (Gabriel/Mairon Santos)", not co.same("Gabriel Santos", "Mairon Santos"))
print(f"{len(fails)} failed"); sys.exit(1 if fails else 0)
