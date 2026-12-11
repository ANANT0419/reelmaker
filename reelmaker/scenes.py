"""Rich animated drawings for "a visual for every sentence" (owner, Dec 11; docs/19-editing.md).

Each scene is a piece: fn(sid, s0, d, at, item) -> (layers_html, js), the same contract as
reelmaker/pieces.py, so it can fill a whole shot (`template: piece`) or one visual inside a shot
(`visuals: [{at: WORD, piece: name, ...}]`, see compose.py). Transforms, opacity and SVG stroke
draw-ons only; every move is eased or keyframed (CLAUDE.md render rules).

Scenes here: solstice_plan, site_map, bone_count, year_ring. Overlays: firelight. All drawings are
schematic and labelled as such where scale matters.
"""
from __future__ import annotations

import html
import math
import random

W, H = 1080, 1920


def _rng(sid):
    return random.Random(sum(map(ord, sid)) * 7919)


def _bg(kind="night"):
    if kind == "night":
        return ('<div class="scn-bg night"></div><div class="scn-grid"></div>'
                '<div class="scn-vig"></div>')
    return f'<div class="scn-bg {kind}"></div><div class="scn-vig"></div>'


def _stars(sid, n=70):
    r = _rng(sid + "st")
    return "".join(f'<b style="left:{r.uniform(0, W):.0f}px;top:{r.uniform(60, H - 200):.0f}px;'
                   f'opacity:{r.uniform(.15, .7):.2f};transform:scale({r.uniform(.4, 1.3):.2f})"></b>' for _ in range(n))


BONE = ('<path d="M-30,-6 L30,-6 A9,9 0 1 1 36,-14 A9,9 0 1 1 36,0 A9,9 0 1 1 36,14 A9,9 0 1 1 30,6 '
        'L-30,6 A9,9 0 1 1 -36,14 A9,9 0 1 1 -36,0 A9,9 0 1 1 -36,-14 A9,9 0 1 1 -30,-6 Z"/>')

PIG = ('<path d="M-46,4 C-46,-22 -22,-34 4,-34 C26,-34 44,-24 50,-8 L62,-10 C66,-10 68,-4 66,0 '
       'L58,6 C56,20 44,30 30,30 L26,44 L16,44 L14,32 L-14,32 L-16,44 L-26,44 L-28,30 '
       'C-40,26 -46,16 -46,4 Z M-30,-28 L-22,-46 L-12,-32 Z"/><circle cx="34" cy="-12" r="3.4" fill="#2a1a1d"/>')


# ---------- 1. Stonehenge from above, with the solstice axis ----------
def solstice_plan(sid, s0, d, at, it):
    """Top-down plan: earthwork, Aubrey holes, sarsen circle, trilithon horseshoe, Heel Stone,
    the Avenue. Then the solstice axis draws: summer sunrise to the NE, winter sunset to the SW."""
    cx, cy, R = 540, 860, 330
    ax = math.radians(50)                                 # azimuth of the axis, from north
    ux, uy = math.sin(ax), -math.cos(ax)                  # screen direction of NE
    svg = []
    svg.append(f'<circle class="dr bank" pathLength="1" cx="{cx}" cy="{cy}" r="{R}"/>')
    svg.append(f'<circle class="dr ditch" pathLength="1" cx="{cx}" cy="{cy}" r="{R + 22}"/>')
    for k in range(56):                                   # Aubrey holes
        a = 2 * math.pi * k / 56
        svg.append(f'<circle class="aub" cx="{cx + 300 * math.sin(a):.1f}" cy="{cy - 300 * math.cos(a):.1f}" r="5"/>')
    for k in range(30):                                   # sarsen circle uprights
        a = 2 * math.pi * k / 30
        x, y = cx + 132 * math.sin(a), cy - 132 * math.cos(a)
        svg.append(f'<rect class="sar" x="{x - 9:.1f}" y="{y - 13:.1f}" width="18" height="26" rx="3" '
                   f'transform="rotate({math.degrees(a):.1f} {x:.1f} {y:.1f})"/>')
    svg.append(f'<circle class="dr lint" pathLength="1" cx="{cx}" cy="{cy}" r="132"/>')
    for k in range(5):                                    # trilithon horseshoe, open to the NE
        a = ax + math.radians(180 + (k - 2) * 38)
        x, y = cx + 70 * math.sin(a), cy - 70 * math.cos(a)
        svg.append(f'<rect class="tri" x="{x - 22:.1f}" y="{y - 11:.1f}" width="44" height="22" rx="4" '
                   f'transform="rotate({math.degrees(a) + 90:.1f} {x:.1f} {y:.1f})"/>')
    hx, hy = cx + 470 * ux, cy + 470 * uy                 # Heel Stone
    svg.append(f'<rect class="heel" x="{hx - 14:.1f}" y="{hy - 14:.1f}" width="28" height="28" rx="6"/>')
    px, py = -uy, ux                                      # Avenue: two banks running NE
    for s in (-1, 1):
        x0, y0 = cx + (R + 10) * ux + s * 40 * px, cy + (R + 10) * uy + s * 40 * py
        x1, y1 = cx + 900 * ux + s * 40 * px, cy + 900 * uy + s * 40 * py
        svg.append(f'<path class="dr ave" pathLength="1" d="M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f}"/>')
    # the axis
    ne = (cx + 440 * ux, cy + 440 * uy)
    sw = (cx - 440 * ux, cy - 440 * uy)
    svg.append(f'<path class="dr axis glow" id="{sid}axa" pathLength="1" d="M{cx} {cy} L{ne[0]:.0f} {ne[1]:.0f}"/>')
    svg.append(f'<path class="dr axis glow sw" id="{sid}axb" pathLength="1" d="M{cx} {cy} L{sw[0]:.0f} {sw[1]:.0f}"/>')
    sun = lambda x, y, c, idn: (f'<g class="sun" id="{idn}" style="transform-origin:{x:.0f}px {y:.0f}px">'
                                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="64" fill="{c}" opacity=".22"/>'
                                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="36" fill="{c}"/>'
                                + "".join(f'<line x1="{x + 46 * math.cos(t):.0f}" y1="{y + 46 * math.sin(t):.0f}" '
                                          f'x2="{x + 60 * math.cos(t):.0f}" y2="{y + 60 * math.sin(t):.0f}" stroke="{c}" stroke-width="6" stroke-linecap="round"/>'
                                          for t in [k * math.pi / 6 for k in range(12)]) + '</g>')
    svg.append(sun(*ne, "#FFC94A", f"{sid}sn"))
    svg.append(sun(*sw, "#FF6A3D", f"{sid}ss"))
    labels = [
        (f"{sid}la", ne[0] - 460, ne[1] - 40, "SUMMER SUNRISE", "#FFD86B", "NORTH-EAST · JUNE"),
        (f"{sid}lb", sw[0] + 90, sw[1] - 10, "WINTER SUNSET", "#FF8A5C", "SOUTH-WEST · DECEMBER"),
    ]
    lab = "".join(f'<div class="scn-lab" id="{i}" style="left:{x:.0f}px;top:{y:.0f}px;color:{c}">{t}<small>{s}</small></div>'
                  for i, x, y, t, c, s in labels)
    layers = [_bg("night"), f'<div class="scn-stars">{_stars(sid)}</div>',
              f'<div class="scn-plan" id="{sid}pl"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(svg)}</svg></div>',
              lab,
              f'<div class="scn-compass" id="{sid}cp" style="left:80px;top:440px"><i></i><span>N</span></div>',
              f'<div class="scn-note" style="top:1300px;left:auto;right:80px">PLAN VIEW · SCHEMATIC</div>']
    t_sun = at(it.get("sunrise_at", ""), s0 + d * 0.38) - 0.2
    t_set = at(it.get("sunset_at", ""), s0 + d * 0.62) - 0.2
    P = f"#{sid}pl"
    js = [
        f'tl.fromTo("{P}",{{scale:1.18,rotation:-8}},{{scale:1,rotation:0,duration:{max(1.2, d * 0.7):.3f},ease:"power3.out"}},{s0:.3f});',
        f'tl.fromTo("{P} .bank, {P} .ditch",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.9,stagger:0.12,ease:"power2.inOut"}},{s0 + 0.05:.3f});',
        f'tl.fromTo("{P} .aub",{{opacity:0,scale:0,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.25,stagger:0.008,ease:"back.out(3)"}},{s0 + 0.3:.3f});',
        f'tl.fromTo("{P} .sar",{{opacity:0,scale:0,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.3,stagger:0.018,ease:"back.out(2.5)"}},{s0 + 0.45:.3f});',
        f'tl.fromTo("{P} .lint",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.6,ease:"power2.out"}},{s0 + 0.9:.3f});',
        f'tl.fromTo("{P} .tri, {P} .heel",{{opacity:0,scale:1.8,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.35,stagger:0.07,ease:"power3.out"}},{s0 + 0.95:.3f});',
        f'tl.fromTo("{P} .ave",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.8,stagger:0.1,ease:"power2.out"}},{s0 + 1.1:.3f});',
        f'tl.fromTo("#{sid}axa",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.55,ease:"power3.out"}},{t_sun:.3f});',
        f'tl.fromTo("#{sid}sn",{{opacity:0,scale:0.2,svgOrigin:"{ne[0]:.0f} {ne[1]:.0f}"}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(1.8)"}},{t_sun + 0.35:.3f});',
        f'tl.fromTo("#{sid}la",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.35,ease:"power3.out"}},{t_sun + 0.45:.3f});',
        f'tl.fromTo("#{sid}axb",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.55,ease:"power3.out"}},{t_set:.3f});',
        f'tl.fromTo("#{sid}ss",{{opacity:0,scale:0.2,svgOrigin:"{sw[0]:.0f} {sw[1]:.0f}"}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(1.8)"}},{t_set + 0.35:.3f});',
        f'tl.fromTo("#{sid}lb",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.35,ease:"power3.out"}},{t_set + 0.45:.3f});',
        f'tl.to("#{sid}sn",{{rotation:30,svgOrigin:"{ne[0]:.0f} {ne[1]:.0f}",duration:{max(1, d):.3f},ease:"none"}},{s0:.3f});',
        f'tl.to("#{sid}ss",{{rotation:30,svgOrigin:"{sw[0]:.0f} {sw[1]:.0f}",duration:{max(1, d):.3f},ease:"none"}},{s0:.3f});',
        f'tl.fromTo("#{sid}cp i",{{rotation:-40}},{{rotation:0,duration:1.2,ease:"elastic.out(1,0.5)"}},{s0 + 0.2:.3f});',
    ]
    return layers, js


# ---------- 2. Site map: Stonehenge, the Avenue, the Avon, Durrington Walls ----------
def _ll(lat, lon):
    """Lat/lon -> screen px, ~205 px per km, centred between Stonehenge and Durrington Walls."""
    return 470 + (lon + 1.806) * 14309, 880 + (51.183 - lat) * 22796


AVON = [(51.214, -1.781), (51.204, -1.7795), (51.196, -1.7805), (51.189, -1.7835), (51.182, -1.7815),
        (51.176, -1.7765), (51.1715, -1.7815), (51.1685, -1.7895), (51.163, -1.7905), (51.152, -1.787)]
AVENUE = [(51.1789, -1.8262), (51.1818, -1.8222), (51.1834, -1.8196), (51.1832, -1.8120), (51.1822, -1.8040),
          (51.1790, -1.7975), (51.1745, -1.7925), (51.1712, -1.7885)]


def _path(pts):
    xy = [_ll(*p) for p in pts]
    d = f"M{xy[0][0]:.0f} {xy[0][1]:.0f}"
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
        d += f" Q{x0:.0f} {y0:.0f} {(x0 + x1) / 2:.0f} {(y0 + y1) / 2:.0f}"
    return d + f" L{xy[-1][0]:.0f} {xy[-1][1]:.0f}"


def site_map(sid, s0, d, at, it):
    sh = _ll(51.1789, -1.8262)
    dw = _ll(51.1925, -1.7867)
    wh = _ll(51.1895, -1.7856)
    r = _rng(sid)
    contours = "".join(
        f'<ellipse class="cont" cx="{r.uniform(80, 1000):.0f}" cy="{r.uniform(450, 1350):.0f}" '
        f'rx="{r.uniform(90, 260):.0f}" ry="{r.uniform(50, 160):.0f}" transform="rotate({r.uniform(-40, 40):.0f})"/>'
        for _ in range(16))
    svg = [
        f'<g class="terrain">{contours}</g>',
        f'<path class="dr river" pathLength="1" d="{_path(AVON)}"/>',
        f'<path class="dr river core" pathLength="1" d="{_path(AVON)}"/>',
        f'<path class="dr avenue" pathLength="1" d="{_path(AVENUE)}"/>',
        f'<circle class="henge big" cx="{dw[0]:.0f}" cy="{dw[1]:.0f}" r="50"/>',
        f'<circle class="henge" cx="{wh[0]:.0f}" cy="{wh[1]:.0f}" r="12"/>',
        f'<circle class="henge sh" cx="{sh[0]:.0f}" cy="{sh[1]:.0f}" r="22"/>',
        f'<path class="dr dist" pathLength="1" d="M{sh[0]:.0f} {sh[1]:.0f} Q{(sh[0] + dw[0]) / 2 - 40:.0f} {(sh[1] + dw[1]) / 2 - 120:.0f} {dw[0]:.0f} {dw[1]:.0f}"/>',
    ]
    mx, my = (sh[0] + dw[0]) / 2 - 20, (sh[1] + dw[1]) / 2 - 110
    pins = [
        (f"{sid}p1", sh, "STONEHENGE", "#8FE3FF"),
        (f"{sid}p2", dw, "DURRINGTON WALLS", "#FFD23F"),
    ]
    pin_html = "".join(f'<div class="scn-pin{" r" if x > 600 else ""}" id="{i}" style="left:{x:.0f}px;top:{y:.0f}px;--c:{c}"><i></i>'
                       f'<span>{t}</span></div>' for i, (x, y), t, c in pins)
    small = (f'<div class="scn-small" id="{sid}s1" style="left:{_ll(51.168, -1.790)[0] - 230:.0f}px;top:{_ll(51.168, -1.790)[1]:.0f}px">RIVER AVON</div>'
             f'<div class="scn-small" id="{sid}s2" style="left:{_ll(51.1836, -1.8150)[0] - 60:.0f}px;top:{_ll(51.1836, -1.8150)[1] - 46:.0f}px">THE AVENUE</div>'
             f'<div class="scn-small" id="{sid}s3" style="left:{wh[0] + 18:.0f}px;top:{wh[1] + 6:.0f}px">WOODHENGE</div>')
    layers = [_bg("land"),
              f'<div class="scn-map" id="{sid}mp"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(svg)}</svg>'
              f'{pin_html}{small}<div class="scn-km" id="{sid}km" style="left:{mx - 60:.0f}px;top:{my - 50:.0f}px">≈ 3 KM</div></div>',
              f'<div class="scn-scale" style="left:80px;top:1270px"><i style="width:205px"></i><span>1 KM</span></div>',
              f'<div class="scn-compass" style="left:80px;top:440px"><i></i><span>N</span></div>',
              f'<div class="scn-note" style="top:1300px;left:auto;right:80px">SCHEMATIC MAP</div>']
    t_pin2 = at(it.get("place_at", ""), s0 + d * 0.35) - 0.2
    M = f"#{sid}mp"
    js = [
        f'tl.fromTo("{M}",{{scale:1.35,x:120,y:-60}},{{scale:1,x:0,y:0,duration:{max(1.4, d * 0.55):.3f},ease:"power3.inOut"}},{s0:.3f});',
        f'tl.fromTo("{M}",{{rotation:0}},{{rotation:-2,duration:{d:.3f},ease:"none"}},{s0:.3f});',
        f'tl.fromTo("{M} .terrain",{{opacity:0}},{{opacity:1,duration:0.6}},{s0:.3f});',
        f'tl.fromTo("{M} .river",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:1.2,ease:"power2.inOut"}},{s0 + 0.1:.3f});',
        f'tl.fromTo("#{sid}p1",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:0.45,ease:"bounce.out"}},{s0 + 0.3:.3f});',
        f'tl.fromTo("{M} .sh",{{opacity:0,scale:0,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}},{s0 + 0.35:.3f});',
        f'tl.fromTo("{M} .avenue",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:1.0,ease:"power2.out"}},{s0 + 0.6:.3f});',
        f'tl.fromTo("#{sid}s1, #{sid}s2",{{opacity:0}},{{opacity:1,duration:0.4,stagger:0.25}},{s0 + 0.9:.3f});',
        f'tl.fromTo("{M} .dist",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.7,ease:"power2.inOut"}},{t_pin2 - 0.4:.3f});',
        f'tl.fromTo("#{sid}p2",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:0.45,ease:"bounce.out"}},{t_pin2:.3f});',
        f'tl.fromTo("{M} .big, {M} .henge:not(.sh):not(.big)",{{opacity:0,scale:0,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.4,stagger:0.15,ease:"back.out(2)"}},{t_pin2 + 0.05:.3f});',
        f'tl.fromTo("#{sid}s3",{{opacity:0}},{{opacity:1,duration:0.3}},{t_pin2 + 0.4:.3f});',
        f'tl.fromTo("#{sid}km",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.3,ease:"power4.in"}},{t_pin2 + 0.3:.3f});',
        f'tl.fromTo("#{sid}p2 i",{{boxShadow:"0 0 0 0 rgba(255,210,63,.8)"}},{{boxShadow:"0 0 0 40px rgba(255,210,63,0)",duration:1.0,repeat:1,ease:"power2.out"}},{t_pin2 + 0.4:.3f});',
    ]
    return layers, js


# ---------- 3. Bones: a field of bone icons that fills up, then turns pig-pink ----------
def bone_count(sid, s0, d, at, it):
    """Overlay for the (illustrative) bones photo: hundreds of bones drop in, a counter runs to
    the narrated amount, then most of them turn pink on "pigs"."""
    r = _rng(sid)
    cols, rows = 11, 10
    icons = []
    for k in range(cols * rows):
        c, rw = k % cols, k // cols
        x = 70 + c * 86 + r.uniform(-14, 14) + (43 if rw % 2 else 0)
        y = 660 + rw * 58 + r.uniform(-10, 10)
        if x > 1020:
            continue
        pig = r.random() < 0.8
        icons.append(f'<svg class="bn{" pg" if pig else ""}" style="left:{x - 40:.0f}px;top:{y - 20:.0f}px" '
                     f'viewBox="-46 -24 92 48"><g transform="rotate({r.uniform(-50, 50):.0f})">{BONE}</g></svg>')
    order = list(range(len(icons)))
    r.shuffle(order)
    label = it.get("label", "BONES")
    total = int(it.get("count", 10000))
    plus = it.get("plus", "+")
    layers = ['<div class="scn-dim"></div>',
              f'<div class="scn-bones" id="{sid}bf">{"".join(icons)}</div>',
              f'<div class="scn-count" id="{sid}ct"><b id="{sid}n">0</b><em id="{sid}pl">{html.escape(plus)}</em>'
              f'<span>{html.escape(label)}</span></div>',
              f'<div class="scn-pill" id="{sid}pig">{html.escape(it.get("pig_label", "MOSTLY PIG"))}</div>']
    t_pig = at(it.get("pig_at", "PIGS"), s0 + d * 0.6) - 0.1
    t_end = min(t_pig - 0.2, s0 + d * 0.55)
    B = f"#{sid}bf"
    js = [
        f'tl.fromTo("{B} .bn",{{opacity:0,y:-120,rotation:-30,scale:1.4}},{{opacity:1,y:0,rotation:0,scale:1,duration:0.45,ease:"bounce.out",'
        f'stagger:{{each:{max(0.004, (t_end - s0 - 0.6) / len(icons)):.4f},from:"random"}}}},{s0 + 0.2:.3f});',
        f'tl.fromTo("#{sid}ct",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},{s0 + 0.1:.3f});',
        f'(function(){{const o={{v:0}};const el=document.getElementById("{sid}n");'
        f'tl.to(o,{{v:{total},duration:{max(0.8, t_end - s0 - 0.2):.3f},ease:"power2.in",'
        f'onUpdate:()=>{{el.textContent=Math.round(o.v/10)*10>=1000?(Math.round(o.v/100)*100).toLocaleString("en-US"):Math.round(o.v)}}}},{s0 + 0.2:.3f});}})();',
        f'tl.fromTo("#{sid}pl",{{opacity:0,scale:2.5}},{{opacity:1,scale:1,duration:0.25,ease:"power4.in"}},{t_end:.3f});',
        f'tl.to("#{sid}ct",{{keyframes:{{scale:[1,1.08,1]}},duration:0.35,ease:"power2.out"}},{t_end + 0.2:.3f});',
        f'tl.to("{B} .pg path",{{fill:"#FF9DB4",duration:0.3,stagger:{{each:0.006,from:"random"}},ease:"power1.out"}},{t_pig:.3f});',
        f'tl.to("{B} .bn:not(.pg)",{{opacity:0.35,duration:0.4}},{t_pig:.3f});',
        f'tl.fromTo("#{sid}pig",{{opacity:0,scale:2.2,rotation:-6}},{{opacity:1,scale:1,rotation:-6,duration:0.25,ease:"power4.in"}},{t_pig + 0.3:.3f});',
    ]
    return layers, js


# ---------- 4. The year ring: born in spring + 9 months = midwinter ----------
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def _arc(cx, cy, r, a0, a1):
    p = lambda a: (cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 {large} 1 {x1:.1f} {y1:.1f}"


def year_ring(sid, s0, d, at, it):
    cx, cy, R = 540, 840, 300
    start = 30 * (2 + 20 / 31)        # ~21 March (spring equinox), degrees from 1 Jan at the top
    end = 30 * (11 + 20 / 31)         # ~21 December (winter solstice)
    seasons = [(60, 150, "#6EE7A8"), (150, 240, "#FFD23F"), (240, 330, "#FF8A1F"), (330, 420, "#9FD8FF")]   # MAM JJA SON DJF
    svg = [f'<circle class="yr-base" cx="{cx}" cy="{cy}" r="{R}"/>']
    for a0, a1, c in seasons:
        svg.append(f'<path class="yr-season" d="{_arc(cx, cy, R + 34, a0 + 1, a1 - 1)}" stroke="{c}"/>')
    for m in range(12):
        a = math.radians(m * 30)
        x0, y0 = cx + (R - 18) * math.sin(a), cy - (R - 18) * math.cos(a)
        x1, y1 = cx + (R + 14) * math.sin(a), cy - (R + 14) * math.cos(a)
        svg.append(f'<line class="yr-tick" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>')
    svg.append(f'<path class="dr yr-prog" id="{sid}pg" pathLength="1" d="{_arc(cx, cy, R, start, end)}"/>')
    labels = "".join(
        f'<div class="yr-m" style="left:{cx + (R + 84) * math.sin(math.radians(m * 30 + 15)) - 40:.0f}px;'
        f'top:{cy - (R + 84) * math.cos(math.radians(m * 30 + 15)) - 18:.0f}px">{MONTHS[m]}</div>' for m in range(12))
    bx, by = cx + R * math.sin(math.radians(start)), cy - R * math.cos(math.radians(start))
    ex, ey = cx + R * math.sin(math.radians(end)), cy - R * math.cos(math.radians(end))
    layers = [_bg("night"), f'<div class="scn-stars">{_stars(sid, 50)}</div>',
              f'<div class="yr" id="{sid}yr"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(svg)}</svg>{labels}',
              f'<div class="yr-dot born" id="{sid}b" style="left:{bx - 16:.0f}px;top:{by - 16:.0f}px"></div>',
              f'<div class="yr-tag" id="{sid}bt" style="left:{bx + 34:.0f}px;top:{by - 30:.0f}px">BORN<small>SPRING</small></div>',
              f'<div class="yr-dot end" id="{sid}e" style="left:{ex - 22:.0f}px;top:{ey - 22:.0f}px"></div>',
              f'<div class="yr-tag cold" id="{sid}et" style="left:340px;top:{cy + 120}px;width:400px;text-align:center">MIDWINTER<small>WINTER SOLSTICE</small></div>',
              f'<div class="yr-rider" id="{sid}rd" style="transform-origin:{cx}px {cy}px"><svg class="yr-pig" '
              f'style="left:{cx - 46:.0f}px;top:{cy - R + 26:.0f}px" viewBox="-70 -50 140 100">{PIG}</svg></div></div>',
              f'<div class="yr-centre" id="{sid}c"><b id="{sid}n">0</b><span>MONTHS</span></div>',
              f'<div class="yr-snow" id="{sid}sn">' + "".join(
                  f'<i style="left:{x}px;animation-delay:0s"></i>' for x in range(60, 1040, 70)) + '</div>']
    t0 = at(it.get("born_at", "BORN"), s0 + 0.3)
    t1 = at(it.get("end_at", "MIDWINTER"), s0 + d * 0.7)
    run = max(1.2, t1 - t0 - 0.2)
    Y = f"#{sid}yr"
    js = [
        f'tl.fromTo("{Y}",{{scale:0.86,rotation:-25,opacity:0}},{{scale:1,rotation:0,opacity:1,duration:0.8,ease:"expo.out"}},{s0:.3f});',
        f'tl.fromTo("{Y} .yr-season",{{opacity:0}},{{opacity:0.85,duration:0.4,stagger:0.1}},{s0 + 0.2:.3f});',
        f'tl.fromTo("{Y} .yr-m",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.25,stagger:0.03,ease:"back.out(2)"}},{s0 + 0.15:.3f});',
        f'tl.set("#{sid}rd",{{rotation:{start:.2f}}},{s0:.3f});',
        f'tl.fromTo("#{sid}rd",{{opacity:0}},{{opacity:1,duration:0.3}},{t0 - 0.1:.3f});',
        f'tl.fromTo("#{sid}b",{{scale:0}},{{scale:1,duration:0.4,ease:"back.out(3)"}},{t0 - 0.1:.3f});',
        f'tl.fromTo("#{sid}bt",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.35,ease:"power3.out"}},{t0:.3f});',
        f'tl.fromTo("#{sid}pg",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{run:.3f},ease:"power1.inOut"}},{t0 + 0.2:.3f});',
        f'tl.to("#{sid}rd",{{rotation:{end:.2f},duration:{run:.3f},ease:"power1.inOut"}},{t0 + 0.2:.3f});',
        f'(function(){{const o={{v:0}};const el=document.getElementById("{sid}n");'
        f'tl.to(o,{{v:9,duration:{run:.3f},ease:"power1.inOut",onUpdate:()=>{{el.textContent=Math.floor(o.v+0.02)}}}},{t0 + 0.2:.3f});}})();',
        f'tl.fromTo("#{sid}c",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},{t0:.3f});',
        f'tl.fromTo("#{sid}e",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.45,ease:"back.out(3)"}},{t0 + 0.2 + run - 0.1:.3f});',
        f'tl.fromTo("#{sid}et",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:0.3,ease:"power4.in"}},{t0 + 0.2 + run:.3f});',
        f'tl.to("#{sid}c b",{{keyframes:{{scale:[1,1.25,1]}},color:"#BFE6FF",duration:0.45,ease:"power2.out"}},{t0 + 0.2 + run:.3f});',
        f'tl.fromTo("#{sid}sn i",{{y:-80,opacity:0}},{{y:()=>600+rnd()*700,x:()=>(rnd()-.5)*120,opacity:0.9,duration:{max(1.0, s0 + d - (t0 + run)):.3f},'
        f'stagger:0.06,ease:"none"}},{t0 + 0.2 + run:.3f});',
    ]
    return layers, js


# ---------- overlay: firelight on a photo (feast) ----------
def firelight(sid, s0, d, at, it):
    r = _rng(sid + "f")
    embers = "".join(f'<i style="left:{r.uniform(80, 1000):.0f}px;top:{r.uniform(1250, 1700):.0f}px;'
                     f'width:{r.uniform(4, 9):.1f}px;height:{r.uniform(4, 9):.1f}px"></i>' for _ in range(40))
    layers = [f'<div class="fire-glow" id="{sid}fg"></div>', f'<div class="fire-embers" id="{sid}fe">{embers}</div>']
    js = [f'tl.fromTo("#{sid}fg",{{opacity:0}},{{opacity:1,duration:0.6,ease:"power2.out"}},{s0:.3f});',
          f'tl.to("#{sid}fg",{{keyframes:{{opacity:[1,.78,.95,.82,1,.86,.97]}},duration:{max(1, d - 0.6):.3f},ease:"sine.inOut"}},{s0 + 0.6:.3f});',
          f'tl.fromTo("#{sid}fe i",{{y:0,opacity:0}},{{y:()=>-(500+rnd()*700),x:()=>(rnd()-.5)*160,opacity:1,duration:()=>1.6+rnd()*1.4,'
          f'stagger:{{each:{max(0.02, d / 50):.3f},repeat:0}},ease:"power1.out"}},{s0:.3f});',
          f'tl.to("#{sid}fe i",{{opacity:0,duration:0.5,stagger:{max(0.02, d / 50):.3f}}},{s0 + 1.4:.3f});']
    return layers, js


SCENES = {"solstice_plan": solstice_plan, "site_map": site_map, "bone_count": bone_count,
          "year_ring": year_ring, "firelight": firelight}
