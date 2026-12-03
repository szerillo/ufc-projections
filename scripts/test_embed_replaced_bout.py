#!/usr/bin/env python3
"""Regression test (Dec 3, Kirk): a card_overrides "replace" bout whose odds-feed row still carries the old opponent
(Kopylov in for Magomedov while BettingPros lists Adesanya vs Magomedov) must be handled like an added bout:
  - verify_fight_embeds ranks it by bout order and never looks it up in the feed (it crashed with StopIteration),
  - its page shows the no-feed note and no feed or line-history number, no line move, no old opponent's name,
  - build_line_history keeps no archive prices for it (the archive match is one-fighter: they would be the old pairing's),
  - build_fight_embeds shows no line history for a bout the feed does not carry.
Self-contained: synthetic overrides, feed and pages; no repo card data needed.
  python3 -I scripts/test_embed_replaced_bout.py"""
import importlib.util, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
def load(name, file):
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts" / file); m = importlib.util.module_from_spec(spec)
    old = sys.argv; sys.argv = [file]
    try: spec.loader.exec_module(m)
    finally: sys.argv = old
    return m
V = load("vfe", "verify_fight_embeds.py")
L = load("blh", "build_line_history.py")

OV = {"replace": [{"out": "Shara Magomedov", "in": "Roman Kopylov", "opp": "Israel Adesanya"}]}
fight = lambda a, b: {"fighter_a": {"name": a}, "fighter_b": {"name": b}}
FEED_OLD = [fight("Israel Adesanya", "Sharaputdin Magomedov"), fight("Ian Garry", "Yaroslav Amosov")]
FEED_NEW = [fight("Israel Adesanya", "Roman Kopylov"), fight("Ian Garry", "Yaroslav Amosov")]
NOTE = "No odds feed price for this bout yet."
CLEAN = f'<div class="note npj">No model projection published for this bout yet. {NOTE}</div>'
txt = lambda p: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p))
REG_OK = {"rows": [{"rule": "record"}, {"rule": "ev"}]}

cases = [
    ("verifier: replaced bout, feed still has the old opponent -> listed as unfed",
     V.replaced_unfed(OV, FEED_OLD) == [("Roman Kopylov", "Israel Adesanya", "Shara Magomedov")]),
    ("verifier: feed carries the new pairing -> not unfed (normal feed checks apply)", V.replaced_unfed(OV, FEED_NEW) == []),
    ("verifier: no replace entries -> nothing unfed", V.replaced_unfed({}, FEED_OLD) == []),
    ("verifier: clean replaced-bout page passes", V.replaced_page_problems(CLEAN, txt(CLEAN), REG_OK, "Shara Magomedov") == []),
    ("verifier: no-feed note dropped -> caught",
     any("no-feed note" in m for m in V.replaced_page_problems(CLEAN.replace(NOTE, ""), txt(CLEAN.replace(NOTE, "")), REG_OK, "Shara Magomedov"))),
    ("verifier: old pairing's line move on the page -> caught",
     any("line move" in m for m in V.replaced_page_problems(CLEAN + '<div class="mvrow" data-part="move">opener -167</div>', txt(CLEAN), REG_OK, "Shara Magomedov"))),
    ("verifier: a feed price row in the registry -> caught",
     any("feed / line-history" in m for m in V.replaced_page_problems(CLEAN, txt(CLEAN), {"rows": [{"rule": "bp"}]}, "Shara Magomedov"))),
    ("verifier: a line-history row in the registry -> caught",
     any("feed / line-history" in m for m in V.replaced_page_problems(CLEAN, txt(CLEAN), {"rows": [{"rule": "lh_open_ml"}]}, "Shara Magomedov"))),
    ("verifier: old opponent named on the page -> caught",
     any("old opponent" in m for m in V.replaced_page_problems(CLEAN + " Magomedov -143", txt(CLEAN + " Magomedov -143"), REG_OK, "Shara Magomedov"))),
    ("line history: replaced bout not in the feed -> no archive prices", L.replaced_unfed("x", "Israel Adesanya", "Roman Kopylov", ov=OV, feed=FEED_OLD) is True),
    ("line history: replaced bout once the feed has it -> prices kept", L.replaced_unfed("x", "Israel Adesanya", "Roman Kopylov", ov=OV, feed=FEED_NEW) is False),
    ("line history: an ordinary bout is never dropped", L.replaced_unfed("x", "Ian Garry", "Yaroslav Amosov", ov=OV, feed=FEED_OLD) is False),
    ("builder: line history only for a bout the feed carries",
     "if bp_fight(an, bn) else {}" in (REPO / "scripts/build_fight_embeds.py").read_text()),
]
bad = [c for c, ok in cases if not ok]
for c, ok in cases: print(("ok   " if ok else "FAIL ") + c)
print(f"replaced bout: {len(cases) - len(bad)}/{len(cases)} as expected")
sys.exit(1 if bad else 0)
