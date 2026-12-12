"""Generate a HyperFrames composition for an episode, render it and mux the mix.

    python -m reelmaker.compose episodes/0002-kailasa-carved.yaml [--render] [--draft]

Inputs:  episode YAML, work/<id>/timeline.json (narrate.py), work/<id>/mix.wav (score.py),
         work/<id>/img/*.jpg (Commons photos), work/<id>/map/ (maptiles.py), style/stylesheet.yaml
Output:  work/<id>/hf/ (index.html + assets) and out/<id>-<slug>/final.mp4
Every visual device here comes from docs/01-reference-study.md.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import yaml

from reelmaker import edit
from reelmaker.pieces import OVERLAYS, PIECES
from reelmaker.scenes import SCENES
from reelmaker.legend import LEGEND
SCENES = {**SCENES, **LEGEND}
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HF = "hyperframes@0.10.22"

# Episode palette. "subject" follows the subject (stylesheet rule): cool sky against warm basalt.
PALETTE = {"subject": "#8FE3FF", "emph": "#FFD23F", "sacred": "#E9B44C", "pivot": "#FF8A1F",
           "red": "#E8322B", "ink": "#FFFFFF"}
SUBJECT_WORDS = {"TEMPLE", "CARVED", "ROCK", "KAILASA", "ELLORA", "SUBTRACTION", "ARCHITECT",
                 "TONNES", "CUT", "CARVE", "REMOVING", "SIXTEEN", "MAHARASHTRA"}


ICONS = {   # 100x100, stroke-drawn (pathLength=1 so they animate with dashoffset)
    "blocks": '<rect class="draw" pathLength="1" x="8" y="56" width="40" height="26"/><rect class="draw" pathLength="1" x="52" y="56" width="40" height="26"/>'
              '<rect class="draw" pathLength="1" x="30" y="26" width="40" height="26"/>',
    "mortar": '<path class="draw" pathLength="1" d="M18 44 L82 44 L50 88 Z"/><path class="draw" pathLength="1" d="M50 44 L50 26 M42 26 L58 26 L58 10 L42 10 Z"/>',
    "undo": '<path class="draw" pathLength="1" d="M30 38 A26 26 0 1 1 26 66"/><path class="draw" pathLength="1" d="M30 16 L30 40 L54 40"/>',
}


def norm(w: str) -> str:
    return re.sub(r"[^A-Za-z0-9']", "", w).upper()


def prep_images(work: Path, hf: Path, names: set[str], draft: bool, meta: dict | None = None) -> dict[str, str]:
    """Resize photos for a 1080x1920 cover with room to move; fall back in draft mode.
    `meta` (if given) gets aspect, original size and automatic focus points per photo."""
    (hf / "assets").mkdir(parents=True, exist_ok=True)
    out = {}
    for n in names:
        src = work / "img" / f"{n}.jpg"
        if not src.exists():
            if not draft:
                raise FileNotFoundError(f"missing photo {src} (run without --draft only when all photos exist)")
            src = None
        if src is None:   # draft placeholder: labelled dark card in place of the photo
            from PIL import ImageDraw
            im = Image.new("RGB", (1300, 2300), (40, 44, 52))
            ImageDraw.Draw(im).text((80, 1100), f"PHOTO: {n}", fill=(150, 160, 170))
        else:
            im = Image.open(src).convert("RGB")
        if meta is not None:
            meta[n] = {"aspect": im.width / im.height, "w": im.width, "h": im.height,
                       "focus": edit.focus_points(im)}
        s = max(1300 / im.width, 2300 / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        dst = hf / "assets" / f"{n}.jpg"
        im.save(dst, quality=90)
        out[n] = f"assets/{n}.jpg"
    return out


def caption_pages(words: list[dict]) -> list[list[dict]]:
    pages, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w["w"][-1:] in ".,?!;" or (len(cur) == 2 and len(w["w"]) > 9):
            pages.append(cur)
            cur = []
    if cur:
        pages.append(cur)
    return pages


def sentence_pages(words: list[dict], max_words: int = 10) -> list[list[dict]]:
    """One sentence per page; a long sentence splits at the comma nearest its middle (else the middle)."""
    def split(seg):
        if len(seg) <= max_words:
            return [seg]
        commas = [k + 1 for k, w in enumerate(seg[:-1]) if w["w"][-1:] in ",;:" and 3 <= k + 1 <= len(seg) - 3]
        cut = min(commas, key=lambda k: abs(k - len(seg) / 2)) if commas else len(seg) // 2
        return split(seg[:cut]) + split(seg[cut:])
    pages, cur = [], []
    for w in words:
        cur.append(w)
        if w["w"][-1:] in ".?!":
            pages += split(cur)
            cur = []
    if cur:
        pages += split(cur)
    return pages


def word_time(shot: dict, target: str, default: float) -> float:
    for w in shot["words"]:
        if norm(w["w"]) == target:
            return w["s"]
    return default


def then_now_html(vid, vs, dur, at, v, imgs):
    """Then vs now, "spot what changed" (breakout study, owner OK Dec 11): the real old photo, aged;
    a divider wipes to today's photo; rings land on what changed; it wipes back, so it loops.
    Keys: then_now: [old, new], labels: ["1890s", "TODAY"], swap_at: WORD, back_at: WORD,
    marks: [{x, y, label, at}] (screen fractions, 0-1). Line the two photos up in the scout."""
    old, new = v["then_now"]
    lo, ln = (v.get("labels") or ["THEN", "NOW"])[:2]
    t_swap = at(v["swap_at"], vs + dur * 0.3) - 0.1 if v.get("swap_at") else vs + min(2.0, dur * 0.3)
    t_back = at(v["back_at"], vs + dur - 0.9) - 0.1 if v.get("back_at") else vs + dur - 0.9
    marks = v.get("marks", [])
    mark_t = [at(m["at"], t_swap + 1.1 + 0.6 * k) - 0.1 if m.get("at") else t_swap + 1.1 + 0.6 * k for k, m in enumerate(marks)]
    if mark_t:                                           # the rings get >= 1.4 s before the wipe back
        t_back = max(t_back, max(mark_t) + 1.4)
    do_back = t_swap + 1.2 < t_back < vs + dur - 0.3
    L = [f'<div class="tn" id="{vid}tn">'
         f'<div class="tn-img old"><div class="bg" id="{vid}to" style="background-image:url({imgs[old]})"></div><i class="tn-grain"></i><i class="tn-vig"></i></div>'
         f'<div class="tn-win" id="{vid}tw"><div class="tn-img new" id="{vid}ti"><div class="bg" id="{vid}tb" style="background-image:url({imgs[new]})"></div></div></div>'
         f'<div class="tn-bar" id="{vid}bar"><i></i></div>'
         f'<div class="tn-lab old" id="{vid}lo">THEN<b>{html.escape(str(lo))}</b></div>'
         f'<div class="tn-lab new" id="{vid}ln">NOW<b>{html.escape(str(ln))}</b></div>'
         + "".join(f'<div class="tn-mark" id="{vid}m{k}" style="left:{m["x"] * 1080 - 90:.0f}px;top:{m["y"] * 1920 - 90:.0f}px">'
                   f'<i></i><span>{html.escape(m.get("label", ""))}</span></div>' for k, m in enumerate(marks))
         + '</div>']
    J = [f'tl.fromTo("#{vid}to",{{scale:1.04}},{{scale:1.1,duration:{dur:.3f},ease:"none"}},{vs:.3f});',
         f'tl.fromTo("#{vid}tb",{{scale:1.04}},{{scale:1.1,duration:{dur:.3f},ease:"none"}},{vs:.3f});',
         f'tl.fromTo("#{vid}lo",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.4,ease:"power3.out"}},{vs + 0.2:.3f});',
         f'tl.fromTo("#{vid}tn .tn-grain",{{x:0,y:0}},{{keyframes:{{x:[0,-20,14,-8,18,0],y:[0,12,-16,8,-6,0]}},duration:0.6,repeat:{int(dur / 0.6) + 1},ease:"steps(1)"}},{vs:.3f});',
         # wipe in: window slides from the right, the image inside counter-slides so it stays put
         f'tl.fromTo("#{vid}tw",{{xPercent:100}},{{xPercent:0,duration:0.9,ease:"power3.inOut"}},{t_swap:.3f});',
         f'tl.fromTo("#{vid}ti",{{xPercent:-100}},{{xPercent:0,duration:0.9,ease:"power3.inOut"}},{t_swap:.3f});',
         f'tl.fromTo("#{vid}bar",{{xPercent:100,opacity:1}},{{xPercent:0,duration:0.9,ease:"power3.inOut"}},{t_swap:.3f});',
         f'tl.to("#{vid}bar",{{opacity:0,duration:0.2}},{t_swap + 0.9:.3f});',
         f'tl.to("#{vid}lo",{{opacity:0,duration:0.25}},{t_swap + 0.2:.3f});',
         f'tl.fromTo("#{vid}ln",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.4,ease:"power3.out"}},{t_swap + 0.7:.3f});']
    for k, m in enumerate(marks):
        tm = mark_t[k]
        J += [f'tl.fromTo("#{vid}m{k} i",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(1.6)"}},{tm:.3f});',
              f'tl.fromTo("#{vid}m{k} span",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.3,ease:"power3.out"}},{tm + 0.2:.3f});',
              f'tl.to("#{vid}m{k} i",{{keyframes:{{scale:[1,1.12,1]}},duration:0.6,repeat:1,ease:"sine.inOut"}},{tm + 0.5:.3f});',
              (f'tl.to("#{vid}m{k}",{{opacity:0,duration:0.2}},{t_back - 0.1:.3f});' if do_back else "")]
    if do_back:                    # wipe back to the old photo: the loop
        J += [f'tl.to("#{vid}tw",{{xPercent:100,duration:0.8,ease:"power3.inOut"}},{t_back:.3f});',
              f'tl.to("#{vid}ti",{{xPercent:-100,duration:0.8,ease:"power3.inOut"}},{t_back:.3f});',
              f'tl.fromTo("#{vid}bar",{{xPercent:0,opacity:1}},{{xPercent:100,duration:0.8,ease:"power3.inOut",immediateRender:false}},{t_back:.3f});',
              f'tl.to("#{vid}ln",{{opacity:0,duration:0.2}},{t_back:.3f});',
              f'tl.to("#{vid}lo",{{opacity:1,duration:0.3}},{t_back + 0.5:.3f});']
    return L, J


def marks_html(vid, vs, dur, at, marks):
    """Rings that land on details of a photo, each on its word. marks: [{x, y, label, at, r}]
    (x, y = screen fractions 0-1, r = ring radius px). Same look as the then-vs-now rings."""
    L, J = [], []
    for k, m in enumerate(marks):
        r = m.get("r", 90)
        tm = at(m["at"], vs + 0.6 + 0.7 * k) - 0.1 if m.get("at") else vs + 0.6 + 0.7 * k
        L.append(f'<div class="tn-mark" id="{vid}k{k}" style="left:{m["x"] * 1080 - r:.0f}px;top:{m["y"] * 1920 - r:.0f}px;'
                 f'width:{2 * r}px;height:{2 * r}px"><i></i><span style="top:{2 * r + 16}px;left:{r - 200}px">'
                 f'{html.escape(m.get("label", ""))}</span></div>')
        J += [f'tl.fromTo("#{vid}k{k} i",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(1.6)"}},{tm:.3f});',
              f'tl.fromTo("#{vid}k{k} span",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.3,ease:"power3.out"}},{tm + 0.2:.3f});',
              f'tl.to("#{vid}k{k} i",{{keyframes:{{scale:[1,1.1,1]}},duration:0.6,repeat:1,ease:"sine.inOut"}},{tm + 0.5:.3f});']
    return L, J


STAMPS = {"fact": ("FACT", "#3DDC84"), "tradition": ("TRADITION", "#E9B44C"), "contested": ("CONTESTED?", "#E8322B"),
          "legend": ("LEGEND", "#B98CFF"), "estimate": ("≈ ESTIMATE", "#6FC3FF")}


def truth_stamp(sid, s0, d, at, st):
    """A rubber stamp for the claim's status (breakout study #9, owner OK Dec 11): it slams in on a word.
    st: "tradition" or {kind, at, text?, x?, y?}."""
    st = {"kind": st} if isinstance(st, str) else st
    if st.get("kind") == "off":
        return [], []
    text, col = STAMPS[st.get("kind", "fact")]
    text = st.get("text", text)
    x, y = st.get("x", 0.66), st.get("y", 0.64)
    t = at(st["at"], s0 + 0.6) - 0.05 if st.get("at") else s0 + min(0.8, d * 0.3)
    L = [f'<div class="tstamp" id="{sid}" style="left:{x * 1080 - 230:.0f}px;top:{y * 1920 - 70:.0f}px;--c:{col}">'
         f'<span>{html.escape(text)}</span></div>']
    J = [f'tl.fromTo("#{sid}",{{opacity:0,scale:2.6,rotation:-2}},{{opacity:1,scale:1,rotation:-9,duration:0.22,ease:"power4.in"}},{t:.3f});',
         f'tl.to("#{sid}",{{keyframes:{{x:[0,6,-4,2,0],y:[0,-3,3,0,0]}},duration:0.35,ease:"power2.out"}},{t + 0.22:.3f});']
    return L, J


def auto_stamp(ep, sh):
    """Default (`stamps: auto`): a stamp on shots whose claims include a non-fact status
    (the weakest wins: contested > tradition > estimate)."""
    if ep.get("stamps", "auto") != "auto" or sh.get("stamp") is not None:   # default auto (owner OK Dec 11); `stamps: off`
        return sh.get("stamp") or None
    status = {c["id"]: c["status"] for c in ep.get("claims", [])}
    have = {status.get(c) for c in sh.get("claims", [])}
    for k in ("contested", "tradition", "estimate"):
        if k in have:
            return k
    return None


def visuals_html(sid, i, sh, s0, s1, at, imgs, imeta=None):
    """A visual for every sentence (owner, Dec 11; docs/19-editing.md). `visuals:` is a list of
    {at: WORD (omit for the shot start), image: key | split: [top, bottom] | piece: scene name,
     tag: "ILLUSTRATIVE · ...", grade: firelight, top: {kicker, head, color}, labels: [..]}.
    Each one covers the frame from its word to the next visual (or the end of the shot)."""
    vs_list = sh["visuals"]
    starts = [s0 if not v.get("at") else max(s0, at(v["at"], s0) - 0.12) for v in vs_list]
    layers, js, late = [], [], []
    cur_top = f"#{sid}top" if sh.get("top") else None
    for k, v in enumerate(vs_list):
        vs = starts[k]
        ve = starts[k + 1] if k + 1 < len(vs_list) else s1
        dur = ve - vs
        vid = f"{sid}v{k}"
        inner = []
        m = (imeta or {}).get(v.get("image"), {})
        as_print = v.get("print", bool(m) and m.get("h", 9999) < 1100)   # small photo: a framed print, not mush
        if v.get("image") and as_print:
            a = m.get("aspect", 0.75)
            mh = v.get("print_h", 1000)                 # max height; keep labels and stamps off the picture
            cy = v.get("print_y", 860 if mh >= 1000 else 380 + mh / 2)
            w = min(900, mh * a); h = w / a
            inner.append(f'<div class="bgw"><div class="bg bgblur" style="background-image:url({imgs[v["image"]]})"></div></div>'
                         f'<div class="print" id="{vid}pr" style="width:{w:.0f}px;height:{h:.0f}px;left:{540 - w / 2:.0f}px;top:{cy - h / 2:.0f}px">'
                         f'<div class="pimg" style="background-image:url({imgs[v["image"]]})"></div></div>')
            js.append(f'tl.fromTo("#{vid}pr",{{scale:0.96,rotation:-3}},{{scale:1.03,rotation:-1,duration:{dur + 0.4:.3f},ease:"sine.inOut"}},{vs:.3f});')
        elif v.get("image"):
            inner.append(f'<div class="bgw"><div class="bg" id="{vid}bg" style="background-image:url({imgs[v["image"]]})"></div></div>'
                         '<div class="grade"></div>')
            js.append(f'tl.fromTo("#{vid}bg",{{scale:1.05}},{{scale:{1.05 + 0.018 * dur:.3f},duration:{dur + 0.4:.3f},ease:"none"}},{vs:.3f});')
        if v.get("split"):
            a, b = v["split"]
            la, lb = (v.get("labels") or ["", ""])[:2]
            inner.append(f'<div class="split"><div class="half a" id="{vid}a"><div class="bg" id="{vid}ba" style="background-image:url({imgs[a]})"></div>'
                         f'<div class="slab" style="top:640px">{html.escape(la)}</div></div>'
                         f'<div class="half b" id="{vid}b"><div class="bg" id="{vid}bb" style="background-image:url({imgs[b]})"></div>'
                         f'<div class="slab" style="top:80px">{html.escape(lb)}</div></div>'
                         f'<div class="seam" id="{vid}sm"></div><div class="or" id="{vid}or">OR</div></div>')
            js += [f'tl.fromTo("#{vid}a",{{xPercent:-100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{vs:.3f});',
                   f'tl.fromTo("#{vid}b",{{xPercent:100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{vs + 0.12:.3f});',
                   f'tl.fromTo("#{vid}sm",{{scaleX:0}},{{scaleX:1,duration:0.5,ease:"power3.out"}},{vs + 0.4:.3f});',
                   f'tl.fromTo("#{vid}or",{{scale:0,rotation:-90}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2)"}},{vs + 0.6:.3f});',
                   f'tl.fromTo("#{vid}ba, #{vid}bb",{{scale:1.06}},{{scale:1.12,duration:{dur:.3f},ease:"none"}},{vs:.3f});']
        if v.get("piece"):
            fn = SCENES.get(v["piece"]) or PIECES[v["piece"]]
            L, J = fn(vid, vs, dur, at, v)
            inner += L; js += J
        if v.get("grade") == "firelight":
            L, J = SCENES["firelight"](vid + "f", vs, dur, at, v)
            inner += L; js += J
        if v.get("then_now"):
            L, J = then_now_html(vid, vs, dur, at, v, imgs)
            inner += L; js += J
        elif v.get("marks"):                  # rings + labels on details of a photo ("look closely…")
            L, J = marks_html(vid, vs, dur, at, v["marks"])
            inner += L; js += J
        if v.get("stamp"):
            L, J = truth_stamp(vid + "st", vs, dur, at, v["stamp"])
            inner += L; js += J
        if v.get("tag"):
            inner.append(f'<div class="illus" id="{vid}tg">{html.escape(v["tag"])}</div>')
            js.append(f'tl.fromTo("#{vid}tg",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.3,ease:"power3.out"}},{vs + 0.3:.3f});')
        layers.append(f'<div class="vis" id="{vid}">{"".join(inner)}</div>')
        if vs > s0 + 0.01:      # a visual that opens the shot is on screen from its first frame (no flash of the base photo)
            js.append(f'tl.fromTo("#{vid}",{{opacity:0,scale:1.04}},{{opacity:1,scale:1,duration:0.3,ease:"power2.out"}},{vs:.3f});')
        if k + 1 < len(vs_list):
            js.append(f'tl.set("#{vid}",{{opacity:0}},{ve + 0.35:.3f});')
        if v.get("top"):
            tp = v["top"]
            col = PALETTE.get(tp.get("color", "emph"), PALETTE["emph"])
            late.append(f'<div class="top" id="{vid}top"><div class="kick">{html.escape(tp.get("kicker", ""))}</div>'
                        f'<div class="head" style="--c:{col}">{html.escape(tp["head"])}</div></div>')
            js.append(f'tl.fromTo("#{vid}top",{{opacity:0}},{{opacity:1,duration:0.01}},{vs:.3f});')
            js.append(f'tl.fromTo("#{vid}top .head",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.45,ease:"back.out(2)"}},{vs + 0.1:.3f});')
            if cur_top:
                js.append(f'tl.to("{cur_top}",{{opacity:0,duration:0.12}},{vs:.3f});')
            cur_top = f"#{vid}top"
    return layers, js, late


def camera_v2(sid, sh, t, sp, meta, ep_focus, src, idx):
    """Edit plan v2 camera on one photo (see reelmaker/edit.py). Returns (layers, js, first_cam).
    Re-frames on each beat with a fast eased move, drifts between beats, and draws callouts
    and the magnifier inset. Transforms and opacity only."""
    s0, s1 = t["start"], t["end"]
    aspect = meta["aspect"] if meta else 1080 / 1920
    pts = [tuple(p) for p in (sh.get("focus") or ep_focus or (meta or {}).get("focus") or [(0.5, 0.5)])]
    cap = edit.zoom_cap(meta["w"], meta["h"]) if meta else 1.5
    box = [edit.to_box(x, y, aspect) for x, y in pts]
    layers, js = [], []
    callouts = list(edit._list(sh.get("callout")))
    insets = list(edit._list(sh.get("inset")))
    beats = sp["beats"]
    cams = []
    k_detail = 0
    for n, (tm, kind) in enumerate(beats):
        if kind == "open":
            c = box[0]
            cam = edit.framing(0.5 + (c[0] - 0.5) * 0.35, 0.5 + (c[1] - 0.5) * 0.35, 1.08)
        elif kind == "callout":
            co = callouts.pop(0)
            bx, by = edit.to_box(co["x"], co["y"], aspect)
            cam = edit.framing(bx, by, min(cap, co.get("z", 1.3)))
            sx, sy = edit.screen_of(bx, by, cam)
            layers.append(callout_html(sid, n, sx, sy, co))
            js += callout_js(sid, n, tm, s1)
        elif kind == "inset":
            ins = insets.pop(0)
            bx, by = edit.to_box(ins["x"], ins["y"], aspect)
            cam = edit.framing(0.5, 0.5, 1.06)
            sx, sy = edit.screen_of(bx, by, cam)
            layers.append(inset_html(sid, n, sx, sy, bx, by, ins, src, aspect))
            js += inset_js(sid, n, tm, s1)
        elif kind == "punch":
            px, py, pz = cams[-1]
            cam = (px, py, round(min(cap + 0.1, pz * 1.12), 4))
        else:
            k_detail += 1
            c = box[k_detail % len(box)] if len(box) > 1 else box[0]
            z = min(cap, 1.55) if k_detail % 2 else min(cap, 1.28)
            if len(box) == 1 and k_detail % 2 == 0:      # one point only: alternate a wider view on the other side
                c = (1 - c[0] * 0.6 - 0.2, c[1])
            cam = edit.framing(c[0], c[1], z)
        cams.append(cam)
    # hook: frame 0 is the poster (docs/18-thumbnails.md): open framing, then a small settle
    x0, y0, z0 = cams[0]
    first = (x0, y0, round(z0 * 1.04, 4)) if idx == 0 else cams[0]
    js.append(f'tl.set("#{sid}bg",{{x:{first[0]},y:{first[1]},scale:{first[2]}}},{s0:.3f});')
    if idx == 0:
        js.append(f'tl.to("#{sid}bg",{{x:{x0},y:{y0},scale:{z0},duration:0.6,ease:"power3.out"}},{s0:.3f});')
    for n, (tm, kind) in enumerate(beats):
        x, y, z = cams[n]
        nxt = beats[n + 1][0] if n + 1 < len(beats) else s1
        if n:
            dur = 0.32 if kind == "punch" else edit.WHIP
            js.append(f'tl.to("#{sid}bg",{{x:{x},y:{y},scale:{z},duration:{dur},ease:"expo.inOut"}},{tm - dur * 0.5:.3f});')
        # drift until the next beat: hold still-ish for callouts, else slow push towards the next framing
        start = tm + (edit.WHIP * 0.5 if n else (0.6 if idx == 0 else 0))
        span = nxt - start - (edit.WHIP * 0.5 if n + 1 < len(beats) else 0)
        if span > 0.2:
            dz = 0.006 if kind in ("callout", "inset") else 0.022
            if n + 1 < len(beats):
                nx, ny, _ = cams[n + 1]
                dx, dy = (nx - x) * 0.06, (ny - y) * 0.06
            else:
                dx, dy = 0, 0
            js.append(f'tl.to("#{sid}bg",{{x:{x + dx:.1f},y:{y + dy:.1f},scale:{z * (1 + dz * span):.4f},duration:{span:.3f},ease:"none"}},{start:.3f});')
    return layers, js, first      # first framing: the loop ending fades back to it


def callout_html(sid, n, sx, sy, co):
    side = co.get("side") or ("left" if sx > 540 else "right")
    lx = sx - 330 if side == "left" else sx + 90
    ly = max(380, min(1240, sy - 210))
    ax0, ay0 = (lx + 260, ly + 70) if side == "left" else (lx + 20, ly + 70)
    # arrow from the label towards the ring, bending slightly
    hx = 1 if side == "right" else -1          # arrowhead opens back towards the label
    mx, my = (ax0 + sx) / 2 + (40 if side == "left" else -40), (ay0 + sy) / 2 - 30
    ex, ey = sx + (70 if side == "right" else -70), sy - 70
    return (f'<div class="callout" id="{sid}co{n}">'
            f'<i class="cring" style="left:{sx - 85:.0f}px;top:{sy - 85:.0f}px"></i>'
            f'<i class="cring r2" style="left:{sx - 85:.0f}px;top:{sy - 85:.0f}px"></i>'
            f'<svg width="1080" height="1920"><path class="carr" pathLength="1" d="M{ax0:.0f} {ay0:.0f} Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}"/>'
            f'<path class="carr ahead" pathLength="1" d="M{ex + hx * 30:.0f} {ey - 14:.0f} L{ex:.0f} {ey:.0f} L{ex + hx * 8:.0f} {ey - 32:.0f}"/></svg>'
            f'<span class="clabel" style="left:{lx:.0f}px;top:{ly:.0f}px">{html.escape(co.get("label", ""))}</span></div>')


def callout_js(sid, n, tm, s1):
    c = f"#{sid}co{n}"
    return [f'tl.fromTo("{c} .cring",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(1.8)"}},{tm + 0.15:.3f});',
            f'tl.fromTo("{c} .r2",{{opacity:0.8,scale:1}},{{opacity:0,scale:1.9,duration:0.9,ease:"power2.out",immediateRender:false}},{tm + 0.45:.3f});',
            f'tl.fromTo("{c} .carr",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.3,stagger:0.18,ease:"power2.out"}},{tm + 0.25:.3f});',
            f'tl.fromTo("{c} .clabel",{{opacity:0,y:14,rotation:-4}},{{opacity:1,y:0,rotation:-4,duration:0.35,ease:"back.out(2)"}},{tm + 0.2:.3f});',
            f'tl.to("{c}",{{opacity:0,duration:0.2}},{(tm + 2.6) if tm + 2.9 < s1 else s1 - 0.2:.3f});']


def inset_html(sid, n, sx, sy, bx, by, ins, src, aspect):
    m = 1.06 * ins.get("zoom", 2.6)            # magnification of the .bg box (camera is at 1.06)
    r = 230
    cx, cy = 540, 640 if sy > 960 else 1240
    dw = max(edit.BOX_W, edit.BOX_H * aspect)   # background-size: cover inside the box
    dh = dw / aspect
    ix, iy = bx * edit.BOX_W - (edit.BOX_W - dw) / 2, by * edit.BOX_H - (edit.BOX_H - dh) / 2
    return (f'<div class="inset" id="{sid}in{n}">'
            f'<i class="cring" style="left:{sx - 70:.0f}px;top:{sy - 70:.0f}px;width:140px;height:140px"></i>'
            f'<div class="lens" style="left:{cx - r}px;top:{cy - r}px;width:{2 * r}px;height:{2 * r}px;'
            f'background-image:url({src});background-size:{dw * m:.0f}px {dh * m:.0f}px;'
            f'background-position:{r - ix * m:.0f}px {r - iy * m:.0f}px"></div>'
            f'<span class="clabel" style="left:{cx - 200}px;top:{cy + r + 18}px;width:400px;text-align:center">{html.escape(ins.get("label", ""))}</span></div>')


def inset_js(sid, n, tm, s1):
    c = f"#{sid}in{n}"
    return [f'tl.fromTo("{c} .cring",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(1.8)"}},{tm + 0.15:.3f});',
            f'tl.fromTo("{c} .lens",{{opacity:0,scale:0.3}},{{opacity:1,scale:1,duration:0.55,ease:"back.out(1.5)"}},{tm + 0.35:.3f});',
            f'tl.fromTo("{c} .clabel",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.3,ease:"power3.out"}},{tm + 0.6:.3f});',
            f'tl.to("{c}",{{opacity:0,duration:0.25}},{min(s1 - 0.3, tm + 3.2):.3f});']


def transition_v2(sid, i, s0, kind, next_kind, s1, has_photo=True):
    """Entry of this shot + exit into the next one. Clips don't overlap, so a whip is an
    exit move (last 0.2 s) followed by an entry move (first 0.34 s)."""
    st, bw = f"#{sid}stage", f"#{sid}bw"     # bw = photo wrapper: scale 1.35 covers a 180 px slide
    js = []
    if kind == "whip_l" or kind == "whip_r":
        sgn = 1 if kind == "whip_l" else -1
        js.append(f'tl.fromTo("{bw}",{{x:{sgn * 180},scale:1.35,filter:"blur(12px)"}},{{x:0,scale:1,filter:"blur(0px)",duration:0.38,ease:"expo.out"}},{s0:.3f});')
    elif kind == "zoom":
        js.append(f'tl.fromTo("{bw}",{{scale:1.4,filter:"blur(8px)"}},{{scale:1,filter:"blur(0px)",duration:0.4,ease:"expo.out"}},{s0:.3f});')
    elif kind == "dip":
        js.append(f'tl.fromTo("{st}",{{opacity:0}},{{opacity:1,duration:0.2,ease:"power2.out"}},{s0:.3f});')
    if not has_photo and next_kind in ("whip_l", "whip_r", "zoom"):
        next_kind = "dip"
    if next_kind in ("whip_l", "whip_r"):
        sgn = -1 if next_kind == "whip_l" else 1
        js.append(f'tl.to("{bw}",{{x:{sgn * 180},scale:1.35,filter:"blur(12px)",duration:0.2,ease:"power3.in"}},{s1 - 0.2:.3f});')
    elif next_kind == "zoom":
        js.append(f'tl.to("{bw}",{{scale:1.5,filter:"blur(6px)",duration:0.2,ease:"power3.in"}},{s1 - 0.2:.3f});')
    elif next_kind == "dip":
        js.append(f'tl.to("{st}",{{opacity:0.15,duration:0.16,ease:"power2.in"}},{s1 - 0.16:.3f});')
    return js


def build(ep_path: Path, draft: bool) -> tuple[Path, Path]:
    ep = yaml.safe_load(ep_path.read_text())
    work = ROOT / "work" / ep["id"]
    hf = work / "hf"
    if hf.exists():
        shutil.rmtree(hf)
    hf.mkdir(parents=True)
    tl = json.loads((work / "timeline.json").read_text())
    T = tl["total"]
    times = {s["id"]: s for s in tl["shots"]}
    imeta: dict = {}
    names = {s["image"] for s in ep["shots"] if s.get("image")}
    for s_ in ep["shots"]:
        for v in s_.get("visuals", []):
            names |= ({v["image"]} if v.get("image") else set()) | set(v.get("split", [])) | set(v.get("then_now", []))
    imgs = prep_images(work, hf, names, draft, imeta)
    v2 = edit.enabled(ep)
    eplan = edit.plan(ep, tl) if v2 else None
    hook_cam = None
    fonts = hf / "assets" / "fonts"
    shutil.copytree(ROOT / "assets" / "fonts", fonts)

    # map layers
    mapmeta = None
    if any(s["template"] == "map_zoom" for s in ep["shots"]):
        mapmeta = json.loads((work / "map" / "layers.json").read_text())
        for L in mapmeta["layers"]:
            shutil.copy(work / "map" / L["file"], hf / "assets" / L["file"])

    clips: list[str] = []   # HTML
    js: list[str] = []      # GSAP timeline code

    def clip(start, dur, track, inner, cls="", style=""):
        return (f'<div class="clip {cls}" data-start="{start:.3f}" data-duration="{dur:.3f}" '
                f'data-track-index="{track}" style="{style}">{inner}</div>')

    for sh in ep["shots"]:   # the visual rule (docs/19-editing.md): one visual per sentence
        n_sent = len(re.findall(r"[.?!](\s|$)", sh.get("say", "").strip() + " "))
        if sh.get("template") == "photo" and n_sent >= 2 and not sh.get("visuals"):
            print(f"  note: shot {sh['id']} has {n_sent} sentences on one picture; add `visuals:` (docs/19 rule)")
    for i, sh in enumerate(ep["shots"]):
        t = times[sh["id"]]
        s0, s1 = t["start"], t["end"]
        d = s1 - s0
        sid = f"s{i}"
        tpl = sh["template"]
        layers = []

        # --- background photo layer (every template except map) ---
        if sh.get("image") and tpl != "map_zoom":
            blur = " bgblur" if tpl in ("evidence", "piece") else ""
            layers.append(f'<div class="bgw" id="{sid}bw"><div class="bg{blur}" id="{sid}bg" style="background-image:url({imgs[sh["image"]]})"></div></div>')
            move = sh.get("move", "push_in")
            if v2 and tpl in edit.PHOTO_TEMPLATES:
                move = "v2"
                L2, J2, cam0 = camera_v2(sid, sh, t, eplan["shots"][sh["id"]], imeta.get(sh["image"]),
                                         ep.get("focus", {}).get(sh["image"]), imgs[sh["image"]], i)
                layers += L2; js += J2
                if i == 0:
                    hook_cam = (imgs[sh["image"]], cam0)
            elif tpl in ("carve_reveal", "carve_diagram", "place_title", "counter", "end_question", "piece"):
                move = "push_in"
            if move == "v2":
                pass
            elif move == "pan_left":
                js.append(f'tl.fromTo("#{sid}bg",{{xPercent:4,scale:1.12}},{{xPercent:-4,scale:1.12,duration:{d:.3f},ease:"none"}},{s0:.3f});')
            elif move == "pull_out":
                js.append(f'tl.fromTo("#{sid}bg",{{scale:1.16}},{{scale:1.04,duration:{d:.3f},ease:"none"}},{s0:.3f});')
            else:
                js.append(f'tl.fromTo("#{sid}bg",{{scale:1.04}},{{scale:1.04+{0.016 * d:.3f},duration:{d:.3f},ease:"none"}},{s0:.3f});')
            if move == "v2":
                pass   # camera_v2 handles frame 0 too (poster rule: photo fully on screen, small settle)
            elif i == 0 and tpl not in ("evidence", "piece"):
                # frame 0 is the reel's poster (Shorts feed while loading, Instagram's default cover): the photo is
                # already fully on screen; it only settles (transform only). docs/18-thumbnails.md, owner OK Dec 11
                js.append(f'tl.fromTo("#{sid}bw",{{scale:1.04}},{{scale:1,duration:0.6,ease:"power3.out"}},{s0:.3f});')
            elif tpl not in ("evidence", "piece"):
                js.append(f'tl.fromTo("#{sid}bw",{{opacity:0,scale:1.06}},{{opacity:1,scale:1,duration:0.42,ease:"power3.out"}},{s0:.3f});')
            else:
                js.append(f'tl.fromTo("#{sid}bg",{{opacity:0.35}},{{opacity:1,duration:0.22,ease:"power2.out"}},{s0:.3f});')
            if "boom" in sh.get("sfx", []) and i > 0:   # no white flash on the poster frame
                layers.append(f'<div class="flash" id="{sid}fl"></div>')
                js.append(f'tl.fromTo("#{sid}fl",{{opacity:0.55}},{{opacity:0,duration:0.45,ease:"power2.out"}},{s0:.3f});')
            layers.append('<div class="grade"></div>')

        # --- template-specific layers ---
        if tpl == "map_zoom" and mapmeta:
            ls = mapmeta["layers"]
            z0, z1 = ls[0]["z"], ls[-1]["z"]
            mhtml = []
            for L in ls:
                pins = "".join(
                    f'<div class="pin{" pin-main" if p["name"] == sh["map"]["label"] else ""}" style="left:{p["x"]}px;top:{p["y"]}px">'
                    f'<i></i><span class="pinlbl" data-z="{L["z"]}">{html.escape(p["name"])}</span></div>'
                    for p in L["pins"] if -200 < p["x"] < 1280 and -200 < p["y"] < 2120
                    and (p["name"] == sh["map"]["label"] or L["z"] in (7, 9)))
                mhtml.append(f'<div class="mlayer" id="{sid}z{L["z"]}" data-z="{L["z"]}">'
                             f'<img src="assets/{L["file"]}">{pins}</div>')
            lat, lon = mapmeta["center"]
            layers.append(f'<div class="map" id="{sid}map">{"".join(mhtml)}</div>')
            layers.append('<div class="grade light"></div>')
            layers.append(f'<div class="reticle" id="{sid}ret"></div>')
            layers.append(f'<div class="hud" id="{sid}hud">{lat:.4f}° N &nbsp; {lon:.4f}° E<br>'
                          f'WIDTH <b id="{sid}km">{ls[0]["width_km"]:,.0f}</b> KM</div>')
            layers.append(f'<div class="credit">{html.escape(mapmeta["credit"])}</div>')
            kms = [L["width_km"] for L in ls]
            zs = [L["z"] for L in ls]
            js.append(f"""
(function(){{
  const zs={json.dumps(zs)}, kms={json.dumps(kms)};
  const cam={{Z:{z0 - 0.3}}};
  function draw(){{
    zs.forEach((z,k)=>{{
      const el=document.getElementById("{sid}z"+z);
      const sc=Math.pow(2,cam.Z-z);
      const op = k===0 ? 1 : Math.min(1,Math.max(0,(cam.Z-z+1.2)/0.9));
      el.style.transform="scale("+sc+")"; el.style.opacity=op;
      el.querySelectorAll(".pinlbl").forEach(p=>p.style.transform="translate(-50%,0) scale("+(1/sc)+")");
      el.querySelectorAll(".pin i").forEach(p=>p.style.transform="translate(-50%,-50%) scale("+(1/sc)+")");
    }});
    const km=kms[0]*Math.pow(2,{z0}-cam.Z);
    document.getElementById("{sid}km").textContent=Math.max(1,Math.round(km)).toLocaleString("en-US");
  }}
  draw();
  tl.to(cam,{{Z:{z0 - 0.3},duration:0.6,onUpdate:draw}},{s0:.3f});
  tl.to(cam,{{Z:{z1 + 0.25},duration:{max(1.2, d - 0.9):.3f},ease:"power2.inOut",onUpdate:draw}},{s0 + 0.6:.3f});
  tl.fromTo("#{sid}ret",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}},{s1 - 0.7:.3f});
}})();""")

        if tpl in ("carve_diagram", "carve_reveal"):
            # a stone layer that is cut away from the top down, with a glowing cut line
            reveal_from = s0 + 0.35
            reveal_to = (s0 + d * 0.55) if tpl == "carve_diagram" else word_time(t, "CUT", s0 + d * 0.5) + 0.3
            layers.append(f'<div class="rock" id="{sid}rock"><svg width="1080" height="1920"><filter id="{sid}n">'
                          f'<feTurbulence type="fractalNoise" baseFrequency="0.022 0.03" numOctaves="5" seed="{i + 3}"/>'
                          f'<feDiffuseLighting surfaceScale="4" lighting-color="#b3a593"><feDistantLight azimuth="235" elevation="50"/></feDiffuseLighting></filter>'
                          f'<rect width="1080" height="1920" filter="url(#{sid}n)"/></svg>'
                          + "".join(f'<div class="stratum" style="top:{y}px"></div>' for y in range(300, 1920, 230))
                          + '</div>')
            layers.append(f'<div class="cutline" id="{sid}cut"></div>')
            layers.append(f'<div class="dust" id="{sid}dust">' + "".join(
                f'<b style="left:{(k * 137) % 1040 + 20}px;animation-delay:0s"></b>' for k in range(26)) + '</div>')
            js.append(f'tl.fromTo("#{sid}rock",{{clipPath:"inset(0% 0 0 0)"}},{{clipPath:"inset(100% 0 0 0)",duration:{reveal_to - reveal_from:.3f},ease:"power1.inOut"}},{reveal_from:.3f});')
            js.append(f'tl.fromTo("#{sid}cut",{{y:0,opacity:1}},{{y:1920,duration:{reveal_to - reveal_from:.3f},ease:"power1.inOut"}},{reveal_from:.3f});')
            js.append(f'tl.to("#{sid}cut",{{opacity:0,duration:0.3}},{reveal_to:.3f});')
            js.append(f'tl.fromTo("#{sid}dust",{{y:-40}},{{y:1900,duration:{reveal_to - reveal_from:.3f},ease:"power1.inOut"}},{reveal_from:.3f});')
            js.append(f'tl.fromTo("#{sid}dust b",{{y:0,opacity:0.9}},{{y:()=>120+rnd()*260,x:()=>(rnd()-.5)*120,opacity:0,duration:0.9,stagger:{{each:{max(0.05, (reveal_to - reveal_from - 0.9) / 26):.3f}}},ease:"power1.in"}},{reveal_from:.3f});')
            if tpl == "carve_reveal":
                layers.append(f'<div class="rays" id="{sid}rays"></div>')
                js.append(f'tl.fromTo("#{sid}rays",{{opacity:0,rotation:0}},{{opacity:0.55,rotation:25,duration:{max(0.5, s1 - reveal_to):.3f},ease:"none"}},{reveal_to:.3f});')

        if tpl == "place_title":
            name = sh["title"]["name"]
            letters = "".join(f'<span class="ltr">{c}</span>' if c != " " else '<span class="ltr" style="width:.4em">&nbsp;</span>' for c in name)
            layers.append('<div class="brackets"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i></div>')
            layers.append(f'<div class="place" id="{sid}place"><div class="pname" style="font-size:{min(150, int(1000 / (len(name) * 0.86)))}px">{letters}</div>'
                          f'<div class="psub">{html.escape(sh["title"]["sub"])}</div></div>')
            js.append(f'tl.fromTo("#{sid}place .ltr",{{opacity:0,y:24,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.45,stagger:0.07,ease:"power3.out"}},{s0 + 0.15:.3f});')
            js.append(f'tl.fromTo("#{sid}place .psub",{{opacity:0,scaleX:1.35}},{{opacity:1,scaleX:1,duration:0.8,ease:"power2.out"}},{s0 + 0.8:.3f});')

        if sh.get("chip"):
            layers.append(f'<div class="chip" id="{sid}chip">{html.escape(sh["chip"])}</div>')
            js.append(f'tl.fromTo("#{sid}chip",{{opacity:0,clipPath:"inset(0 100% 0 0)"}},{{opacity:1,clipPath:"inset(0 0% 0 0)",duration:0.7,ease:"steps(24)"}},{s0 + 1.2:.3f});')

        if sh.get("icons"):
            for k, (st, ic) in enumerate(zip(sh["stamps"], sh["icons"])):
                key = norm(st.split()[-1])
                at = word_time(t, key, s0 + 0.8 + k)
                layers.append(f'<div class="icard" id="{sid}ic{k}" style="top:{600 + k * 230}px">'
                              f'<svg viewBox="0 0 100 100">{ICONS[ic]}'
                              f'<line class="strike" pathLength="1" x1="8" y1="92" x2="92" y2="8"/></svg>'
                              f'<span>{html.escape(st)}</span></div>')
                js.append(f'tl.fromTo("#{sid}ic{k}",{{opacity:0,x:120}},{{opacity:1,x:0,duration:0.35,ease:"power3.out"}},{at - 0.35:.3f});')
                js.append(f'tl.fromTo("#{sid}ic{k} .draw",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.45,stagger:0.08,ease:"power2.out"}},{at - 0.3:.3f});')
                js.append(f'tl.fromTo("#{sid}ic{k} .strike",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.22,ease:"power3.in"}},{at + 0.15:.3f});')
                js.append(f'tl.to("#{sid}ic{k}",{{keyframes:{{x:[0,10,-0.55*10,0.25*10,0],easeEach:"sine.inOut"}},duration:0.5}},{at + 0.37:.3f});')
                js.append(f'tl.to("#{sid}ic{k} span",{{color:"#ff6b5e",duration:0.2}},{at + 0.3:.3f});')
        elif sh.get("stamps"):
            for k, st in enumerate(sh["stamps"]):
                key = norm(st.split()[-1])
                at = word_time(t, key, s0 + 0.8 + k)
                rot = [-8, 6, -4][k % 3]
                layers.append(f'<div class="stamp" id="{sid}st{k}" style="top:{760 + k * 190}px;--r:{rot}deg">{html.escape(st)}</div>')
                js.append(f'tl.fromTo("#{sid}st{k}",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:0.22,ease:"power4.in"}},{at - 0.12:.3f});')

        if tpl == "counter":
            c = sh["counter"]
            start_at = word_time(t, sh.get("counter_from", "TWO"), s0 + 1.0)
            end_at = word_time(t, sh.get("counter_to", "TONNES"), start_at + 1.5) + 0.3
            layers.append(f'<div class="ring" id="{sid}ring">' + "".join(
                f'<i style="inset:{k * 26}px"></i>' for k in range(8)) +
                f'<div class="cnum" id="{sid}num">0</div><div class="cunit">{c["unit"]}</div></div>')
            layers.append(f'<div class="chip low" id="{sid}lbl">{html.escape(c["label"])}</div>')
            js.append(f'tl.fromTo("#{sid}ring",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(1.7)"}},{s0 + 0.3:.3f});')
            js.append(f'(function(){{const o={{v:0}};const el=document.getElementById("{sid}num");'
                      f'tl.to(o,{{v:{c["to"]},duration:{end_at - start_at:.3f},ease:"power2.out",'
                      f'onUpdate:()=>{{el.textContent=Math.round(o.v/1000)*1000>=1000?Math.round(o.v).toLocaleString("en-US"):Math.round(o.v)}}}},{start_at:.3f});}})();')
            js.append(f'tl.fromTo("#{sid}ring i",{{rotation:0}},{{rotation:(k)=>(k%2?-1:1)*(40+k*12),duration:{d:.3f},ease:"none"}},{s0:.3f});')
            js.append(f'tl.fromTo("#{sid}num",{{scale:1}},{{scale:1.12,duration:0.15,yoyo:true,repeat:1,ease:"power2.out"}},{end_at:.3f});')
            js.append(f'tl.fromTo("#{sid}lbl",{{opacity:0}},{{opacity:1,duration:0.3}},{word_time(t, sh.get("label_at", "ESTIMATE"), s0 + 0.5):.3f});')

        if tpl == "evidence":
            e = sh["evidence"]
            layers.append(f'<div class="doc" id="{sid}doc"><div class="dsrc">{html.escape(e["source"])}</div>'
                          f'<div class="dq">“…<span class="hl" id="{sid}hl">{html.escape(e["quote"])}</span>…”</div>'
                          f'<div class="dnote">Paraphrase of the inscription’s praise. Scholars identify the temple as Kailasa.</div></div>')
            layers.append(f'<div class="stamp ev" id="{sid}stamp" style="top:1130px;--r:-7deg">{html.escape(e["stamp"])}</div>')
            js.append(f'tl.fromTo("#{sid}doc",{{opacity:0,y:60,rotation:-2}},{{opacity:1,y:0,rotation:-1,duration:0.6,ease:"power3.out"}},{s0 + 0.2:.3f});')
            hl_at = word_time(t, "ARCHITECT", s0 + 3)
            js.append(f'tl.fromTo("#{sid}hl",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:0.6,ease:"power2.out"}},{hl_at - 0.2:.3f});')
            st_at = word_time(t, "WONDERING", s0 + d - 2.5)
            js.append(f'tl.fromTo("#{sid}stamp",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:0.22,ease:"power4.in"}},{st_at - 0.1:.3f});')
            js.append(f'tl.to("#{sid}doc",{{keyframes:{{x:[0,9,-0.55*9,0.25*9,0],easeEach:"sine.inOut"}},duration:0.5}},{st_at + 0.12:.3f});')
            js.append(f'tl.fromTo("#{sid}doc",{{y:0}},{{y:-18,duration:{d:.3f},ease:"none"}},{s0 + 0.8:.3f});')

        if tpl == "end_question":
            layers.append(f'<div class="cta" id="{sid}cta">{html.escape(sh["cta"])}</div>')
            js.append(f'tl.fromTo("#{sid}top .head",{{scale:1}},{{scale:1.05,duration:0.9,yoyo:true,repeat:3,ease:"sine.inOut"}},{s0 + 1.0:.3f});')
            js.append(f'tl.fromTo("#{sid}cta",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{s0 + 1.4:.3f});')

        at = lambda w, dflt, _t=t: word_time(_t, w, dflt)
        if tpl == "piece":
            L, J = PIECES[sh["piece"]](sid, s0, d, at, sh)
            layers += L; js += J
        for key, fn in OVERLAYS.items():
            if sh.get(key):
                L, J = fn(sid, s0, d, at, sh)
                layers += L; js += J
        late = []                       # per-visual headlines, stacked above the shot's own
        if sh.get("visuals"):
            L, J, late = visuals_html(sid, i, sh, s0, s1, at, imgs, imeta)
            layers += L; js += J
        if sh.get("tag"):
            layers.append(f'<div class="illus">{html.escape(sh["tag"])}</div>')
        stp = auto_stamp(ep, sh)
        if stp:
            L, J = truth_stamp(f"{sid}tst", s0, d, at, stp)
            layers += L; js += J

        # jump-zoom on every other caption page: a "cut" feel without new footage
        if not v2 and sh.get("image") and tpl in ("photo", "evidence", "end_question", "carve_reveal", "place_title"):
            pages = caption_pages(t["words"])
            for n, pg in enumerate(pages[1:], 1):
                ps = pg[0]["s"]
                if n % 2 and s0 + 0.9 < ps < s1 - 0.5:
                    js.append(f'tl.to("#{sid}bw",{{scale:{1 + 0.045 * ((n + 1) // 2):.3f},x:{(-1) ** n * 10},duration:0.55,ease:"expo.out"}},{ps - 0.06:.3f});')

        # hits: a short camera shake on the beat
        for h in sh.get("hits", []):
            if h["fx"] in ("boom", "thud") and v2:
                ht = at(h["at"], s0)
                k = 1.06 if h["fx"] == "boom" else 1.035
                js.append(f'tl.to("#{sid}stage",{{keyframes:{{scale:[1,{k},1]}},duration:0.42,ease:"power2.out"}},{ht - 0.02:.3f});')
            elif h["fx"] in ("boom", "thud"):
                ht = at(h["at"], s0)
                amp = 14 if h["fx"] == "boom" else 8
                js.append(f'tl.to("#{sid}stage",{{keyframes:{{x:[0,{amp},{-0.55 * amp},{0.25 * amp},0],y:[0,{-amp // 2},{0.3 * amp},0,0],easeEach:"sine.inOut"}},duration:0.5}},{ht:.3f});')

        # --- top block: kicker, then the glowing headline 0.5-1 s later ---
        if sh.get("top"):
            tp = sh["top"]
            col = PALETTE.get(tp.get("color", "emph"), PALETTE["emph"])
            layers.append(f'<div class="top" id="{sid}top"><div class="kick">{html.escape(tp["kicker"])}</div>'
                          f'<div class="head" style="--c:{col}">{html.escape(tp["head"])}</div></div>')
            if i == 0:
                # poster frame: kicker and headline readable at frame 0, then a small pop and the glow (transforms only)
                head_at = s0 + 0.15
                js.append(f'tl.fromTo("#{sid}top .head",{{scale:0.94}},{{scale:1,duration:0.5,ease:"back.out(2)"}},{head_at:.3f});')
            else:
                js.append(f'tl.fromTo("#{sid}top .kick",{{opacity:0,y:-14}},{{opacity:1,y:0,duration:0.35,ease:"power3.out"}},{s0 + 0.05:.3f});')
                head_at = s0 + min(0.85, max(0.5, d * 0.18))
                js.append(f'tl.fromTo("#{sid}top .head",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(2)"}},{head_at:.3f});')
            js.append(f'tl.fromTo("#{sid}top",{{y:0}},{{y:-10,duration:{d:.3f},ease:"none"}},{s0:.3f});')
            js.append(f'tl.fromTo("#{sid}top .head",{{"--glow":0}},{{"--glow":1,duration:0.35,yoyo:true,repeat:1,ease:"sine.inOut"}},{head_at + 0.45:.3f});')

        layers += late
        if v2:
            js += transition_v2(sid, i, s0, eplan["shots"][sh["id"]]["transition"],
                                eplan["shots"][ep["shots"][i + 1]["id"]]["transition"] if i + 1 < len(ep["shots"]) else None, s1,
                                has_photo=bool(sh.get("image")) and tpl != "map_zoom")
            if i == len(ep["shots"]) - 1 and hook_cam and ep.get("loop", True):
                src, (cx, cy, cz) = hook_cam
                layers.append(f'<div class="loopend" id="{sid}loop"><div class="bg" style="background-image:url({src});'
                              f'transform:translate({cx}px,{cy}px) scale({cz})"></div></div>')
                js.append(f'tl.fromTo("#{sid}loop",{{opacity:0}},{{opacity:1,duration:0.45,ease:"power2.in"}},{s1 - 0.5:.3f});')
        clips.append(clip(s0, d, 0, f'<div class="stage" id="{sid}stage">' + "".join(layers) + '</div>', cls="shot", style=f"z-index:{i + 1}"))

    subj_words = SUBJECT_WORDS | {str(w).upper() for w in ep.get("subject_words", [])}
    # --- captions ---
    cap_html = []
    sentence_caps = ep.get("captions", "sentence") == "sentence"   # owner OK Dec 11
    pager = sentence_pages if sentence_caps else caption_pages
    allpages = [(i, p, page) for i, sh in enumerate(ep["shots"])
                for p, page in enumerate(pager(times[sh["id"]]["words"]))]
    for n, (i, p, page) in enumerate(allpages if sentence_caps else []):
        # v2 (owner OK Dec 11, docs/19 #7): one sentence, small, sentence case, static; subject words tinted
        ps = page[0]["s"] - 0.08
        pe = page[-1]["e"] + 0.25
        if n + 1 < len(allpages):
            pe = min(pe, allpages[n + 1][2][0]["s"] - 0.1)
        spans = " ".join(f'<span class="{"subj" if norm(w["w"]) in subj_words else ""}">{html.escape(w["w"].lstrip("-"))}</span>'
                         for w in page)
        cid = f"c{i}_{p}"
        cap_html.append(clip(ps, max(0.3, pe - ps), 2, f'<div class="cap sent" id="{cid}">{spans}</div>', cls="capclip"))
        js.append(f'tl.fromTo("#{cid}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.16,ease:"power2.out"}},{ps:.3f});')
    for n, (i, p, page) in enumerate([] if sentence_caps else allpages):
        sh = ep["shots"][i]
        if True:
            ps = page[0]["s"] - 0.05
            pe = page[-1]["e"] + 0.12
            if n + 1 < len(allpages):
                pe = min(pe, allpages[n + 1][2][0]["s"] - 0.06)
            nxt = None
            spans = []
            for k, w in enumerate(page):
                txt = html.escape(w["w"].upper().lstrip("-"))
                kind = "subj" if norm(w["w"]) in subj_words else "emph"
                spans.append(f'<span class="w {kind}" data-s="{w["s"]:.3f}">{txt}</span>')
            cid = f"c{i}_{p}"
            cap_html.append(clip(ps, max(0.2, pe - ps), 2, f'<div class="cap" id="{cid}">{" ".join(spans)}</div>', cls="capclip"))
            js.append(f'tl.fromTo("#{cid}",{{scale:1.12,opacity:0}},{{scale:1,opacity:1,duration:0.12,ease:"power2.out"}},{ps:.3f});')
            for k, w in enumerate(page):
                js.append(f'tl.fromTo("#{cid} .w:nth-child({k + 1})",{{scale:1.08}},{{scale:1,duration:0.18,ease:"power2.out"}},{w["s"]:.3f});')
                js.append(f'tl.set("#{cid} .w:nth-child({k + 1})",{{className:"w {"subj" if norm(w["w"]) in subj_words else "emph"} on"}},{w["s"]:.3f});')

    import random
    rnd = random.Random(int(ep["id"]))
    motes = []
    for k in range(34):
        x, y, sz = rnd.uniform(0, 1080), rnd.uniform(200, 1900), rnd.uniform(3, 9)
        motes.append(f'<b id="m{k}" style="left:{x:.0f}px;top:{y:.0f}px;width:{sz:.1f}px;height:{sz:.1f}px;opacity:{rnd.uniform(.15, .5):.2f}"></b>')
        js.append(f'tl.fromTo("#m{k}",{{y:0,x:0}},{{y:-{rnd.uniform(160, 520):.0f},x:{rnd.uniform(-80, 80):.0f},duration:{T:.3f},ease:"none"}},0);')
    cap_html.append(clip(0, T, 1, "".join(motes), cls="motes"))

    css = (ROOT / "reelmaker" / "templates" / "reel.css").read_text()
    for k, v in PALETTE.items():
        css = css.replace(f"--{k}-placeholder", v)
    page = f"""<!doctype html>
<html lang="en" data-resolution="portrait"><head><meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{css}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{T:.3f}" data-width="1080" data-height="1920">
{"".join(clips)}
{"".join(cap_html)}
</div>
<script>
let _sd = 7; const rnd = () => (_sd = (_sd * 16807) % 2147483647) / 2147483647;
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
tl.set({{}},{{}},{T:.3f});
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>"""
    (hf / "index.html").write_text(page)
    (hf / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                                                     "paths": {"assets": "assets"}}, indent=1))
    (hf / "meta.json").write_text(json.dumps({"id": f"ep{ep['id']}", "name": ep["slug"]}))
    (hf / "package.json").write_text(json.dumps({"name": f"ep{ep['id']}", "private": True, "type": "module"}))
    out = ROOT / "out" / f"{ep['id']}-{ep['slug']}"
    out.mkdir(parents=True, exist_ok=True)
    return hf, out


FPS = 60


def render(hf: Path, out: Path, work: Path, draft: bool) -> Path:
    env = dict(os.environ, DO_NOT_TRACK="1", HYPERFRAMES_TELEMETRY="0")
    silent = out / "video_silent.mp4"
    cmd = ["npx", "--yes", HF, "render", "--output", str(silent), "--fps", str(FPS),
           "--quality", "draft" if draft else "high", "--workers", "4"]
    subprocess.run(cmd, cwd=hf, env=env, check=True)
    final = out / ("draft.mp4" if draft else "final.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(work / "mix.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", str(final)], check=True)
    if not draft:   # platform copy: H.264 high profile, ~15-25 MB for a minute
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final), "-c:v", "libx264", "-crf", "19",
                        "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "copy",
                        "-movflags", "+faststart", str(out / "upload.mp4")], check=True)
    return final


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", type=Path)
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--draft", action="store_true", help="allow missing photos, fast quality")
    a = ap.parse_args()
    hf, out = build(a.episode, a.draft)
    print("composition:", hf / "index.html")
    if a.render:
        ep = yaml.safe_load(a.episode.read_text())
        print("final:", render(hf, out, ROOT / "work" / ep["id"], a.draft))
