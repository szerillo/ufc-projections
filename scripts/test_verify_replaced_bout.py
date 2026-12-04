"""Regression (Dec 4, Kirk): a card_overrides "replace" bout whose odds-feed row still has the old opponent passes OPP-2
(Dec 5: Kopylov in for Magomedov; the publish held the main event as line pending). Everything else about OPP-2 is unchanged."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_projections as V  # noqa: E402

OV = {"replace": [{"out": "Shara Magomedov", "in": "Roman Kopylov", "opp": "Israel Adesanya"}]}
row = lambda a, b: {"fighter_a": {"name": a}, "fighter_b": {"name": b}}
FEED_OLD = {"fights": [row("Israel Adesanya", "Sharaputdin Magomedov"), row("Ian Garry", "Yaroslav Amosov")]}
FEED_NONE = {"fights": [row("Ian Garry", "Yaroslav Amosov")]}
FEED_NEW = {"fights": [row("Israel Adesanya", "Roman Kopylov"), row("Ian Garry", "Yaroslav Amosov")]}
F = lambda dog, fav: {"dog": dog, "fav": fav, "inputs": {"dog_odds": 150, "fav_odds": -163},
                      "price_source": {"order": 1, "dog": dog, "fav": fav, "best_dog": "+150 FanDuel", "best_fav": "-163 BetRivers"}}
DOC = {"slug": "fixture"}
opp2 = lambda f, feed, ov: [e for e in V.opponent_errs(DOC, [f], feed, ov) if "(OPP-2)" in e]
CASES = [
    ("replaced bout, feed still has old opponent -> OPP-2 passes", opp2(F("Roman Kopylov", "Israel Adesanya"), FEED_OLD, OV) == []),
    ("same, dog/fav order swapped -> passes", opp2(F("Israel Adesanya", "Roman Kopylov"), FEED_OLD, OV) == []),
    ("replaced bout, feed already has the new pairing -> passes", opp2(F("Roman Kopylov", "Israel Adesanya"), FEED_NEW, OV) == []),
    ("no overrides -> replaced bout still fails OPP-2 (old behaviour)", len(opp2(F("Roman Kopylov", "Israel Adesanya"), FEED_OLD, {})) == 1),
    ("override but the feed has no old slot either -> fails", len(opp2(F("Roman Kopylov", "Israel Adesanya"), FEED_NONE, OV)) == 1),
    ("a bout that is not the override's (wrong opponent) -> fails", len(opp2(F("Roman Kopylov", "Ian Garry"), FEED_OLD, OV)) == 1),
    ("old pairing in the export (Magomedov vs Adesanya) still matches the feed normally", opp2(F("Sharaputdin Magomedov", "Israel Adesanya"), FEED_OLD, OV) == []),
    ("OPP-1 unchanged: Feed row with the old opponent is still an error",
     any("(OPP-1)" in e for e in V.opponent_errs(DOC, [{**F("Roman Kopylov", "Israel Adesanya"),
         "price_source": {"order": 1, "dog": "Sharaputdin Magomedov", "fav": "Israel Adesanya", "best_dog": "+150", "best_fav": "-163"}}], FEED_OLD, OV))),
]
bad = [n for n, ok in CASES if not ok]
for n, ok in CASES:
    print(("PASS " if ok else "FAIL ") + n)
print(f"{len(CASES) - len(bad)}/{len(CASES)}")
sys.exit(1 if bad else 0)
