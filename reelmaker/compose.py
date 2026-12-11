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

from reelmaker.pieces import OVERLAYS, PIECES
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


def prep_images(work: Path, hf: Path, names: set[str], draft: bool) -> dict[str, str]:
    """Resize photos for a 1080x1920 cover with room to move; fall back in draft mode."""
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


def word_time(shot: dict, target: str, default: float) -> float:
    for w in shot["words"]:
        if norm(w["w"]) == target:
            return w["s"]
    return default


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
    imgs = prep_images(work, hf, {s["image"] for s in ep["shots"] if s.get("image")}, draft)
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
            if tpl in ("carve_reveal", "carve_diagram", "place_title", "counter", "end_question", "piece"):
                move = "push_in"
            if move == "pan_left":
                js.append(f'tl.fromTo("#{sid}bg",{{xPercent:4,scale:1.12}},{{xPercent:-4,scale:1.12,duration:{d:.3f},ease:"none"}},{s0:.3f});')
            elif move == "pull_out":
                js.append(f'tl.fromTo("#{sid}bg",{{scale:1.16}},{{scale:1.04,duration:{d:.3f},ease:"none"}},{s0:.3f});')
            else:
                js.append(f'tl.fromTo("#{sid}bg",{{scale:1.04}},{{scale:1.04+{0.016 * d:.3f},duration:{d:.3f},ease:"none"}},{s0:.3f});')
            if i == 0 and tpl not in ("evidence", "piece"):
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

        # jump-zoom on every other caption page: a "cut" feel without new footage
        if sh.get("image") and tpl in ("photo", "evidence", "end_question", "carve_reveal", "place_title"):
            pages = caption_pages(t["words"])
            for n, pg in enumerate(pages[1:], 1):
                ps = pg[0]["s"]
                if n % 2 and s0 + 0.9 < ps < s1 - 0.5:
                    js.append(f'tl.to("#{sid}bw",{{scale:{1 + 0.045 * ((n + 1) // 2):.3f},x:{(-1) ** n * 10},duration:0.55,ease:"expo.out"}},{ps - 0.06:.3f});')

        # hits: a short camera shake on the beat
        for h in sh.get("hits", []):
            if h["fx"] in ("boom", "thud"):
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

        clips.append(clip(s0, d, 0, f'<div class="stage" id="{sid}stage">' + "".join(layers) + '</div>', cls="shot", style=f"z-index:{i + 1}"))

    subj_words = SUBJECT_WORDS | {w.upper() for w in ep.get("subject_words", [])}
    # --- captions: 1-3 words per page, active word coloured ---
    cap_html = []
    allpages = [(i, p, page) for i, sh in enumerate(ep["shots"])
                for p, page in enumerate(caption_pages(times[sh["id"]]["words"]))]
    for n, (i, p, page) in enumerate(allpages):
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
