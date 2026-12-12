"""Legend scenes: a story told in beats with silhouettes, made in code (owner, Dec 12: "aesthetic animated
scenes for story/legend parts, not cartoonish"). Two looks to choose from:

  look: papercut  layered cut-paper hills in an Indian-miniature palette (indigo, vermilion, gold), depth
                  parallax, gold line-art drawing on, figures as flat paper silhouettes.
  look: puppet    backlit leather shadow puppets (tholu bommalata): warm amber screen with lamp flicker,
                  translucent coloured figures with cut-out ornament, gentle hinged sway.

Piece contract as in scenes.py. Keys:
  look, beats: [{at: WORD, show: [element, ...], hide: [element, ...], act: {element: move}}]
Elements: river, child, woman, yama, temple, rats, moon, lamp. Moves: sink, plead, enter, refuse, pour.
Transforms, opacity and stroke draw-ons only; eased or keyframed (CLAUDE.md).
"""
from __future__ import annotations

import random

W, H = 1080, 1920

# ---------- silhouettes (drawn around (0,0) = feet centre; units px) ----------
WOMAN = ('<path d="M-6,-300 C10,-300 18,-286 16,-268 C14,-252 4,-242 -6,-242 C-20,-242 -28,-256 -26,-270 C-24,-288 -18,-300 -6,-300 Z"/>'
         '<path d="M-30,-286 C-44,-292 -50,-276 -40,-268 C-34,-264 -28,-270 -30,-286 Z"/>'          # hair bun
         '<path d="M-10,-240 C22,-236 34,-212 36,-180 L44,-60 C48,-20 56,0 60,0 L-70,0 C-64,-30 -52,-80 -46,-140 '
         'C-42,-190 -36,-232 -10,-240 Z"/>'                                                          # sari
         '<path class="arm" d="M22,-214 C52,-236 74,-262 92,-292 L100,-286 C84,-252 62,-222 30,-196 Z"/>'
         '<path d="M-46,-140 C-80,-120 -96,-60 -100,-20 L-86,-18 C-80,-60 -64,-110 -40,-128 Z" opacity=".55"/>')   # pallu
CHILD = ('<circle cx="0" cy="-96" r="17"/><path d="M-16,-78 C-24,-50 -22,-20 -14,0 L14,0 C22,-20 24,-50 16,-78 Z"/>'
         '<path d="M-14,-70 L-34,-40 L-28,-36 L-8,-62 Z M14,-70 L34,-40 L28,-36 L8,-62 Z"/>')
YAMA = (# buffalo
        '<path d="M-150,-10 L-140,-90 C-136,-120 -100,-140 -40,-140 L60,-140 C100,-140 120,-128 132,-112 L176,-120 '
        'C196,-122 206,-108 200,-94 L188,-70 C180,-60 168,-58 158,-62 L150,-40 L146,0 L128,0 L126,-46 L-90,-46 '
        'L-96,0 L-114,0 L-118,-50 C-130,-46 -142,-30 -150,-10 Z"/>'
        '<path d="M170,-118 C176,-150 156,-170 132,-170 C150,-160 158,-146 156,-124 Z M196,-116 C214,-140 210,-166 190,-178 C198,-160 198,-142 186,-124 Z"/>'
        # rider
        '<path d="M-20,-140 C-24,-200 -10,-250 20,-262 C50,-250 62,-200 58,-140 Z"/>'
        '<circle cx="20" cy="-286" r="22"/>'
        '<path d="M-2,-304 L4,-336 L12,-316 L20,-344 L28,-316 L36,-336 L42,-304 Z"/>'                # crown
        '<path class="staff" d="M66,-140 L74,-140 L92,-380 L84,-380 Z"/><circle cx="90" cy="-392" r="14" fill="none" stroke-width="6"/>')
TEMPLE = ('<path d="M-120,0 L-120,-120 L-90,-120 L-90,-200 C-90,-260 -50,-330 0,-380 C50,-330 90,-260 90,-200 L90,-120 '
          'L120,-120 L120,0 Z"/><path d="M-4,-380 L-4,-430 L20,-418 L-4,-408 Z"/>'
          '<path d="M-26,0 L-26,-70 C-26,-90 26,-90 26,-70 L26,0 Z" class="door"/>')
RAT_S = ('<path d="M-30,8 C-36,-10 -14,-20 6,-18 C18,-17 28,-10 34,-2 L44,2 C46,4 44,8 40,8 L30,10 C22,16 -18,18 -30,8 Z"/>'
         '<circle cx="18" cy="-14" r="7"/><path d="M-30,6 C-46,4 -52,-8 -44,-16" fill="none" stroke-width="3.5"/>')
LAMP = ('<path d="M-40,0 C-40,22 40,22 40,0 Z"/><path d="M0,-40 C14,-20 10,-8 0,-2 C-10,-8 -14,-20 0,-40 Z" class="flame"/>')

ELEMENTS = {   # element: (svg, x, y, scale): feet on the river bank, clear of the captions (~1380)
    "woman": (WOMAN, 290, 1230, 1.9),
    "child": (CHILD, 560, 1200, 2.2),
    "yama": (YAMA, 750, 1230, 1.65),
    "temple": (TEMPLE, 720, 1230, 1.7),
    "lamp": (LAMP, 540, 1200, 2.0),
}


def _hills(rng, y0, amp, n=7):
    pts = [(-40, y0)]
    for k in range(1, n + 1):
        pts.append((-40 + k * 1160 / n, y0 - rng.uniform(0.2, 1) * amp))
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for (x0, y0_), (x1, y1) in zip(pts, pts[1:]):
        d += f" Q{(x0 + x1) / 2:.0f} {min(y0_, y1) - amp * 0.35:.0f} {x1:.0f} {y1:.0f}"
    return d + " L1120 2000 L-40 2000 Z"


def _river(y):
    return (f"M-60 {y} C180 {y - 40} 360 {y + 40} 540 {y} C720 {y - 40} 900 {y + 40} 1140 {y} "
            f"L1140 {y + 90} C900 {y + 130} 720 {y + 50} 540 {y + 90} C360 {y + 130} 180 {y + 50} -60 {y + 90} Z")


def legend(sid, s0, d, at, it):
    look = it.get("look", "papercut")
    rng = random.Random(sum(map(ord, sid)))
    beats = it.get("beats", [])
    layers, js = [], []
    if look == "papercut":
        layers.append('<div class="lg-sky pc"></div><div class="lg-sun" id="%ssun"></div>' % sid)
        hill_cols = ["#2b2350", "#3a2b5e", "#5b2a4a", "#7a2f3a"]
        for k, (y, amp, c) in enumerate([(900, 200, hill_cols[0]), (1040, 180, hill_cols[1]), (1180, 140, hill_cols[2]), (1320, 90, hill_cols[3])]):
            layers.append(f'<svg class="lg-layer" id="{sid}h{k}" viewBox="0 0 {W} {H}"><path d="{_hills(rng, y, amp)}" fill="{c}" '
                          f'style="filter:drop-shadow(0 -6px 10px rgba(0,0,0,.35))"/>'
                          f'<path class="lg-gold dr" pathLength="1" d="{_hills(rng, y, amp).split(" L1120")[0]}"/></svg>')
            js.append(f'tl.fromTo("#{sid}h{k}",{{x:{-30 - 25 * k}}},{{x:{30 + 25 * k},duration:{d:.3f},ease:"none"}},{s0:.3f});')
            js.append(f'tl.fromTo("#{sid}h{k} .lg-gold",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:1.4,ease:"power2.inOut"}},{s0 + 0.15 * k:.3f});')
        fill, extra = "#120d1c", ""
    else:   # puppet
        layers.append(f'<div class="lg-sky pp"></div><div class="lg-flicker" id="{sid}fl"></div>')
        js.append(f'tl.to("#{sid}fl",{{keyframes:{{opacity:[.55,.8,.62,.9,.58,.75]}},duration:{max(1, d):.3f},ease:"sine.inOut"}},{s0:.3f});')
        fill, extra = "rgba(120,30,20,.82)", ' class="pup"'
    # river (both looks)
    layers.append(f'<svg class="lg-layer" id="{sid}rv" viewBox="0 0 {W} {H}"><path d="{_river(1215)}" class="lg-river {look}"/>'
                  f'<path class="lg-gold dr" pathLength="1" d="M-60 1215 C180 1175 360 1255 540 1215 C720 1175 900 1255 1140 1215"/></svg>')
    for name, (svg, x, y, sc) in ELEMENTS.items():
        layers.append(f'<div class="lg-el{" pup" if look == "puppet" else ""}" id="{sid}{name}" style="left:{x}px;top:{y}px">'
                      f'<svg viewBox="-260 -460 520 520" style="transform:scale({sc})"><g fill="{fill}" stroke="{"#e9b44c" if look == "papercut" else "#1a0c06"}" '
                      f'stroke-width="{2.5 if look == "papercut" else 5}">{svg}</g>'
                      + ('<g class="holes" fill="#ffcf7a" opacity=".55">' + "".join(
                          f'<circle cx="{rng.uniform(-60, 60):.0f}" cy="{rng.uniform(-260, -40):.0f}" r="{rng.uniform(3, 7):.1f}"/>' for _ in range(14)) + '</g>'
                         if look == "puppet" and name in ("woman", "yama") else "")
                      + '</svg></div>')
    rats = "".join(f'<svg class="lg-rat" style="left:{rng.uniform(140, 900):.0f}px;top:{rng.uniform(1170, 1260):.0f}px" viewBox="-54 -26 102 46">'
                   f'<g fill="{fill}" stroke="{"#e9b44c" if look == "papercut" else "#1a0c06"}" stroke-width="2.5">{RAT_S}</g></svg>' for _ in range(26))
    layers.append(f'<div class="lg-rats" id="{sid}rats">{rats}</div>')
    layers.append('<div class="lg-grain"></div><div class="scn-vig"></div>')
    # beats
    for b in beats:
        t = at(b["at"], s0) - 0.15 if b.get("at") else s0 + 0.2
        for e in b.get("show", []):
            if b.get("instant"):      # continuing from the previous shot: already on screen
                tgt = f"#{sid}rats svg" if e == "rats" else (f"#{sid}rv" if e == "river" else f"#{sid}{e}")
                js.append(f'tl.set("{tgt}",{{opacity:1}},{s0:.3f});')
                continue
            if e == "rats":
                js.append(f'tl.fromTo("#{sid}rats svg",{{opacity:0,x:-80,scale:.6}},{{opacity:1,x:0,scale:1,duration:0.5,stagger:{{each:0.04,from:"random"}},ease:"power3.out"}},{t:.3f});')
            elif e == "river":
                js.append(f'tl.fromTo("#{sid}rv",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.6,ease:"power2.out"}},{t:.3f});')
                js.append(f'tl.fromTo("#{sid}rv .lg-gold",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:1.0,ease:"power2.out"}},{t:.3f});')
            else:
                js.append(f'tl.fromTo("#{sid}{e}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.55,ease:"power3.out"}},{t:.3f});')
        for e in b.get("hide", []):
            tgt = f"#{sid}rats" if e == "rats" else (f"#{sid}rv" if e == "river" else f"#{sid}{e}")
            js.append(f'tl.to("{tgt}",{{opacity:0,duration:0.45,ease:"power2.in"}},{t:.3f});')
        for e, mv in (b.get("act") or {}).items():
            tgt = f"#{sid}{e}"
            if mv == "sink":
                js.append(f'tl.to("{tgt}",{{y:90,opacity:0.0,rotation:12,duration:1.6,ease:"power2.in"}},{t + 0.4:.3f});')
            elif mv == "plead":
                js.append(f'tl.to("{tgt} .arm",{{rotation:-14,transformOrigin:"22px -214px",duration:0.6,yoyo:true,repeat:1,ease:"sine.inOut"}},{t:.3f});')
                js.append(f'tl.to("{tgt}",{{x:40,duration:1.2,ease:"sine.inOut"}},{t:.3f});')
            elif mv == "enter":
                js.append(f'tl.fromTo("{tgt}",{{x:420,opacity:0}},{{x:0,opacity:1,duration:1.2,ease:"power3.out"}},{t:.3f});')
            elif mv == "refuse":
                js.append(f'tl.to("{tgt} svg",{{scaleX:-1.1,duration:0.5,ease:"power2.inOut"}},{t:.3f});')
                js.append(f'tl.to("{tgt}",{{x:460,opacity:0,duration:1.4,ease:"power2.in"}},{t + 0.6:.3f});')
            elif mv == "pour":
                js.append(f'tl.fromTo("#{sid}rats svg",{{opacity:0,y:-60,scale:.5}},{{opacity:1,y:0,scale:1,duration:0.45,stagger:{{each:0.05,from:"center"}},ease:"back.out(2)"}},{t:.3f});')
    if look == "puppet":   # hinged sway on every figure
        js.append(f'tl.to("#{sid}woman svg, #{sid}yama svg, #{sid}temple svg",{{keyframes:{{rotation:[0,1.6,-1.2,1,0]}},duration:{max(1, d):.3f},ease:"sine.inOut"}},{s0:.3f});')
    else:
        js.append(f'tl.fromTo("#{sid}sun",{{y:60,scale:.9}},{{y:-40,scale:1.05,duration:{d:.3f},ease:"none"}},{s0:.3f});')
    return layers, js


LEGEND = {"legend": legend}
