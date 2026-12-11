"""Edit plan v2: more shots out of each photo, motivated camera moves, varied transitions.

Built from the LENSGRAPHER study (research/editing/lensgrapher.md, docs/19-editing.md):
their reels feel dynamic because every sentence gets its own visual and every move is
motivated by a word. With few photos we get there by *directing the eye inside the photo*:

  * beats    : on caption-page starts (>= MIN_GAP apart) the camera re-frames the photo
               (wide -> detail -> medium -> next detail) with a fast eased move, then drifts.
  * focus    : where to look. From the episode (`focus: {photo: [[x, y], ...]}`, image
               fractions) or found automatically (edge-energy grid, `focus_points`).
  * callout  : `callout: {at: WORD, x, y, label}` -> the camera centres the point, a ring
               pulses and an arrow + label draw on.
  * inset    : `inset: {at: WORD, x, y, zoom}` -> the camera pulls wide for context and a
               round magnifier shows the detail (one photo, two views at once).
  * transition into each shot: dip / whip left / zoom-through / whip right, in turn.
  * loop     : the last 0.45 s fades back to the hook's first framing (seamless replay).

Everything is transforms or opacity, eased or keyframed (CLAUDE.md render rules).
The same plan gives score.py its sound cues, so picture and SFX stay in sync.
Opt in per episode with `camera: v2` (the owner preferred the old camera, Dec 11).
"""
from __future__ import annotations

import re

MIN_GAP = 1.25      # s between camera beats
MAX_GAP = 2.4       # s: insert a beat on a word if no page start comes sooner
WHIP = 0.5          # s for a re-frame move
BOX_W, BOX_H = 1160, 2000   # .bg box (inset -40px around 1080x1920)
TRANSITIONS = ["dip", "whip_l", "zoom", "whip_r"]
PHOTO_TEMPLATES = {"photo", "evidence", "end_question", "carve_reveal", "place_title"}


def norm(w: str) -> str:
    return re.sub(r"[^A-Za-z0-9']", "", w).upper()


def enabled(ep: dict) -> bool:
    """The re-framing camera (v2) is opt-in: the owner preferred the old camera (Dec 11).
    Sentence captions and the music pulse are on by default and don't depend on this."""
    return str(ep.get("camera", "v1")) == "v2"


def word_at(words: list[dict], key, default: float) -> float:
    if isinstance(key, (int, float)):
        return default + float(key)
    k = norm(str(key))
    return next((w["s"] for w in words if norm(w["w"]) == k), default)


def page_starts(words: list[dict]) -> list[float]:
    """Same paging as compose.caption_pages: a page ends at 3 words or punctuation."""
    out, n = [], 0
    for i, w in enumerate(words):
        if n == 0:
            out.append(w["s"])
        n += 1
        if n == 3 or w["w"][-1:] in ".,?!;" or (n == 2 and len(w["w"]) > 9):
            n = 0
    return out


def beat_times(t: dict, sh: dict) -> list[tuple[float, str]]:
    """(time, kind) camera beats inside one shot. kind: frame | callout | inset | punch."""
    s0, s1 = t["start"], t["end"]
    fixed = []
    for key in ("callout", "inset"):
        for c in _list(sh.get(key)):
            # land the reveal on the word: start ~0.5 s early, and leave >= 0.9 s before the cut
            tm = word_at(t["words"], c.get("at"), s0 + 1.2) - 0.5
            fixed.append((max(s0 + 1.0, min(tm, s1 - 1.0)), key))
    for h in sh.get("hits", []):
        if h.get("fx") in ("boom", "thud"):
            fixed.append((word_at(t["words"], h["at"], s0), "punch"))
    beats = [(s0, "open")]
    cands = sorted([(p, "frame") for p in page_starts(t["words"])] + fixed)
    for tm, kind in cands:
        if not (s0 + 0.95 < tm < s1 - 0.55):
            continue
        if kind == "frame" and any(abs(tm - f[0]) < MIN_GAP for f in fixed):
            continue
        if kind == "frame" and tm - beats[-1][0] < MIN_GAP:
            continue
        if kind != "frame" and beats and tm - beats[-1][0] < 0.6 and beats[-1][1] == "frame":
            beats.pop()                                   # a fixed beat wins over a nearby page beat
        # fill long gaps with a word-anchored beat
        while tm - beats[-1][0] > MAX_GAP:
            mid = next((w["s"] for w in t["words"] if w["s"] > beats[-1][0] + MIN_GAP), None)
            if mid is None or mid >= tm - 0.6:
                break
            beats.append((mid, "frame"))
        beats.append((tm, kind))
    while s1 - 0.55 - beats[-1][0] > MAX_GAP:              # tail
        mid = next((w["s"] for w in t["words"] if w["s"] > beats[-1][0] + MIN_GAP), None)
        if mid is None or mid > s1 - 0.6:
            break
        beats.append((mid, "frame"))
    return beats


def _list(x):
    return [] if not x else (x if isinstance(x, list) else [x])


def plan(ep: dict, tl: dict) -> dict:
    """Times and kinds only (no image data): shared by compose.py and score.py."""
    shots = {s["id"]: s for s in tl["shots"]}
    out = {"shots": {}, "sfx": []}
    for i, sh in enumerate(ep["shots"]):
        t = shots[sh["id"]]
        tr = "open" if i == 0 else TRANSITIONS[(i - 1) % len(TRANSITIONS)]
        if sh["template"] not in PHOTO_TEMPLATES or not sh.get("image"):
            tr = "dip" if i else "open"
            beats = []
        else:
            beats = beat_times(t, sh)
        out["shots"][sh["id"]] = {"transition": tr, "beats": beats}
        if tr in ("whip_l", "whip_r", "zoom"):
            out["sfx"].append((t["start"] - 0.22, "whip"))
        for tm, kind in beats[1:]:
            out["sfx"].append((tm - 0.18, {"frame": "swish", "callout": "pop", "inset": "pop", "punch": "none"}[kind]))
    return out


# ---------- image side (compose only) ----------

def focus_points(img, n: int = 3) -> list[tuple[float, float]]:
    """Up to n interesting points (image fractions) by edge energy on a 4x6 grid,
    kept apart so a punch-in lands on something different each time."""
    import numpy as np
    from PIL import ImageFilter
    g = img.convert("L").resize((240, 360))
    e = np.asarray(g.filter(ImageFilter.FIND_EDGES), dtype=float)
    e[:12, :] = 0; e[-12:, :] = 0; e[:, :8] = 0; e[:, -8:] = 0   # frame borders
    cells = []
    for r in range(6):
        for c in range(4):
            v = e[r * 60:(r + 1) * 60, c * 60:(c + 1) * 60].mean()
            cells.append((v, (c + 0.5) / 4, (r + 0.5) / 6))
    cells.sort(reverse=True)
    pts = []
    for v, x, y in cells:
        if all(abs(x - px) > 0.3 or abs(y - py) > 0.2 for px, py in pts):
            pts.append((round(x, 3), round(y, 3)))
        if len(pts) == n:
            break
    return pts or [(0.5, 0.5)]


def to_box(fx: float, fy: float, aspect: float) -> tuple[float, float]:
    """Image fraction -> fraction of the .bg box (background-size: cover, centred)."""
    box = BOX_W / BOX_H
    if aspect > box:      # wider than the box: width is cropped
        return 0.5 + (fx - 0.5) * aspect / box, fy
    return fx, 0.5 + (fy - 0.5) * box / aspect


def framing(bx: float, by: float, z: float) -> tuple[float, float, float]:
    """Camera (x, y, scale) that centres box point (bx, by) at zoom z, clamped so the
    photo always covers the frame. Returns the transform for the .bg element."""
    ox, oy = (bx - 0.5) * BOX_W, (by - 0.5) * BOX_H
    mx, my = BOX_W / 2 * z - 540, BOX_H / 2 * z - 960
    x = max(-mx, min(mx, -ox * z))
    y = max(-my, min(my, -oy * z))
    return round(x, 1), round(y, 1), round(z, 4)


def screen_of(bx: float, by: float, cam: tuple[float, float, float]) -> tuple[float, float]:
    """Where box point (bx, by) lands on the 1080x1920 screen under camera cam."""
    x, y, z = cam
    return 540 + (bx - 0.5) * BOX_W * z + x, 960 + (by - 0.5) * BOX_H * z + y


def zoom_cap(orig_w: int, orig_h: int) -> float:
    """Don't punch in further than the photo's real resolution allows (~1.35x upscale max)."""
    fill = max(1080 / orig_w, 1920 / orig_h)          # scale at which the photo just covers
    return max(1.2, min(1.9, 1.35 / fill))
