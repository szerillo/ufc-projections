#!/usr/bin/env python3
"""Fight-week preflight: every input the embed and card-table build needs for one card, checked in dependency order.

    python3 -I scripts/card_preflight.py --slug ufc_335 [--markov-slug ufc-335-oliveira-vs-lopes] [--repo PATH]

On Dec 7 2026 build_fight_embeds stopped at the first missing input ("no upcoming event file ..."), and the root cause
(no cards.yml entry, so the odds bot never wrote the odds file) was two steps upstream. This prints the whole chain at
once: each step OK or MISSING, who supplies it, and what it unblocks. Run it Monday, right after the sheet loads the card.
Exit 0 = all present, 1 = something missing. Reads files only; no network.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path


def check(repo: Path, slug: str, markov_slug=None):
    """-> list of (ok, step, detail, supplied_by)"""
    out = []
    add = lambda ok, step, detail, who: out.append((bool(ok), step, detail, who))
    # 1. cards.yml (the odds bot reads only this)
    entry = None
    try:
        import yaml
        cards = yaml.safe_load((repo / "cards.yml").read_text(encoding="utf-8")) or []
        entry = next((c for c in cards if c.get("slug") == slug), None)
    except Exception as e:   # noqa: BLE001
        add(False, "cards.yml entry", f"cards.yml unreadable: {e}", "repo commit"); entry = None
    else:
        if not entry:
            add(False, "cards.yml entry", f"no entry with slug {slug}: the odds bot will never write data/{slug}_odds.json", "repo commit (push on go)")
        else:
            try:
                t0 = dt.datetime.fromisoformat(str(entry["first_fight_utc"])); t1 = dt.datetime.fromisoformat(str(entry["main_event_utc"]))
                good = t0.tzinfo is not None and t1.tzinfo is not None and t0 < t1
                add(good, "cards.yml entry", f'"{entry.get("name")}" first {t0.isoformat()} stop {t1.isoformat()}' + ("" if good else " (times must be tz-aware and first < stop)"), "repo commit (push on go)")
            except Exception as e:   # noqa: BLE001
                add(False, "cards.yml entry", f"bad times: {e}", "repo commit (push on go)")
    # 2. odds file (written by the odds bot once 1 is on main and the feed lists the card under that name)
    op = repo / "data" / f"{slug}_odds.json"
    n = None
    if op.exists():
        try:
            n = len(json.loads(op.read_text(encoding="utf-8")).get("fights", []))
        except Exception:   # noqa: BLE001
            n = -1
    add(n is not None and n > 0, "odds file", f"data/{slug}_odds.json " + ("missing (needs step 1 on main, then one odds bot run; if it stays missing, the cards.yml name does not match the feed label: run odds_feed_guard)" if n is None else "unreadable" if n == -1 else f"{n} fights"), "odds bot")
    # 3. upcoming event file that points at the odds file (written by the full site build)
    ev = None
    try:
        idx = json.loads((repo / "form" / "data" / "index.json").read_text(encoding="utf-8"))
        for u in idx.get("upcoming", []):
            p = repo / "form" / "data" / "events" / f'{u["slug"]}.json'
            if p.exists() and json.loads(p.read_text(encoding="utf-8")).get("bp_file") == f"data/{slug}_odds.json":
                ev = p
    except Exception:   # noqa: BLE001
        pass
    add(ev, "event file", (f"{ev.relative_to(repo)}" if ev else f"no upcoming event file with bp_file data/{slug}_odds.json (needs step 2, then the full site build)"), "site build")
    # 4. card_overrides entry (UFC.com order and segments)
    try:
        ovr = json.loads((repo / "data" / "card_overrides.json").read_text(encoding="utf-8"))
    except Exception:   # noqa: BLE001
        ovr = {}
    add(slug in ovr, "card_overrides entry", f'data/card_overrides.json["{slug}"] ' + ("present" if slug in ovr else "missing (UFC.com bout order and main/prelim split)"), "repo commit")
    # 5. projections (from the sheet publish)
    pp = [p for p in (repo / "data" / f"{slug}_projections.json", repo / "data" / "pending" / f"{slug}_projections.json") if p.exists()]
    add(pp, "projections file", (str(pp[0].relative_to(repo)) if pp else f"data/{slug}_projections.json or data/pending/ missing: every bout would read 'Projection pending'"), "sheet publish")
    # 6. Markov card (optional)
    if markov_slug:
        cp = repo / "data" / "cards" / f"{markov_slug}.json"
        try:
            listed = markov_slug in json.dumps(json.loads((repo / "data" / "manifest.json").read_text(encoding="utf-8")))
        except Exception:   # noqa: BLE001
            listed = False
        add(cp.exists() and listed, "Markov card", f"data/cards/{markov_slug}.json " + ("present and in the manifest" if cp.exists() and listed else "missing or not in data/manifest.json"), "Markov wiring commit")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--markov-slug")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent))
    a = ap.parse_args(argv)
    res = check(Path(a.repo), a.slug, a.markov_slug)
    first_gap = next((i for i, r in enumerate(res) if not r[0]), None)
    for i, (ok, step, detail, who) in enumerate(res, 1):
        print(f"{i}. {'OK     ' if ok else 'MISSING'} {step:<22} {detail}   [from: {who}]")
    if first_gap is None:
        print(f"PREFLIGHT {a.slug}: all inputs present"); return 0
    print(f"PREFLIGHT {a.slug}: {sum(1 for r in res if not r[0])} missing; first gap is step {first_gap + 1} ({res[first_gap][1]}), fix that one first")
    return 1


if __name__ == "__main__":
    sys.exit(main())
