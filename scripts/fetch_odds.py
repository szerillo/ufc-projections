"""
UFC live-odds ingestor — BettingPros API → normalized JSON.

Usage:
  python fetch_odds.py --card "UFC Freedom 250" --out data/freedom_250_odds.json

Cron strategy (see workflow): the controller decides whether to invoke this
script on each tick. The script itself is a single-shot pull.

The BettingPros key is lifted from their public web bundle (same auth their
site uses). If the key rotates, grab the new one from:
  https://www.bettingpros.com/dist/assets/api-*.js  →  grep for x-api-key

Markets covered:
  237 — Moneyline
  238 — Fight Ending (KO/SUB/DEC at the fight level)
  239 — Method of Victory (per-fighter KO/SUB/DEC)
  240 — Fight Distance (YES = goes the distance / NO = ends inside)
  241 — Total Rounds (over/under)

Books we surface:
  0  = consensus (BP's blended line, with no-vig win% baked in)
  10 = FanDuel
  12 = DraftKings
  19 = BetMGM
  30 = Caesars
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import urllib.request
import urllib.parse
import urllib.error

API_BASE = "https://api.bettingpros.com/v3"
# NOTE: GitHub Actions sets the env var to "" when the secret is unset, so
# fall back on empty as well as missing (this was causing silent 403s).
def _load_bp_key():
    """BettingPros x-api-key: env BETTINGPROS_API_KEY (or legacy BETTINGPROS_KEY),
    else ~/.openclaw/credentials/bettingpros-api-key. Fails loudly if neither."""
    import os as _os, sys as _sys
    from pathlib import Path as _P
    k = (_os.environ.get("BETTINGPROS_API_KEY") or _os.environ.get("BETTINGPROS_KEY") or "").strip()
    if not k:
        f = _P(_os.environ.get("BETTINGPROS_API_KEY_FILE") or _P.home() / ".openclaw/credentials/bettingpros-api-key")
        try:
            k = f.read_text().strip()
        except OSError:
            k = ""
    if not k:
        _sys.exit("FATAL: BettingPros key missing: set BETTINGPROS_API_KEY or create "
                  "~/.openclaw/credentials/bettingpros-api-key")
    return k


_API_KEY = None


def _api_key() -> str:
    """Load the key on first request, not at import, so tests can import this module without a key."""
    global _API_KEY
    if _API_KEY is None:
        _API_KEY = _load_bp_key()
    return _API_KEY

MARKETS = {
    237: "moneyline",
    238: "fight_ending",
    239: "method_of_victory",
    240: "fight_distance",
    241: "total_rounds",
}

BOOKS = {
    0: "consensus",
    10: "fanduel",
    12: "draftkings",
    19: "betmgm",
    30: "caesars",
}


def _request(path: str, params: dict) -> dict:
    qs = urllib.parse.urlencode(params)
    url = f"{API_BASE}{path}?{qs}"
    req = urllib.request.Request(
        url,
        headers={
            "x-api-key": _api_key(),
            "User-Agent": "ufc-projections-odds-ingest/1.0",
            "Accept": "application/json",
        },
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                wait = 2 ** attempt
                print(f"  retry {attempt + 1} after {wait}s on HTTP {e.code}", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except urllib.error.URLError as e:
            if attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise
    raise RuntimeError("exhausted retries")


def find_card_events(card_name: str, location: str = "NY") -> list[dict]:
    """Return all events whose comp_name matches the given card name."""
    res = _request("/events", {"sport": "UFC", "location": location})
    events = res.get("events", [])
    matches = [
        e for e in events
        if (e.get("comp_name") or "").strip().lower().startswith(card_name.strip().lower())
    ]
    matches.sort(key=lambda e: e.get("scheduled") or "")
    return matches


def _extract_book_lines(selection: dict) -> dict:
    """Pull cost + computed no-vig % per book we care about."""
    out: dict[str, dict] = {}
    for b in selection.get("books") or []:
        bid = b.get("id")
        if bid not in BOOKS:
            continue
        lines = b.get("lines") or []
        if not lines:
            continue
        ln = lines[0]
        out[BOOKS[bid]] = {
            "cost": ln.get("cost"),
            "line": ln.get("line"),
            "updated": ln.get("updated"),
            "no_vig_pct": (ln.get("metrics") or {}).get("pm_win_pct"),
        }
    return out


def fetch_market(event_id: int, market_id: int, location: str = "NY") -> list[dict]:
    """Pull a single (event_id × market_id) and normalize."""
    res = _request(
        "/offers",
        {
            "sport": "UFC",
            "location": location,
            "market_id": market_id,
            "event_id": event_id,
            "include": "selections",
        },
    )
    offers = res.get("offers", [])
    out: list[dict] = []
    for o in offers:
        for s in o.get("selections") or []:
            out.append({
                "label": s.get("label"),
                "short_label": s.get("short_label"),
                "selection": s.get("selection") or "",
                "opening_cost": (s.get("opening_line") or {}).get("cost"),
                "books": _extract_book_lines(s),
            })
    return out


def assemble_fight(event: dict) -> dict:
    """Pull all 5 markets for one event and shape into the fight blob."""
    parts = event.get("participants") or []
    a = parts[0] if len(parts) > 0 else {}
    b = parts[1] if len(parts) > 1 else {}
    fight: dict[str, Any] = {
        "event_id": event["id"],
        "scheduled_utc": event.get("scheduled"),
        "weight_class": event.get("weight_class"),
        "fighter_a": {
            "name": a.get("name"),
            "short": (a.get("competitor") or {}).get("short_name"),
            "bp_id": a.get("id"),
        },
        "fighter_b": {
            "name": b.get("name"),
            "short": (b.get("competitor") or {}).get("short_name"),
            "bp_id": b.get("id"),
        },
        "status": event.get("status"),
        "markets": {},
    }
    for mid, slug in MARKETS.items():
        try:
            fight["markets"][slug] = fetch_market(event["id"], mid)
        except Exception as exc:
            fight["markets"][slug] = []
            print(f"  ! event {event['id']} market {mid}: {exc}", file=sys.stderr)
    return fight


def _fight_key(fight: dict) -> tuple:
    """Order-agnostic key for deduplicating fights (works on assembled fight dicts)."""
    a = (fight.get("fighter_a", {}).get("name") or "").strip().lower()
    b = (fight.get("fighter_b", {}).get("name") or "").strip().lower()
    return tuple(sorted([a, b]))


def _market_populated_count(fight: dict) -> int:
    """Number of populated selections across all markets on an assembled fight."""
    total = 0
    for market_slug, sels in (fight.get("markets") or {}).items():
        for sel in sels or []:
            books = sel.get("books") or {}
            if any(bk.get("cost") is not None for bk in books.values()):
                total += 1
    return total


def _norm(n: str) -> str:
    return " ".join((n or "").lower().replace(".", "").replace("-", " ").split())


def match_by_fighters(events: list[dict], known: set[str], min_share: float = 0.5) -> tuple[str | None, list[dict]]:
    """Fallback when no comp_name starts with the cards.yml name (Dec 5 2026: BettingPros renamed the event after a
    main-event swap and all 28 card-night ticks failed). Pick the comp_name whose events carry the most fighters from the
    last good odds file; accept it only if it covers at least min_share of those bouts. Returns (comp_name, events)."""
    if not known:
        return None, []
    by_comp: dict[str, list[dict]] = {}
    for e in events:
        names = {_norm(p.get("name")) for p in (e.get("participants") or [])}
        if names & known:
            by_comp.setdefault((e.get("comp_name") or "").strip(), []).append(e)
    if not by_comp:
        return None, []
    comp, evs = max(by_comp.items(), key=lambda kv: len(kv[1]))
    n_bouts = max(1, len(known) // 2)
    if len(evs) < min_share * n_bouts:
        return None, []
    return comp, sorted(evs, key=lambda e: e.get("scheduled") or "")


def known_fighters(prev_path) -> set[str]:
    try:
        d = json.loads(Path(prev_path).read_text())
    except Exception:   # noqa: BLE001  (no previous file = no fallback)
        return set()
    out = set()
    for f in d.get("fights", []):
        for k in ("fighter_a", "fighter_b"):
            n = _norm((f.get(k) or {}).get("name"))
            if n:
                out.add(n)
    return out


def build_card(card_name: str, location: str = "NY", prev_path=None) -> dict:
    events = find_card_events(card_name, location)
    if not events and prev_path:
        allev = _request("/events", {"sport": "UFC", "location": location}).get("events", [])
        comp, events = match_by_fighters(allev, known_fighters(prev_path))
        if events:
            print(f"WARNING: no event name starts with {card_name!r}; matched {len(events)} events by fighters under "
                  f"{comp!r}. Update the cards.yml name to that label.", file=sys.stderr)
    if not events:
        raise SystemExit(f"No events matched card name {card_name!r} (and no fighter match against {prev_path})")
    print(f"Matched {len(events)} events for {card_name}", file=sys.stderr)

    # Assemble all events first so we can dedupe based on which one BP actually
    # populated. BP sometimes returns two events for the same fight (e.g.
    # "A vs B" and "B vs A") with only one carrying markets.
    all_fights = []
    for idx, ev in enumerate(events, start=1):
        a_name = (ev.get("participants") or [{}])[0].get("name", "?")
        b_name = (ev.get("participants") or [{}, {}])[1].get("name", "?") if len(ev.get("participants") or []) > 1 else "?"
        print(f"  [{idx}/{len(events)}] event {ev['id']} {a_name} vs {b_name}", file=sys.stderr)
        all_fights.append(assemble_fight(ev))

    # Deduplicate — keep the fight with more populated markets when there's a dupe.
    by_key: dict = {}
    for f in all_fights:
        k = _fight_key(f)
        prev = by_key.get(k)
        if prev is None or _market_populated_count(f) > _market_populated_count(prev):
            if prev is not None:
                print(f"  ~ dedupe: kept event {f['event_id']} ({_market_populated_count(f)} sels) over {prev['event_id']} ({_market_populated_count(prev)} sels)", file=sys.stderr)
            by_key[k] = f

    fights = []
    for i, f in enumerate(by_key.values(), start=1):
        fights.append({"n": i, **f})
    print(f"Kept {len(fights)} unique fights after dedupe", file=sys.stderr)

    return {
        "card": card_name,
        "venue": (events[0].get("venue") or {}).get("name"),
        "updated_at": dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z",
        "source": "bettingpros",
        "books_included": list(BOOKS.values()),
        "fights": fights,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--card", required=True, help='e.g. "UFC Freedom 250"')
    ap.add_argument("--out", required=True, help="path to write odds.json")
    ap.add_argument("--location", default="NY", help="BettingPros location code")
    args = ap.parse_args()

    out_path = Path(args.out)
    payload = build_card(args.card, args.location, prev_path=out_path if out_path.exists() else None)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2))
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes)", file=sys.stderr)


if __name__ == "__main__":
    main()
