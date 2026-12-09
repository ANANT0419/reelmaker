"""Find surprising connections ("dots") in research/anchors.yaml.

  python -m reelmaker.dots [--kind overlap|inversion|older] [--top 25] [--verified]

Kinds (see docs/09-research-method.md):
  overlap    A and B coexisted, though they sit in different mental boxes (mammoths / pyramid).
  inversion  B is closer in time to C than to A, where A and B feel like one era (Cleopatra / pyramid / Moon).
  older      something still running, or a "modern" thing, is older than something that feels older.
Each candidate is a lead: read the sources before it goes in a script.
"""
from __future__ import annotations

import argparse
import datetime
import math
from pathlib import Path

import yaml

NOW = datetime.date.today().year
ROOT = Path(__file__).resolve().parent.parent


# How old each "box" *feels* (not how old it is). Dots are surprising when real dates disagree.
FEEL = {"deep-time": 0, "dinosaurs": 1, "ice-age": 2, "animals": 3, "prehistory": 3, "ancient-egypt": 4,
        "americas": 4, "classical": 5, "india-classical": 5, "vikings": 5.5, "asia-medieval": 5.5,
        "medieval-europe": 6, "india-medieval": 6, "early-modern": 7, "india-mughal": 7,
        "19th-century": 8, "modern-tech": 8.5, "modern": 9, "now": 10}


def load(path: Path = ROOT / "research" / "anchors.yaml") -> list[dict]:
    rows = yaml.safe_load(path.read_text())
    for r in rows:
        end = r.get("end", r.get("year"))
        r["ongoing"] = end == "now"
        r["end"] = NOW if r["ongoing"] else end
        r["start"] = r.get("start", r.get("year"))
        # the moment people picture: the event, the end of something gone, the start of something still running
        r["mid"] = r.get("year", r["start"] if r["ongoing"] else r["end"])
        r["feel"] = FEEL.get(r["family"], 6)
    return rows


def yrs(y: int) -> str:
    return f"{-y:,} BCE" if y < 0 else f"{y} CE" if y < 1000 else str(y)


def overlap(rows):
    """A (now gone) was still around when B happened, though B feels much later."""
    for a in rows:
        if a["ongoing"] or a["start"] == a["end"]:
            continue
        for b in rows:
            if b is a or b["family"] == a["family"] or not (a["start"] <= b["mid"] <= a["end"]):
                continue
            d = b["feel"] - a["feel"]
            if d < 1.5:
                continue
            s = d * a["fame"] * b["fame"]
            yield s, "overlap", f"{a['label']} were/was still around ({yrs(a['start'])}–{yrs(a['end'])}) when {b['label']} ({yrs(b['mid'])})", (a, b)


def inversion(rows):
    """B is closer to C than to A, though A and B feel like one era."""
    today = {"id": "today", "label": "today", "mid": NOW, "fame": 3, "family": "now", "feel": 10}
    for a in rows:
        for b in rows:
            if a["family"] != b["family"] or a["mid"] >= b["mid"]:
                continue
            for c in rows + [today]:
                if c["mid"] <= b["mid"] or c["feel"] - b["feel"] < 2.5:
                    continue
                ab, bc = b["mid"] - a["mid"], c["mid"] - b["mid"]
                if ab <= bc:
                    continue
                s = (1 + math.log2(ab / bc)) * a["fame"] * b["fame"] * c["fame"] / 3
                yield s, "inversion", f"{b['label']} ({yrs(b['mid'])}) is closer to {c['label']} ({yrs(c['mid'])}, {bc:,} y) than to {a['label']} ({yrs(a['mid'])}, {ab:,} y)", (a, b, c)


def older(rows):
    """A is older than B, though A feels newer."""
    for a in rows:
        for b in rows:
            if a["start"] >= b["start"] or a["feel"] - b["feel"] < 1:
                continue
            s = (a["feel"] - b["feel"]) * a["fame"] * b["fame"]
            yield s, "older", f"{a['label']} ({yrs(a['start'])}) is older than {b['label']} ({yrs(b['start'])})", (a, b)


KINDS = {"overlap": overlap, "inversion": inversion, "older": older}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=list(KINDS))
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--verified", action="store_true", help="only anchors already checked against sources")
    a = ap.parse_args()
    rows = [r for r in load() if r.get("verified") or not a.verified]
    found = [x for k, fn in KINDS.items() if not a.kind or a.kind == k for x in fn(rows)]
    for s, kind, text, items in sorted(found, key=lambda x: -x[0])[: a.top]:
        ok = "✓" if all(i.get("verified") for i in items if i.get("id") != "today") else "?"
        print(f"{s:5.1f} {ok} {kind:9} {text}")
