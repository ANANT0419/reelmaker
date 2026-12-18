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

COIN = '<circle r="26"/><circle r="18" fill="none" stroke="#7a5a12" stroke-width="3"/><path d="M-6,-10 L6,-10 M-8,0 L8,0 M-6,10 L6,10" stroke="#7a5a12" stroke-width="4"/>'
PERSON = '<circle cx="0" cy="-16" r="11"/><path d="M-16,26 C-16,2 -10,-4 0,-4 C10,-4 16,2 16,26 Z"/>'
LAMP = ('<path d="M-30,4 C-30,20 30,20 30,4 Z"/><path d="M0,-26 C10,-12 8,-4 0,0 C-8,-4 -10,-12 0,-26 Z" fill="#FFB03A" '
        'stroke="#FFE08A" stroke-width="2" style="filter:drop-shadow(0 0 8px #FF9A1F)"/>')
BRICK = '<rect x="-30" y="-12" width="60" height="24" rx="3"/><path d="M-30,0 L30,0 M0,-12 L0,0 M-15,0 L-15,12 M15,0 L15,12" stroke="#5c3a24" stroke-width="2"/>'
POT = '<path d="M-14,-24 L14,-24 L12,-16 C26,-8 26,18 12,24 L-12,24 C-26,18 -26,-8 -12,-16 Z"/>'
RAT = ('<path d="M-30,8 C-36,-10 -14,-20 6,-18 C18,-17 28,-10 34,-2 L44,2 C46,4 44,8 40,8 L30,10 C22,16 -18,18 -30,8 Z"/>'
       '<circle cx="18" cy="-14" r="7"/><circle cx="34" cy="-2" r="2.4" fill="#111"/>'
       '<path d="M-30,6 C-46,4 -52,-8 -44,-16" fill="none" stroke="#3a2e27" stroke-width="3.5" stroke-linecap="round"/>')
ICONS = {"bone": (BONE, "#F3E9D2", "-46 -24 92 48"), "rat": (RAT, "#B49C88", "-54 -26 102 46"), "coin": (COIN, "#F2C14E", "-30 -30 60 60"),
         "person": (PERSON, "#E9E4DA", "-22 -30 44 60"), "lamp": (LAMP, "#C9864A", "-34 -30 68 52"),
         "brick": (BRICK, "#B8643A", "-32 -14 64 28"), "pot": (POT, "#C27A4A", "-28 -28 56 56")}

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


# ---------- 2. Site map: any place, from coordinates ----------
AVON = [(51.214, -1.781), (51.204, -1.7795), (51.196, -1.7805), (51.189, -1.7835), (51.182, -1.7815),
        (51.176, -1.7765), (51.1715, -1.7815), (51.1685, -1.7895), (51.163, -1.7905), (51.152, -1.787)]
AVENUE = [(51.1789, -1.8262), (51.1818, -1.8222), (51.1834, -1.8196), (51.1832, -1.8120), (51.1822, -1.8040),
          (51.1790, -1.7975), (51.1745, -1.7925), (51.1712, -1.7885)]
STONEHENGE_MAP = {
    "pins": [{"name": "STONEHENGE", "lat": 51.1789, "lon": -1.8262, "color": "#8FE3FF", "ring": 22},
             {"name": "DURRINGTON WALLS", "lat": 51.1925, "lon": -1.7867, "color": "#FFD23F", "ring": 50},
             {"name": "WOODHENGE", "lat": 51.1895, "lon": -1.7856, "small": True, "ring": 12}],
    "lines": [{"kind": "river", "label": "RIVER AVON", "pts": AVON},
              {"kind": "route", "label": "THE AVENUE", "pts": AVENUE}],
}
COLORS = ["#8FE3FF", "#FFD23F", "#FF8A1F", "#6EE7A8", "#FF9DB4"]


def _km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def _projector(points, box=(190, 560, 890, 1180)):
    """Fit lat/lon points into a screen box (equirectangular, fine at city/region scale).
    Returns (f(lat, lon) -> (x, y), pixels per km)."""
    lats = [p[0] for p in points]; lons = [p[1] for p in points]
    latc = (max(lats) + min(lats)) / 2; lonc = (max(lons) + min(lons)) / 2
    kx, ky = 111.32 * math.cos(math.radians(latc)), 111.2        # km per degree
    wkm = max(0.3, (max(lons) - min(lons)) * kx); hkm = max(0.3, (max(lats) - min(lats)) * ky)
    x0, y0, x1, y1 = box
    ppk = min((x1 - x0) / wkm, (y1 - y0) / hkm)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return (lambda lat, lon: (cx + (lon - lonc) * kx * ppk, cy - (lat - latc) * ky * ppk)), ppk


def _curve(xy):
    d = f"M{xy[0][0]:.0f} {xy[0][1]:.0f}"
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
        d += f" Q{x0:.0f} {y0:.0f} {(x0 + x1) / 2:.0f} {(y0 + y1) / 2:.0f}"
    return d + f" L{xy[-1][0]:.0f} {xy[-1][1]:.0f}"


def site_map(sid, s0, d, at, it):
    """A drawn map of any site. Keys: pins: [{name, lat, lon, color?, ring? (px), small?, at?}],
    lines: [{kind: river|route|road|wall, label?, pts: [[lat, lon], ...]}], distance: "≈ 3 KM"
    (auto from the first two pins), place_at: WORD (second pin), style: land|desert|night.
    Coordinates must come from a source (Wikipedia's infobox is fine)."""
    cfg = STONEHENGE_MAP if not it.get("pins") else it
    pins = cfg["pins"]; lines = cfg.get("lines", [])
    pp = [(p["lat"], p["lon"]) for p in pins]
    la0, la1 = min(q[0] for q in pp), max(q[0] for q in pp)
    lo0, lo1 = min(q[1] for q in pp), max(q[1] for q in pp)
    mla, mlo = max(0.3 * (la1 - la0), 0.004), max(0.3 * (lo1 - lo0), 0.006)     # fit the pins; lines only nearby
    near = [tuple(q) for l in lines for q in l["pts"]
            if la0 - mla <= q[0] <= la1 + mla and lo0 - mlo <= q[1] <= lo1 + mlo]
    P, ppk = _projector(pp + near)
    r = _rng(sid)
    contours = "".join(
        f'<ellipse class="cont" cx="{r.uniform(80, 1000):.0f}" cy="{r.uniform(450, 1350):.0f}" '
        f'rx="{r.uniform(90, 260):.0f}" ry="{r.uniform(50, 160):.0f}" transform="rotate({r.uniform(-40, 40):.0f})"/>'
        for _ in range(16))
    svg = [f'<g class="terrain">{contours}</g>']
    lab = []
    for k, l in enumerate(lines):
        xy = [P(*q) for q in l["pts"]]
        cls = {"river": "river", "route": "avenue", "road": "avenue", "wall": "avenue"}.get(l.get("kind", "route"), "avenue")
        if cls == "river":
            svg.append(f'<path class="dr river" pathLength="1" d="{_curve(xy)}"/>')
            svg.append(f'<path class="dr river core" pathLength="1" d="{_curve(xy)}"/>')
        else:
            svg.append(f'<path class="dr avenue" pathLength="1" d="{_curve(xy)}"/>')
        if l.get("label"):
            mx, my = xy[len(xy) * 2 // 3]
            lx = mx - 250 if mx > 700 else mx + 20
            lab.append(f'<div class="scn-small" id="{sid}s{k}" style="left:{max(40, min(820, lx)):.0f}px;top:{my - 46:.0f}px">{html.escape(l["label"])}</div>')
    pin_html = []
    for k, p in enumerate(pins):
        x, y = P(p["lat"], p["lon"])
        c = p.get("color", COLORS[k % len(COLORS)])
        if p.get("ring"):
            svg.append(f'<circle class="henge h{k}" cx="{x:.0f}" cy="{y:.0f}" r="{p["ring"]}" style="stroke:{c};fill:{c}22"/>')
        if p.get("small"):
            lab.append(f'<div class="scn-small" id="{sid}q{k}" style="left:{x + 18:.0f}px;top:{y + 6:.0f}px">{html.escape(p["name"])}</div>')
        else:
            pin_html.append(f'<div class="scn-pin{" r" if x > 640 else (" l" if x < 440 else "")}" id="{sid}p{k}" style="left:{x:.0f}px;top:{y:.0f}px;--c:{c}"><i></i>'
                            f'<span>{html.escape(p["name"])}</span></div>')
    big = [p for p in pins if not p.get("small")]
    km_html = ""
    if len(big) >= 2:
        (x0, y0), (x1, y1) = P(big[0]["lat"], big[0]["lon"]), P(big[1]["lat"], big[1]["lon"])
        dist = it.get("distance") or _fmt_km(_km((big[0]["lat"], big[0]["lon"]), (big[1]["lat"], big[1]["lon"])))
        svg.append(f'<path class="dr dist" pathLength="1" d="M{x0:.0f} {y0:.0f} Q{(x0 + x1) / 2 - 40:.0f} {(y0 + y1) / 2 - 120:.0f} {x1:.0f} {y1:.0f}"/>')
        mx, my = (x0 + x1) / 2 - 20, (y0 + y1) / 2 - 110
        km_html = f'<div class="scn-km" id="{sid}km" style="left:{max(40, mx - 60):.0f}px;top:{my - 50:.0f}px">{html.escape(dist)}</div>'
    bar_km = _nice(220 / ppk)
    layers = [_bg(it.get("style", "land")),
              f'<div class="scn-map" id="{sid}mp"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(svg)}</svg>'
              f'{"".join(pin_html)}{"".join(lab)}{km_html}</div>',
              f'<div class="scn-scale" style="left:80px;top:1270px"><i style="width:{bar_km * ppk:.0f}px"></i><span>{_fmt_bar(bar_km)}</span></div>',
              f'<div class="scn-compass" style="left:80px;top:440px"><i></i><span>N</span></div>',
              f'<div class="scn-note" style="top:1300px;left:auto;right:80px">SCHEMATIC MAP</div>']
    M = f"#{sid}mp"
    t_pin2 = at(it.get("place_at", ""), s0 + d * 0.35) - 0.2
    js = [
        f'tl.fromTo("{M}",{{scale:1.35,x:120,y:-60}},{{scale:1,x:0,y:0,duration:{max(1.4, d * 0.55):.3f},ease:"power3.inOut"}},{s0:.3f});',
        f'tl.fromTo("{M}",{{rotation:0}},{{rotation:-2,duration:{d:.3f},ease:"none"}},{s0:.3f});',
        f'tl.fromTo("{M} .terrain",{{opacity:0}},{{opacity:1,duration:0.6}},{s0:.3f});',
        f'tl.fromTo("{M} .river",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:1.2,ease:"power2.inOut"}},{s0 + 0.1:.3f});',
        f'tl.fromTo("{M} .avenue",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:1.0,stagger:0.2,ease:"power2.out"}},{s0 + 0.6:.3f});',
        f'tl.fromTo("{M} .scn-small",{{opacity:0}},{{opacity:1,duration:0.4,stagger:0.2}},{s0 + 0.9:.3f});',
    ]
    for k, p in enumerate(pins):
        tk = at(p["at"], s0) - 0.2 if p.get("at") else (s0 + 0.3 if k == 0 else t_pin2 + 0.15 * (k - 1))
        if not p.get("small"):
            js.append(f'tl.fromTo("#{sid}p{k}",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:0.45,ease:"bounce.out"}},{tk:.3f});')
        if p.get("ring"):
            js.append(f'tl.fromTo("{M} .h{k}",{{opacity:0,scale:0,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},{tk + 0.05:.3f});')
    if km_html:
        js += [f'tl.fromTo("{M} .dist",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.7,ease:"power2.inOut"}},{t_pin2 - 0.4:.3f});',
               f'tl.fromTo("#{sid}km",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.3,ease:"power4.in"}},{t_pin2 + 0.3:.3f});']
    if len(big) >= 2:
        js.append(f'tl.fromTo("#{sid}p1 i",{{boxShadow:"0 0 0 0 rgba(255,210,63,.8)"}},{{boxShadow:"0 0 0 40px rgba(255,210,63,0)",duration:1.0,repeat:1,ease:"power2.out"}},{t_pin2 + 0.4:.3f});')
    return layers, js


def _nice(x):
    for v in (0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000):
        if v >= x * 0.7:
            return v
    return 1000


def _fmt_bar(km):
    return f"{int(km * 1000)} M" if km < 1 else f"{km:g} KM"


def _fmt_km(km):
    if km < 1:
        return f"≈ {int(round(km * 1000, -1))} M"
    return f"≈ {km:.0f} KM" if km >= 10 or abs(km - round(km)) < 0.25 else f"≈ {km:.1f} KM"


# ---------- 3. Bones: a field of bone icons that fills up, then turns pig-pink ----------
def _ink(hex_col):
    """Dark text on light highlight colours, white on dark ones."""
    h = hex_col.lstrip("#")
    if len(h) != 6:
        return "#fff"
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#111" if 0.299 * r + 0.587 * g + 0.114 * b > 170 else "#fff"


def count_field(sid, s0, d, at, it):
    """"How many": hundreds of icons pour in over a (dimmed) photo while a counter runs to the
    narrated amount; on `highlight_at` a share of them recolours and a stamp lands.
    Keys: icon: bone|coin|person|lamp|brick|pot, count, plus ("+" or ""), label,
    highlight_at, highlight_label, highlight_color, share (0-1). Only numbers from the claim ledger."""
    return bone_count(sid, s0, d, at, it)


def bone_count(sid, s0, d, at, it):
    """Overlay for the (illustrative) bones photo: hundreds of bones drop in, a counter runs to
    the narrated amount, then most of them turn pink on "pigs". (count_field is the general form.)"""
    shape, fill, vb = ICONS[it.get("icon", "bone")]
    share = float(it.get("share", 0.8))
    hcol = it.get("highlight_color", "#FF9DB4")
    r = _rng(sid)
    cols, rows = 11, 10
    icons = []
    for k in range(cols * rows):
        c, rw = k % cols, k // cols
        x = 70 + c * 86 + r.uniform(-14, 14) + (43 if rw % 2 else 0)
        y = 660 + rw * 58 + r.uniform(-10, 10)
        if x > 1020:
            continue
        pig = r.random() < share
        icons.append(f'<svg class="bn{" pg" if pig else ""}" style="left:{x - 40:.0f}px;top:{y - 20:.0f}px" '
                     f'viewBox="{vb}"><g transform="rotate({r.uniform(-50, 50) if it.get("icon", "bone") == "bone" else r.uniform(-12, 12):.0f})" '
                     f'style="fill:{fill}">{shape}</g></svg>')
    if share > 0 and not any(' pg"' in ic for ic in icons):     # a tiny share still shows one
        k = r.randrange(len(icons))
        icons[k] = icons[k].replace('class="bn"', 'class="bn pg"', 1)
    order = list(range(len(icons)))
    r.shuffle(order)
    label = it.get("label", "BONES")
    total = int(it.get("count", 10000))
    plus = it.get("plus", "+")
    layers = ['<div class="scn-dim"></div>',
              f'<div class="scn-bones" id="{sid}bf">{"".join(icons)}</div>',
              f'<div class="scn-count" id="{sid}ct"><b id="{sid}n">0</b><em id="{sid}pl">{html.escape(plus)}</em>'
              f'<span>{html.escape(label)}</span></div>',
              (f'<div class="scn-pill" id="{sid}pig" style="background:{hcol};color:{_ink(hcol)}">{html.escape(it.get("highlight_label", it.get("pig_label", "MOSTLY PIG")))}</div>'
               if it.get("highlight_at", it.get("pig_at", "PIGS" if it.get("icon", "bone") == "bone" else None)) else "")]
    hl = it.get("highlight_at", it.get("pig_at", "PIGS" if it.get("icon", "bone") == "bone" else None))
    t_pig = at(hl, s0 + d * 0.6) - 0.1 if hl else s0 + d + 5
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
        f'tl.to("{B} .pg g",{{fill:"{hcol}",duration:0.3,stagger:{{each:0.006,from:"random"}},ease:"power1.out"}},{t_pig:.3f});',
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
    """A span inside the year on a 12-month dial. Keys: from_month / to_month (months from 1 Jan,
    e.g. 2.66 = 21 March, 11.66 = 21 December), from_label/from_sub, to_label/to_sub,
    unit (MONTHS), count (default: the span in whole months), icon: pig|lamp|dot,
    born_at / end_at (words). Defaults: spring equinox -> winter solstice, a pig."""
    cx, cy, R = 540, 840, 300
    fm, tm_ = float(it.get("from_month", 2 + 20 / 31)), float(it.get("to_month", 11 + 20 / 31))
    if tm_ <= fm:
        tm_ += 12
    start, end = 30 * fm, 30 * tm_
    count = int(it.get("count", round(tm_ - fm)))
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
              f'<div class="yr-tag" id="{sid}bt" style="left:340px;top:{cy - 255}px;width:400px;text-align:center">'
              f'{html.escape(it.get("from_label", "BORN"))}<small>{html.escape(it.get("from_sub", "SPRING"))}</small></div>',
              f'<div class="yr-dot end" id="{sid}e" style="left:{ex - 22:.0f}px;top:{ey - 22:.0f}px"></div>',
              f'<div class="yr-tag cold" id="{sid}et" style="left:340px;top:{cy + 120}px;width:400px;text-align:center">'
              f'{html.escape(it.get("to_label", "MIDWINTER"))}<small>{html.escape(it.get("to_sub", "WINTER SOLSTICE"))}</small></div>',
              f'<div class="yr-rider" id="{sid}rd" style="transform-origin:{cx}px {cy}px"><svg class="yr-pig" '
              f'style="left:{cx - 46:.0f}px;top:{cy - R - 33:.0f}px" viewBox="{"-70 -50 140 100" if it.get("icon", "pig") == "pig" else "-34 -30 68 52"}">'
              f'{PIG if it.get("icon", "pig") == "pig" else (LAMP if it.get("icon") == "lamp" else "<circle r=\"16\" fill=\"#FFD23F\"/>")}</svg></div></div>',
              f'<div class="yr-centre" id="{sid}c"><b id="{sid}n">0</b><span>{html.escape(it.get("unit", "MONTHS"))}</span></div>',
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
        f'tl.to(o,{{v:{count},duration:{run:.3f},ease:"power1.inOut",onUpdate:()=>{{el.textContent=Math.floor(o.v+0.02)}}}},{t0 + 0.2:.3f});}})();',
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


SCENES = {"solstice_plan": solstice_plan, "site_map": site_map, "bone_count": bone_count, "count_field": count_field,
          "year_ring": year_ring, "firelight": firelight}
