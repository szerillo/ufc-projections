#!/usr/bin/env python3
"""Build a full Duration Model card JSON from the weekly trio.

  markov/<Name>_V41b_Output.md      analysis doc (tables + ARCHIVE)
  markov/<Name>_Raw_Stats.csv       per-fighter tape and projections
  markov/<Name>_V41b_Output.flags.json   flags / vetoes / prop notes (optional)

Writes data/cards/<slug>.json and refreshes data/manifest.json. Numbers come
only from those files; anything they do not carry stays null.

Badges: SYN and §1d from the CSV DataQuality text; THIN SAMPLE for a fighter
whose DataQuality says THIN, or who has 3 or fewer UFC fights on file and no
§1d (pre-UFC Sherdog) data entered.

  python3 scripts/markov_card_build.py markov/UFC_334_Gane_vs_Hokit_V41b_Output.md \
      --slug ufc-334-gane-vs-hokit --title "UFC 334: Gane vs Hokit"
"""
import argparse, csv, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
def set_raw_csv(card, cards_dir):
    """raw_csv: true exactly when data/cards/<slug>.csv exists (the tape page shows its download link only then)."""
    if (cards_dir / f"{card['slug']}.csv").exists(): card["raw_csv"] = True
    else: card.pop("raw_csv", None)
    return card

sys.path.insert(0, str(REPO / "scripts"))
import markov_md_to_json as m2j  # noqa: E402
from card_overrides import same  # noqa: E402


def f_(x):
    try:
        return float(str(x).replace("+", ""))
    except (TypeError, ValueError):
        return None


def ufc_fights(name):
    p = REPO / "form" / "data" / "fighters" / (re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".json")
    return len(json.load(open(p)).get("fights") or []) if p.exists() else None


def badges_for(row):
    dq = row.get("DataQuality") or ""
    b = []
    if "SYN" in dq:
        b.append("SYN")
    if "§1d" in dq:
        b.append("§1d")
    nf = ufc_fights(row["Fighter"])
    if "THIN" in dq or ((nf is None or nf <= 3) and "§1d" not in dq):
        b.append("THIN SAMPLE")
    if "D-CODE" in dq.upper() and "CONDITIONAL" not in dq.upper():
        b.append("D-CODE")
    return b


def build(md, slug, title, csv_path=None, flags_path=None):
    card = m2j.convert(md)
    card["slug"], card["title"] = slug, title
    rows = list(csv.DictReader(open(csv_path))) if csv_path and csv_path.exists() else []
    # sheet-input rows with no dog (no line yet) name the fighter in each DEC% cell: "Alat 69%"
    txt = md.read_text(encoding="utf-8")
    srows = [r for r in m2j.table(txt, r"## SHEET INPUT TABLE[^\n]*\n") if r and r[0].isdigit()]
    for f, sr in zip(card["fights"], srows):
        if f["fighters"][0]["side"] is None and len(sr) > 5:
            for cell in sr[4:6]:
                mm = re.match(r"\s*([A-Za-z'.\- ]+?)\s+([\d.]+)%", cell)
                if mm:
                    for x in f["fighters"]:
                        if any(t.lower().startswith(mm.group(1).lower()) for t in x["name"].split()):
                            x["dec_share_of_wins"] = float(mm.group(2))
    for f in card["fights"]:
        for x in f["fighters"]:
            r = next((r for r in rows if same(r["Fighter"], x["name"])), None)
            if not r:
                continue
            f["weight_class"] = f["weight_class"] or r["WeightClass"].replace("Womens", "Women's")
            mo = r.get("MarketOdds", "").strip()
            x["market_odds"] = int(mo.replace("+", "")) if re.fullmatch(r"[+-]?\d+", mo) else x.get("market_odds")
            if r.get("Side") in ("Fav", "Dog"):
                x["side"] = r["Side"].lower()
            x["ss_mean"], x["td_proj"] = f_(r.get("ProjSS")), f_(r.get("ProjTD"))
            x["tape"] = {"age": f_(r["Age"]), "height": r["Height"], "reach": f_(r["Reach"]), "stance": r["Stance"], "record": r["CareerRecord"],
                         "slpm": f_(r["SLpM"]), "sapm": f_(r["SApM"]), "str_acc": f_(r["StrAcc"]), "str_def": f_(r["StrDef"]),
                         "td_avg": f_(r["TDAvg"]), "td_acc": f_(r["TDAcc"]), "td_def": f_(r["TDDef"]), "sub_avg": f_(r["SubAvg"])}
            x["data_quality"] = r.get("DataQuality")
            x["badges"] = sorted(set((x.get("badges") or []) + badges_for(r)))
            for k in ("finish_pct", "finish_ko", "finish_sub", "ss_median", "td_p1", "td_p2", "td_p3", "p_kd"):
                x.setdefault(k, None)
    if flags_path and flags_path.exists():
        fl = json.load(open(flags_path))
        for k in ("duration_flags", "ml_flags", "vetoes", "prop_notes"):
            card[k] = fl.get(k, [])
        card["notes"] = card["notes"][:1] + fl.get("notes_extra", [])
        if fl.get("grading_window_index"):
            card["grading_window_index"] = fl["grading_window_index"]
    # Nov 19 (Kirk): bouts the Markov run marks provisional (flags "provisional_fights": not on the official card yet) stay off
    # the site: their fight entry, flags, vetoes, prop notes, ARCHIVE line and every note naming either fighter are left out.
    prov = set(json.load(open(flags_path)).get("provisional_fights", [])) if flags_path and flags_path.exists() else set()
    if prov:
        gone = [f for f in card["fights"] if f["order"] in prov]
        assert len(gone) == len(prov), f"provisional fights {sorted(prov)} not all found in the doc"
        names = {t for f in gone for x in f["fighters"] for t in (x["name"], x["name"].split()[-1])}
        card["fights"] = [f for f in card["fights"] if f["order"] not in prov]
        for k in ("duration_flags", "ml_flags", "vetoes", "prop_notes"):
            card[k] = [x for x in card.get(k, []) if x.get("fight_order") not in prov and not x.get("provisional")]
        card["archive_tsv"] = "\n".join(l for l in card["archive_tsv"].split("\n") if not any(n in l for n in names))
        card["notes"] = [n for n in card["notes"] if not any(nm in n for nm in names)]
        card["notes"].append(f"{len(gone)} provisional bout from the Markov run is held off this page until it is on the official card." if len(gone) == 1
                             else f"{len(gone)} provisional bouts from the Markov run are held off this page until they are on the official card.")
        card["provisional_held"] = len(gone)
    # Nov 19 (Kirk): a bout the run carried as provisional is now official (flags "fight_<n>_status", no "provisional_fights").
    # C4's raw MD and CSV keep the old label; the site card drops the label text only (numbers untouched) and fails if any is left.
    if flags_path and flags_path.exists() and not prov:
        for f in card["fights"]:
            for x in f["fighters"]:
                if x.get("data_quality"): x["data_quality"] = re.sub(r"^PROVISIONAL bout; ", "", x["data_quality"])
        card["notes"] = [re.sub(r" Drop fight \d+ if it falls through; [^.]*\.", "", re.sub(r", which is PROVISIONAL \([^)]*\)", "", n_)) for n_ in card["notes"]]
        left_ = [m_.start() for m_ in re.finditer("PROVISIONAL", json.dumps(card, ensure_ascii=False), re.I)]
        assert not left_, f"provisional label text left in the Markov card at {left_[:3]} (flags list no provisional bout)"
    full_props = all(x.get("finish_pct") is not None for f in card["fights"] for x in f["fighters"])
    card["partial"] = not full_props
    if card["partial"]:
        card["notes"].append("Per-fighter finish, SS median, TD ladder and P(KD) are in the source doc only; SS mean and TD projection come from the raw-stats CSV.")
    if csv_path:
        card["source_csv"] = f"markov/{csv_path.name}"
    return card


def write_manifest():
    out = REPO / "data" / "cards"
    import datetime as dt
    today = dt.date.today().isoformat()
    cards = []
    for p in out.glob("*.json"):
        d = json.load(open(p))
        cards.append({"slug": d["slug"], "title": d["title"], "date": d["date"], "status": "upcoming" if (d["date"] or "") >= today else "graded",
                      "fights": len(d["fights"]), "partial": bool(d.get("partial")),
                      "summary": f"{len(d.get('duration_flags', []))} duration flags · {len(d.get('ml_flags', []))} ML flags · {len(d.get('vetoes', []))} D-code vetoes"})
    cards.sort(key=lambda c: c["date"] or "", reverse=True)
    json.dump({"cards": cards}, open(REPO / "data" / "manifest.json", "w"), indent=1)
    return cards


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("--slug", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--csv")
    ap.add_argument("--flags")
    a = ap.parse_args()
    md = Path(a.md)
    stem = md.name.replace("_V41b_Output.md", "")
    csv_p = Path(a.csv) if a.csv else md.with_name(stem + "_Raw_Stats.csv")
    fl_p = Path(a.flags) if a.flags else md.with_name(md.stem + ".flags.json")
    card = set_raw_csv(build(md, a.slug, a.title, csv_p, fl_p), REPO / "data" / "cards")
    json.dump(card, open(REPO / "data" / "cards" / f"{a.slug}.json", "w"), indent=1, ensure_ascii=False)
    print(a.slug, len(card["fights"]), "fights; partial" if card["partial"] else "full")
    for c in write_manifest():
        print(" ", c["date"], c["slug"], c["status"], c["summary"])


if __name__ == "__main__":
    main()
