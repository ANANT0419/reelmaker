"""Elevation-map "what if" reels (owner's reference, Dec 20: "Drain the sea around India 10 m at a time").

    python -m reelmaker.drain EPISODE.yaml [--fps 60] [--seconds N]

One continuous camera over real relief (NOAA ETOPO1, 1 arc-minute land + sea floor), no cuts. The sea level
drops on a live counter; the camera flies between places and tilts to an oblique view for the drama; our
overlays sit on top (counter, headline, labels, drawn lines, sentence captions). Voice and music come from
the usual narrate.py / score.py (work/<id>/timeline.json, mix.wav).

CPU only: each frame casts one ray per pixel onto the ground plane (pinhole camera), samples elevation and a
precomputed hillshade, colours land / newly exposed sea floor / water by the current sea level. 4 workers.
Sample config: PLAN below (Drain the sea around India). Facts and sources live in the episode's claims.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920
F = (W / 2) / math.tan(math.radians(20))           # focal length (40 deg horizontal field of view)
DATA = ROOT / "work" / "data" / "etopo1-india.npz"
ERDDAP = ("https://coastwatch.pfeg.noaa.gov/erddap/griddap/etopo180.nc?"
          "altitude%5B(-28):1:(40)%5D%5B(42):1:(118)%5D")

# ---------- the sample's plan: per shot, the camera view and the sea level ----------
# view = (lat, lon, width_km, tilt_deg); level = target sea level (m) reached on the word `at`.
PLAN = {
    "hook": {"view": (15.5, 80.5, 3300, 0), "level": -5, "at": "TIME",
             "labels": [("INDIA", 21.0, 78.5), ("SRI LANKA", 7.6, 80.7), ("ARABIAN SEA", 14.0, 65.5), ("BAY OF BENGAL", 15.0, 88.5)],
             "head": ("DRAIN THE SEA", "AROUND INDIA")},
    "palk": {"view": (9.4, 79.6, 360, 38), "level": -35, "at": "DRY",
             "labels": [("RAMESWARAM", 9.29, 79.31), ("SRI LANKA", 8.6, 80.3), ("PALK STRAIT", 10.0, 79.75)],
             "lines": [([(9.19, 79.42), (9.08, 79.62), (9.08, 79.75), (9.1, 79.88)], "WALK", "WALK")],
             "head": ("35 M DOWN", "WALK TO SRI LANKA"), "head_at": "WALK"},
    "mumbai": {"view": (19.2, 71.6, 520, 34), "level": -75, "at": "SEVENTYFIVE",
               "labels": [("MUMBAI", 19.08, 72.88), ("MUMBAI HIGH", 19.4, 71.33)],
               "lines": [([(19.08, 72.88), (19.4, 71.33)], "160 KM", "HUNDRED")],
               "pins": [(19.4, 71.33)], "head": ("OIL RIGS", "ON DRY GROUND"), "head_at": "DRY"},
    "iceage": {"view": (12.5, 79.5, 3000, 0), "level": -125, "at": "TWENTYFIVE",
               "labels": [("INDIA", 20.0, 78.0), ("SRI LANKA", 7.6, 80.7)],
               "head": ("21,000 YEARS AGO", "THE LAST ICE AGE"), "head_at": "ICE"},
    "ridge": {"view": (6.0, 73.2, 1500, 52), "level": -2000, "at": "KILOMETRES",
              "labels": [("LAKSHADWEEP", 10.6, 72.6), ("MALDIVES", 3.6, 73.4)],
              "head": ("UNDERWATER", "MOUNTAIN RANGE"), "head_at": "MOUNTAIN"},
    "ninety": {"view": (0.0, 89.0, 3300, 24), "level": -4000, "at": "KILOMETRES",
               "lines": [([(10.0, 89.6), (4.0, 89.5), (-2.0, 89.0), (-8.0, 88.5), (-13.5, 88.3)], "NINETYEAST RIDGE", "NINETYEAST")],
               "head": ("5,000 KM", "NINETYEAST RIDGE"), "head_at": "FIVE"},
    "trench": {"view": (-9.0, 105.5, 1100, 50), "level": -6500, "at": "SEVEN",
               "labels": [("JAVA", -7.3, 108.5), ("JAVA TRENCH", -10.6, 106.5)],
               "head": ("7,290 M", "DEEPEST POINT OF THE INDIAN OCEAN"), "head_at": "SITS"},
    "question": {"view": (8.0, 84.0, 4600, 0), "level": -6500, "at": None,
                 "head": ("WHICH WOULD YOU", "WALK TO FIRST?"), "head_at": "WHICH",
                 "labels": [("SRI LANKA", 7.6, 80.7), ("MALDIVES", 3.6, 73.4), ("JAVA TRENCH", -10.6, 106.5)]},
}
FLY = 1.3          # seconds to fly from one view to the next


def norm(w):
    import re
    return re.sub(r"[^A-Za-z0-9']", "", w).upper().replace("-", "")


# ---------- data ----------
def load_grid():
    if not DATA.exists():
        DATA.parent.mkdir(parents=True, exist_ok=True)
        nc = DATA.with_suffix(".nc")
        subprocess.run(["curl", "-s", "--max-time", "600", "-o", str(nc), ERDDAP], check=True)
        from scipy.io import netcdf_file
        f = netcdf_file(str(nc), "r", mmap=False)
        np.savez_compressed(DATA, z=f.variables["altitude"].data.astype(np.int16),
                            lat=f.variables["latitude"].data, lon=f.variables["longitude"].data)
    d = np.load(DATA)
    z = d["z"].astype(np.float32)
    lat, lon = d["lat"], d["lon"]
    # hillshade (sun from the north-west), 12x vertical exaggeration
    dy = 1852.0
    dx = 1852.0 * np.cos(np.radians(lat))[:, None]
    gy, gx = np.gradient(z * 12.0)
    gx = gx / dx; gy = gy / dy
    az, alt = math.radians(315), math.radians(40)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    return z, np.clip(shade, 0, 1).astype(np.float32), float(lat[0]), float(lon[0]), float(lat[1] - lat[0]), float(lon[1] - lon[0])


# ---------- camera ----------
def camera(view):
    lat0, lon0, width, tilt = view
    t = math.radians(tilt)
    hgt = (width / 2) / math.tan(math.radians(20))
    C = np.array([0.0, -hgt * math.sin(t), hgt * math.cos(t)])
    Fw = np.array([0.0, math.sin(t), -math.cos(t)])
    R = np.array([1.0, 0.0, 0.0])
    U = np.array([0.0, math.cos(t), math.sin(t)])
    return lat0, lon0, C, Fw, R, U


def to_screen(view, lat, lon):
    lat0, lon0, C, Fw, R, U = camera(view)
    P = np.array([(lon - lon0) * 111.32 * math.cos(math.radians(lat0)), (lat - lat0) * 111.2, 0.0]) - C
    zc = P @ Fw
    if zc <= 1e-6:
        return None
    return W / 2 + F * (P @ R) / zc, H / 2 - F * (P @ U) / zc


def stops(xs):
    return np.array([s[0] for s in xs], np.float32), np.array([s[1] for s in xs], np.float32)


def hexs(*cs):
    return [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in cs]


LAND = [(0, "#4f7f3a"), (300, "#6f8f45"), (900, "#9a9a5e"), (2000, "#a5835a"), (4000, "#8f735a"), (6000, "#f0f0f0")]
FLOOR = [(0, "#ead9ab"), (-150, "#dcc596"), (-1500, "#c6a879"), (-4000, "#a88b66"), (-7500, "#8a7158")]
WATER = [(0, "#8fe6ec"), (12, "#45c6da"), (60, "#2397c6"), (250, "#1565a6"), (1200, "#0d3f7e"), (5000, "#07224f")]


def ramp(v, table):
    xs = np.array([t[0] for t in table], np.float32)
    cols = np.array(hexs(*[t[1] for t in table]), np.float32)
    order = np.argsort(xs)
    xs, cols = xs[order], cols[order]
    return np.stack([np.interp(v, xs, cols[:, k]) for k in range(3)], -1)


G = {}


def init_worker():
    G["z"], G["shade"], G["lat0"], G["lon0"], G["dlat"], G["dlon"] = load_grid()
    v, u = np.mgrid[0:H, 0:W].astype(np.float32)
    G["u"], G["v"] = u - W / 2 + 0.5, H / 2 - v - 0.5


def render_map(view, level):
    from scipy.ndimage import map_coordinates
    lat0, lon0, C, Fw, R, U = camera(view)
    d = Fw[None, None, :] * F + R[None, None, :] * G["u"][..., None] + U[None, None, :] * G["v"][..., None]
    dz = d[..., 2]
    hit = dz < -1e-6
    tt = np.where(hit, -C[2] / np.where(hit, dz, -1), 0)
    gx = C[0] + tt * d[..., 0]
    gy = C[1] + tt * d[..., 1]
    lat = lat0 + gy / 111.2
    lon = lon0 + gx / (111.32 * math.cos(math.radians(lat0)))
    row = (lat - G["lat0"]) / G["dlat"]
    col = (lon - G["lon0"]) / G["dlon"]
    z = map_coordinates(G["z"], [row, col], order=1, mode="nearest")
    sh = map_coordinates(G["shade"], [row, col], order=1, mode="nearest")
    land = z > 0
    water = z <= level
    exposed = ~land & ~water
    img = np.zeros((H, W, 3), np.float32)
    img[land] = ramp(z[land], LAND) * (0.45 + 0.75 * sh[land, None])
    img[exposed] = ramp(z[exposed], FLOOR) * (0.5 + 0.7 * sh[exposed, None])
    depth = level - z[water]
    wc = ramp(depth, WATER) * (0.82 + 0.3 * sh[water, None])
    foam = np.clip(1 - depth / 4, 0, 1)[:, None] * 0.35
    img[water] = wc * (1 - foam) + 255 * foam
    # haze towards the horizon, sky above it
    dist = np.hypot(gx - C[0], gy - C[1])
    near = view[2] * 0.9
    fog = np.clip((dist - near) / (near * 3.5), 0, 0.75)[..., None]
    sky_col = np.array([205, 228, 245], np.float32)
    img = img * (1 - fog) + sky_col * fog
    if not hit.all():
        tsky = np.clip((G["v"] - 0) / (H / 2), 0, 1)[..., None]
        sky = np.array([120, 175, 230], np.float32) * tsky + np.array([215, 236, 250], np.float32) * (1 - tsky)
        img[~hit] = sky[~hit]
    # vignette
    yy, xx = np.ogrid[0:H, 0:W]
    vig = 1 - 0.35 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    img *= np.clip(vig, 0.55, 1)[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


# ---------- timing ----------
def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def word_time(words, key, default):
    if not key:
        return default
    k = norm(key)
    for w in words:
        if norm(w["w"]) == k:
            return w["s"]
    return default


def build_track(tl):
    """Per shot: start/end, view, level ramp and overlay timings."""
    shots = []
    prev_view, prev_level = None, 0.0
    for s in tl["shots"]:
        p = PLAN[s["id"]]
        t_at = word_time(s["words"], p.get("at"), s["end"] - 0.3)
        shots.append({**p, "id": s["id"], "s0": s["start"], "s1": s["end"], "words": s["words"],
                      "t_level": t_at, "from_level": prev_level, "from_view": prev_view or p["view"],
                      "t_head": word_time(s["words"], p.get("head_at"), s["start"] + 0.4)})
        prev_view, prev_level = p["view"], p["level"]
    return shots


def state_at(shots, t):
    sh = next((s for s in shots if s["s0"] <= t < s["s1"]), shots[-1])
    # camera: fly from the previous view, then a slow push
    k = ease((t - sh["s0"]) / FLY) if sh["from_view"] is not sh["view"] else 1.0
    a, b = sh["from_view"], sh["view"]
    lat = a[0] + (b[0] - a[0]) * k
    lon = a[1] + (b[1] - a[1]) * k
    # log-space width, lifted mid-flight so the move reads as a flight
    wdt = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * k) * (1 + 0.55 * math.sin(math.pi * k) * (a != b))
    tilt = a[3] + (b[3] - a[3]) * k
    push = 1 - 0.06 * ease((t - sh["s0"] - FLY) / max(0.5, sh["s1"] - sh["s0"] - FLY))
    view = (lat, lon, wdt * push, tilt)
    # sea level: from the previous level to the target, reached on the target word
    t0 = sh["s0"] + (FLY * 0.6 if sh["from_view"] is not sh["view"] else 0.4)
    x = (t - t0) / max(0.4, sh["t_level"] - t0)
    lv = sh["from_level"] + (sh["level"] - sh["from_level"]) * ease(x) if sh["level"] != sh["from_level"] else sh["level"]
    return sh, view, lv


# ---------- overlays ----------
FONTS = ROOT / "assets" / "fonts"


def font(name, size, var=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if var:
        try:
            f.set_variation_by_name(var)
        except Exception:
            pass
    return f


def text_c(d, xy, txt, fnt, fill, stroke=6, anchor="mm"):
    d.text(xy, txt, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def sentence_pages(words):
    from reelmaker.compose import sentence_pages as sp
    return sp(words)


def overlay(img, shots, sh, view, level, t, pages):
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    fc = font("BebasNeue-Regular.ttf", 96)
    fk = font("Montserrat-VF.ttf", 34, "ExtraBold")
    fl = font("Montserrat-VF.ttf", 36, "ExtraBold")
    fcap = font("Montserrat-VF.ttf", 58, "Bold")
    # counter (always on)
    lvl = int(round(level))
    txt = f"SEA LEVEL {'-' if lvl < 0 else ''}{abs(lvl):,} M"
    text_c(d, (W / 2, 150), txt, fc, (255, 255, 255), 7)
    # headline: pops on its word
    if sh.get("head") and t >= sh["t_head"]:
        k = ease((t - sh["t_head"]) / 0.35)
        big = font("BebasNeue-Regular.ttf", int(118 * (0.7 + 0.3 * k)) if len(sh["head"][0]) < 18 else int(92 * (0.7 + 0.3 * k)))
        text_c(d, (W / 2, 268), sh["head"][0], big, (255, 210, 63), 8)
        small = font("Montserrat-VF.ttf", 40 if len(sh["head"][1]) < 24 else 32, "ExtraBold")
        text_c(d, (W / 2, 352), sh["head"][1], small, (255, 255, 255), 5)
    # labels (fade in at shot start + fly), pins, lines (draw on)
    la = ease((t - sh["s0"] - FLY * 0.8) / 0.4)
    if la > 0:
        for name, lat, lon in sh.get("labels", []):
            p = to_screen(view, lat, lon)
            if p and 60 < p[0] < W - 60 and 420 < p[1] < 1320:
                g = int(255 * la)
                text_c(d, (p[0], p[1] - (44 if sh.get("pins") else 0)), name, fl, (g, g, g), 5)
        for lat, lon in sh.get("pins", []):
            p = to_screen(view, lat, lon)
            if p:
                r = 16
                d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 59, 141), outline=(255, 255, 255), width=5)
    for pts, label, at_w in sh.get("lines", []):
        ta = word_time(sh["words"], at_w, sh["s0"] + FLY + 0.2) - 0.1
        k = ease((t - ta) / 0.9)
        if k <= 0:
            continue
        sp = [to_screen(view, a, b) for a, b in pts]
        sp = [p for p in sp if p]
        if len(sp) < 2:
            continue
        seg = [math.dist(sp[i], sp[i + 1]) for i in range(len(sp) - 1)]
        tot, acc, draw = sum(seg), 0.0, [sp[0]]
        for i, L in enumerate(seg):
            if acc + L <= tot * k:
                draw.append(sp[i + 1]); acc += L
            else:
                f = (tot * k - acc) / L
                draw.append((sp[i][0] + (sp[i + 1][0] - sp[i][0]) * f, sp[i][1] + (sp[i + 1][1] - sp[i][1]) * f)); break
        d.line(draw, fill=(0, 0, 0), width=17, joint="curve")
        d.line(draw, fill=(255, 59, 141), width=11, joint="curve")
        if k > 0.95 and label and label not in ("WALK", "NINETYEAST RIDGE"):
            m = sp[len(sp) // 2] if len(sp) > 2 else ((sp[0][0] + sp[-1][0]) / 2, (sp[0][1] + sp[-1][1]) / 2 + 70)
            text_c(d, m, label, font("BebasNeue-Regular.ttf", 84), (255, 255, 255), 7)
    # caption: one sentence
    for ps, pe, txt in pages:
        if ps <= t < pe:
            lines, cur = [], ""
            for w in txt.split():
                if d.textlength((cur + " " + w).strip(), font=fcap) > 900:
                    lines.append(cur); cur = w
                else:
                    cur = (cur + " " + w).strip()
            lines.append(cur)
            for i, ln in enumerate(lines):
                text_c(d, (W / 2, 1450 + i * 72), ln, fcap, (255, 255, 255), 6)
            break
    # source line
    d.text((W - 40, H - 60), "Relief: NOAA ETOPO1", font=font("Montserrat-VF.ttf", 24, "SemiBold"), fill=(230, 230, 230),
           anchor="rm", stroke_width=3, stroke_fill=(0, 0, 0))
    return np.asarray(im)


def frame(args):
    i, fps, shots, pages = args
    t = i / fps
    sh, view, level = state_at(shots, t)
    return overlay(render_map(view, level), shots, sh, view, level, t, pages).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", type=Path)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--seconds", type=float)
    ap.add_argument("--still", type=float, nargs="*", help="write PNG stills at these times instead of a video")
    a = ap.parse_args()
    ep = yaml.safe_load(a.episode.read_text())
    work = ROOT / "work" / ep["id"]
    tl = json.loads((work / "timeline.json").read_text())
    shots = build_track(tl)
    pages = []
    for s in tl["shots"]:
        for pg in sentence_pages(s["words"]):
            pages.append((pg[0]["s"] - 0.08, pg[-1]["e"] + 0.25, " ".join(w["w"] for w in pg).replace(" -", "-")))
    pages = [(ps, min(pe, pages[k + 1][0] - 0.05) if k + 1 < len(pages) else pe, tx) for k, (ps, pe, tx) in enumerate(pages)]
    out = ROOT / "out" / f"{ep['id']}-{ep['slug']}"
    out.mkdir(parents=True, exist_ok=True)
    if a.still is not None:
        init_worker()
        for t in a.still:
            Image.frombytes("RGB", (W, H), frame((int(t * a.fps), a.fps, shots, pages))).save(out / f"still-{t:05.2f}.png")
        print("stills:", out)
        return
    total = a.seconds or tl["total"]
    n = int(total * a.fps)
    silent = out / "video_silent.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                           "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    with Pool(4, initializer=init_worker) as pool:
        for k, buf in enumerate(pool.imap(frame, [(i, a.fps, shots, pages) for i in range(n)], chunksize=4)):
            ff.stdin.write(buf)
            if k % (a.fps * 5) == 0:
                print(f"  {k / a.fps:5.1f}s / {total:.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    final = out / "final.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(work / "mix.wav"), "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(final)], check=True)
    print("final:", final)


if __name__ == "__main__":
    main()
