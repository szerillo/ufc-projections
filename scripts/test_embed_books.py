#!/usr/bin/env python3
"""Regression (Dec 4, C1): the books whose prices the fight embeds may show (builder PBOOK, verifier USB) are US-regulated
books only: a subset of the loader's BETTABLE_BOOKS (scripts/apps_script, loader v2.x). BestFightOdds also carries BetWay and
Unibet columns; neither is a US-regulated sportsbook now, so a price there must never be shown as a book line.
  python3 -I scripts/test_embed_books.py"""
import ast, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
BETTABLE = {"DraftKings", "FanDuel", "BetMGM", "Caesars", "BetRivers", "HardRockBet", "Fanatics", "ESPNBet"}
NEVER = {"BetWay", "Unibet", "Kalshi", "Polymarket", "Novig"}
def literal(file, name):
    m = re.search(rf"^{name} = (.+)$", (REPO / "scripts" / file).read_text(), re.M)
    return ast.literal_eval(m.group(1))
pbook = set(literal("build_fight_embeds.py", "PBOOK"))
usb = {b for b, _ in literal("verify_fight_embeds.py", "USB")}
cases = [("builder PBOOK is a subset of BETTABLE_BOOKS", pbook <= BETTABLE), ("verifier USB is a subset of BETTABLE_BOOKS", usb <= BETTABLE),
         ("builder PBOOK has no BetWay / Unibet / exchange", not (pbook & NEVER)), ("verifier USB has no BetWay / Unibet / exchange", not (usb & NEVER)),
         ("builder and verifier name the same books", pbook == usb)]
for c, ok in cases: print(("ok   " if ok else "FAIL ") + c)
bad = [c for c, ok in cases if not ok]
print(f"embed books: {len(cases) - len(bad)}/{len(cases)}"); sys.exit(1 if bad else 0)
