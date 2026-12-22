"""Elevation-map "what if" reels (owner's reference, Dec 20: "Drain the sea around India 10 m at a time").

    python -m reelmaker.drain EPISODE.yaml [--fps 60] [--seconds N]

One continuous camera over real relief (NOAA ETOPO1, 1 arc-minute land + sea floor), no cuts. The sea level
drops on a live counter; the camera flies between places and tilts to an oblique view for the drama; our
overlays sit on top (counter, headline, labels, drawn lines, sentence captions). Voice and music come from
the usual narrate.py / score.py (work/<id>/timeline.json, mix.wav).

CPU only: each frame casts one ray per pixel (pinhole camera); flat views hit the ground plane, tilted views
ray-march the exaggerated heightfield (true 3D). Land is NASA Blue Marble imagery re-lit by a hillshade; newly
exposed sea floor and water are coloured by the current sea level. Close-up boxes add ETOPO 2022 15" relief,
360 px/deg imagery and an imagery-derived coastline. Icons: plug + whirlpool, oil rig, walkers. 4 workers.
Config: the episode's `map:` block (format: map). Facts and sources live in the episode's claims.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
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
DATA_DIR = ROOT / "work" / "data"
ETOPO1 = ("https://coastwatch.pfeg.noaa.gov/erddap/griddap/etopo180.nc?"
          "altitude%5B({s}):1:({n})%5D%5B({w}):1:({e})%5D")
ETOPO22 = ("https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.nc?"
           "z%5B({s}):1:({n})%5D%5B({w}):1:({e})%5D")
MIRRORS = ("coastwatch.pfeg.noaa.gov", "erddap.marine.ie", "upwell.pfeg.noaa.gov")   # same ETOPO1 data
GIBS = ("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1"
        "&LAYERS=BlueMarble_NextGeneration&SRS=EPSG:4326&BBOX={w},{s},{e},{n}&WIDTH={W}&HEIGHT={H}&FORMAT=image/jpeg")

# The episode's `map:` block (see docs/19-editing.md, "Map reels"): data box, close-up boxes, counter text and,
# per shot, view [lat, lon, width_km, tilt_deg, relief], sea level `level` reached on the word `at`, labels,
# lines, head/head_at and icons (plug, rig, walkers). relief = vertical exaggeration of true-3D terrain (0 = flat).
CFG = {}


def key(box):
    return "_".join(f"{v:g}" for v in box)


def configure(ep):
    m = ep["map"]
    CFG["box"] = tuple(m["box"])
    CFG["closeups"] = {k: tuple(v) for k, v in (m.get("closeups") or {}).items()}
    CFG["counter"] = m.get("counter", "SEA LEVEL {v} M")   # null / false = no counter (journey reels)
    CFG["counter_plain"] = m.get("counter_plain", False)   # true: no thousands comma (years)
    CFG["id"] = ep["id"]
    shots = {}
    for sid, sp in m["shots"].items():
        sp = dict(sp)
        sp["view"] = tuple(sp["view"])
        for k in ("plug", "rig"):
            if sp.get(k):
                sp[k] = tuple(sp[k])
        shots[sid] = sp
    CFG["shots"] = shots


def fetch(url, timeout=600):
    for i in range(2):
        r = subprocess.run(["curl", "-s", "--fail", "--max-time", str(timeout), url], capture_output=True)
        if r.returncode == 0 and len(r.stdout) > 1000:
            return r.stdout
    return None


def ensure_data():
    """Download what the episode's map needs into work/data/ (cached; public-domain NOAA relief, NASA imagery).
    Close-up layers are optional: if a server is down the map falls back to the base data."""
    import io
    from scipy.io import netcdf_file
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    s, n, w, e = CFG["box"]

    def relief(path, url, var):
        if path.exists():
            return True
        raw = None
        for host in MIRRORS:                          # coastwatch, then its twin (either can be down for hours)
            raw = fetch(url.replace("coastwatch.pfeg.noaa.gov", host).format(s=bs, n=bn, w=bw, e=be), 900)
            if raw is not None:
                break
        if raw is None:
            print("  (no data from", url.split("/griddap/")[1].split(".nc")[0], "- skipped)", flush=True)
            return False
        nc = path.with_suffix(".nc"); nc.write_bytes(raw)
        f = netcdf_file(str(nc), "r", mmap=False)
        np.savez_compressed(path, z=f.variables[var].data.astype(np.int16),
                            lat=f.variables["latitude"].data, lon=f.variables["longitude"].data)
        nc.unlink()
        return True

    def imagery(path, box, ppd, tile):
        if path.exists():
            return
        s_, n_, w_, e_ = box
        Wt, Ht = int((e_ - w_) * ppd), int((n_ - s_) * ppd)
        img = np.zeros((Ht, Wt, 3), np.uint8)
        xs = np.linspace(0, Wt, tile + 1).astype(int); ys = np.linspace(0, Ht, tile + 1).astype(int)
        for i in range(tile):
            for j in range(tile):
                x0, x1, y0, y1 = xs[j], xs[j + 1], ys[i], ys[i + 1]
                raw = fetch(GIBS.format(w=w_ + x0 / ppd, e=w_ + x1 / ppd, n=n_ - y0 / ppd, s=n_ - y1 / ppd,
                                        W=x1 - x0, H=y1 - y0), 300)
                if raw is None:
                    print("  (imagery unavailable - colour ramps instead)", flush=True)
                    return
                img[y0:y1, x0:x1] = np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"))
        np.save(path, img)   # row 0 = north

    for sp in CFG["shots"].values():                  # video clips (e.g. NASA footage, public domain)
        c = sp.get("clip")
        if c and c.get("url"):
            dst = clip_path(c)
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                raw = fetch(c["url"], 600)
                if raw is None:
                    raise SystemExit(f"clip unavailable: {c['url']}")
                dst.write_bytes(raw)
    bs, bn, bw, be = s, n, w, e
    if not relief(DATA_DIR / f"etopo1-{key(CFG['box'])}.npz", ETOPO1, "altitude"):
        raise SystemExit("ETOPO1 base relief is required (NOAA ERDDAP unreachable)")
    tile = max(2, int(math.ceil(max(e - w, n - s) * 120 / 1200)))
    imagery(DATA_DIR / f"bmng-{key(CFG['box'])}.npy", CFG["box"], 120, tile)
    for name, b in CFG["closeups"].items():
        bs, bn, bw, be = b
        relief(DATA_DIR / f"etopo22-{key(b)}.npz", ETOPO22, "z")
        imagery(DATA_DIR / f"bmng-{key(b)}.npy", b, 360, max(1, int(math.ceil(max(b[3] - b[2], b[1] - b[0]) * 360 / 1200))))


FLY = 1.3          # seconds to fly from one view to the next


def norm(w):
    import re
    return re.sub(r"[^A-Za-z0-9']", "", w).upper().replace("-", "")


# ---------- data ----------
def hillshade(z, lat, cell_m, exag):
    dy = cell_m
    dx = cell_m * np.cos(np.radians(lat))[:, None]
    gy, gx = np.gradient(z * exag)
    gx = gx / dx; gy = gy / dy
    if lat[1] < lat[0]:
        gy = -gy
    az, alt = math.radians(315), math.radians(40)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    return np.clip(shade, 0, 1).astype(np.float32)


def load_grid():
    d = np.load(DATA_DIR / f"etopo1-{key(CFG['box'])}.npz")
    z = d["z"].astype(np.float32)
    lat, lon = d["lat"], d["lon"]
    # hillshade (sun from the north-west), 12x vertical exaggeration
    return z, hillshade(z, lat, 1852.0, 12.0), float(lat[0]), float(lon[0]), float(lat[1] - lat[0]), float(lon[1] - lon[0])


class Layer:
    """A lat/lon raster window: elevation (+ hillshade) or imagery."""

    def __init__(self, arr, lat0, lon0, dlat, dlon, shade=None):
        self.a, self.shade, self.land = arr, shade, None
        self.lat0, self.lon0, self.dlat, self.dlon = lat0, lon0, dlat, dlon
        n, m = arr.shape[:2]
        la = [lat0, lat0 + dlat * (n - 1)]; lo = [lon0, lon0 + dlon * (m - 1)]
        self.box = (min(la), max(la), min(lo), max(lo))

    def overlaps(self, lat, lon):
        s, n, w, e = self.box
        return lat.max() > s and lat.min() < n and lon.max() > w and lon.min() < e

    def inside(self, lat, lon, pad=0.0):
        s, n, w, e = self.box
        return (lat > s + pad) & (lat < n - pad) & (lon > w + pad) & (lon < e - pad)

    def rc(self, lat, lon):
        return (lat - self.lat0) / self.dlat, (lon - self.lon0) / self.dlon


def load_layers():
    """Imagery and 15" relief windows, if fetched (else the map falls back to colour ramps / ETOPO1)."""
    from scipy.ndimage import gaussian_filter
    img, rel = [], []
    boxes = [(CFG["box"], 120)] + [(b, 360) for b in CFG["closeups"].values()]
    for (s, n, w, e), ppd in boxes:
        p = DATA_DIR / f"bmng-{key((s, n, w, e))}.npy"
        if p.exists():
            a = np.load(p)                                   # row 0 = north edge
            L = Layer(a, n - 0.5 / ppd, w + 0.5 / ppd, -1.0 / ppd, 1.0 / ppd)
            if ppd >= 300:
                # close-up window: a crisp land mask from the imagery itself (land is redder than blue sea),
                # used to sharpen the 1' coastline
                from scipy.ndimage import binary_closing, binary_opening, median_filter
                ai = a.astype(np.int16)
                land = (ai[..., 0] > ai[..., 2] + 4) & (ai.sum(-1) > 70)
                land = binary_opening(binary_closing(median_filter(land, 3), iterations=2), iterations=1)
                L.land = land.astype(np.float32)
            img.append(L)
    for b in CFG["closeups"].values():
        p = DATA_DIR / f"etopo22-{key(b)}.npz"
        if p.exists():
            d = np.load(p)
            z = d["z"].astype(np.float32)
            lat, lon = d["lat"], d["lon"]
            sh = gaussian_filter(hillshade(z, lat, 463.0, 5.0), 1.0)
            rel.append(Layer(z, float(lat[0]), float(lon[0]), float(lat[1] - lat[0]), float(lon[1] - lon[0]), sh))
    return img, rel


# ---------- camera ----------
def camera(view):
    lat0, lon0, width, tilt = view[:4]
    t = math.radians(tilt)
    hgt = (width / 2) / math.tan(math.radians(20))
    C = np.array([0.0, -hgt * math.sin(t), hgt * math.cos(t)])
    Fw = np.array([0.0, math.sin(t), -math.cos(t)])
    R = np.array([1.0, 0.0, 0.0])
    U = np.array([0.0, math.cos(t), math.sin(t)])
    return lat0, lon0, C, Fw, R, U


def relief_of(view):
    return view[4] if len(view) > 4 else 0.0


def ground_h(view, level, lat, lon):
    """Height (km, exaggerated) of the visible surface (land, exposed floor or water) at a point."""
    E = relief_of(view)
    if E <= 0 or "z" not in G:
        return 0.0
    r = int(round((lat - G["lat0"]) / G["dlat"])); c = int(round((lon - G["lon0"]) / G["dlon"]))
    z = G["z"][min(max(r, 0), G["z"].shape[0] - 1), min(max(c, 0), G["z"].shape[1] - 1)]
    return max(float(z), level) * E / 1000.0


def to_screen(view, lat, lon, h=0.0):
    lat0, lon0, C, Fw, R, U = camera(view)
    P = np.array([(lon - lon0) * 111.32 * math.cos(math.radians(lat0)), (lat - lat0) * 111.2, h]) - C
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
    if "z" in G:          # loaded in the parent before fork (copy-on-write)
        return
    G["z"], G["shade"], G["lat0"], G["lon0"], G["dlat"], G["dlon"] = load_grid()
    G["img"], G["rel"] = load_layers()
    v, u = np.mgrid[0:H, 0:W].astype(np.float32)
    G["u"], G["v"] = u - W / 2 + 0.5, H / 2 - v - 0.5
    G["Yg"], G["Xg"] = v, u
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(7)
    nz = gaussian_filter(rng.standard_normal((512, 512)), 5, mode="wrap") + 0.5 * gaussian_filter(rng.standard_normal((512, 512)), 2, mode="wrap")
    G["noise"] = (nz / np.abs(nz).max()).astype(np.float32)
    G["photos"] = {sp["drown"]["photo"]: load_photo(sp["drown"]) for sp in CFG["shots"].values() if sp.get("drown")}


def sample(lat, lon, want_img=True):
    """Elevation, hillshade and (optional) imagery at lat/lon arrays; sharper windows override the base."""
    from scipy.ndimage import map_coordinates
    row = (lat - G["lat0"]) / G["dlat"]; col = (lon - G["lon0"]) / G["dlon"]
    z = map_coordinates(G["z"], [row, col], order=1, mode="nearest")
    sh = map_coordinates(G["shade"], [row, col], order=1, mode="nearest")
    for L in G["rel"]:
        if L.overlaps(lat, lon):
            m = L.inside(lat, lon)
            if m.any():
                r, c = L.rc(lat[m], lon[m])
                # feather the window edge into the base so there is no seam
                s, n, w, e = L.box
                f = np.clip(np.minimum.reduce([lat[m] - s, n - lat[m], lon[m] - w, e - lon[m]]) / 0.25, 0, 1)
                z[m] = z[m] * (1 - f) + map_coordinates(L.a, [r, c], order=1, mode="nearest") * f
                sh[m] = sh[m] * (1 - f) + map_coordinates(L.shade, [r, c], order=1, mode="nearest") * f
    for L in G["img"]:
        if getattr(L, "land", None) is not None and L.overlaps(lat, lon):
            m = L.inside(lat, lon, pad=0.05)
            if m.any():
                r, c = L.rc(lat[m], lon[m])
                isl = map_coordinates(L.land, [r, c], order=1, mode="nearest") > 0.5
                zz = z[m]
                coast = (zz > -8) & (zz < 25)        # only near the 1' coastline (muddy gulfs read as land)
                zz = np.where(coast, np.where(isl, np.maximum(zz, 3.0), np.minimum(zz, -1.0)), zz)
                z[m] = zz
    rgb = None
    if want_img and G["img"]:
        rgb = np.zeros(lat.shape + (3,), np.float32)
        for L in G["img"]:
            if L.overlaps(lat, lon):
                m = L.inside(lat, lon) if L is not G["img"][0] else np.ones(lat.shape, bool)
                if m.any():
                    r, c = L.rc(lat[m], lon[m])
                    rgb[m] = np.stack([map_coordinates(L.a[..., k], [r, c], order=1, mode="nearest") for k in range(3)], -1)
    return z, sh, rgb


def march(C, d, E, level, t_far):
    """First hit of rays C + t d with the exaggerated heightfield max(z, level) (km). Returns t (nan = sky)."""
    z, (dlat, dlon, lat0, lon0) = G["z"], (G["dlat"], G["dlon"], G["lat0"], G["lon0"])
    kx = 111.32 * math.cos(math.radians(G["vlat"])); ky = 111.2
    zmax = float(G["zmax"]); zmin = min(float(G["zmin"]), level)
    hmax, hmin = max(zmax, level) * E / 1000, zmin * E / 1000
    dz = d[..., 2]
    t0 = np.maximum((hmax - C[2]) / dz, 0)
    t1 = np.minimum((hmin - C[2]) / dz, t_far)

    def h_at(t, idx, order=0):
        x = C[0] + t * d[..., 0].ravel()[idx]; y = C[1] + t * d[..., 1].ravel()[idx]
        r = (G["vlat"] + y / ky - lat0) / dlat; c = (G["vlon"] + x / kx - lon0) / dlon
        if order == 0:
            hz = z[np.clip(np.rint(r).astype(np.int32), 0, z.shape[0] - 1), np.clip(np.rint(c).astype(np.int32), 0, z.shape[1] - 1)]
        else:
            from scipy.ndimage import map_coordinates
            hz = map_coordinates(z, [r, c], order=1, mode="nearest")
        return np.maximum(hz, level) * E / 1000

    n = dz.size
    out = np.full(n, np.nan, np.float32)
    idx = np.arange(n)
    a = t0.ravel().copy(); b = t1.ravel().copy()
    ok = b > a
    idx, a, b = idx[ok], a[ok], b[ok]
    steps = 56
    prev = a.copy()
    for k in range(1, steps + 1):
        if idx.size == 0:
            break
        # denser steps near the camera, coarser far away
        f = (k / steps) ** 1.6
        t = a + (b - a) * f
        rz = C[2] + t * dz.ravel()[idx]
        hit = rz <= h_at(t, idx)
        if hit.any():
            lo, hi, ii = prev[hit], t[hit], idx[hit]
            for _ in range(6):
                mid = (lo + hi) / 2
                below = C[2] + mid * dz.ravel()[ii] <= h_at(mid, ii, 1)
                hi = np.where(below, mid, hi); lo = np.where(below, lo, mid)
            out[ii] = hi
            keep = ~hit
            idx, a, b, t = idx[keep], a[keep], b[keep], t[keep]
        prev = t
    return out.reshape(dz.shape)


def render_map(view, level):
    lat0, lon0, C, Fw, R, U = camera(view)
    E = relief_of(view)
    d = Fw[None, None, :] * F + R[None, None, :] * G["u"][..., None] + U[None, None, :] * G["v"][..., None]
    dz = d[..., 2]
    if E > 0.5:
        G["vlat"], G["vlon"] = lat0, lon0
        if "zmax" not in G:
            G["zmax"], G["zmin"] = G["z"].max(), G["z"].min()
        t_far = view[2] * 6 / F            # d is scaled by F, so t is in units of F
        # coarse pass at quarter resolution, then refine per pixel inside the neighbourhood's range
        from scipy.ndimage import maximum_filter, minimum_filter
        dc = d[2::4, 2::4]
        tc = march(C, dc, E, level, t_far)
        tc_lo = np.where(np.isnan(tc), np.inf, tc); tc_hi = np.where(np.isnan(tc), t_far, tc)
        lo = minimum_filter(tc_lo, 3); hi = maximum_filter(tc_hi, 3)
        lo = np.repeat(np.repeat(lo, 4, 0), 4, 1)[:H, :W]; hi = np.repeat(np.repeat(hi, 4, 0), 4, 1)[:H, :W]
        lo = np.where(np.isinf(lo), t_far, lo)
        # refine: march between lo*0.98 and hi*1.02 (rays whose whole neighbourhood is sky stay sky)
        tt = march_range(C, d, E, level, lo * 0.97, np.minimum(hi * 1.03, t_far))
        hit = ~np.isnan(tt)
        tt = np.where(hit, tt, 0)
    else:
        hit = dz < -1e-6
        tt = np.where(hit, -C[2] / np.where(hit, dz, -1), 0)
    gx = C[0] + tt * d[..., 0]
    gy = C[1] + tt * d[..., 1]
    lat = lat0 + gy / 111.2
    lon = lon0 + gx / (111.32 * math.cos(math.radians(lat0)))
    z, sh, rgb = sample(lat, lon)
    land = z > 0
    water = z <= level
    exposed = ~land & ~water
    img = np.zeros((H, W, 3), np.float32)
    if rgb is not None:
        # satellite colour for land, lifted a little and re-lit by the relief
        lr = rgb[land]
        lum = lr.mean(-1, keepdims=True)
        lr = np.clip(lum + (lr - lum) * 1.25, 0, 255) * 1.18
        img[land] = lr * (0.55 + 0.6 * sh[land, None])
    else:
        img[land] = ramp(z[land], LAND) * (0.45 + 0.75 * sh[land, None])
    img[exposed] = ramp(z[exposed], FLOOR) * (0.5 + 0.7 * sh[exposed, None])
    depth = level - z[water]
    wc = ramp(depth, WATER) * (0.82 + 0.3 * sh[water, None])
    foam = np.clip(1 - depth / 4, 0, 1)[:, None] * 0.35
    img[water] = wc * (1 - foam) + 255 * foam
    # haze towards the horizon, sky above it
    dist = np.hypot(gx - C[0], gy - C[1])
    near = view[2] * 0.9
    fog = np.clip((dist - near) / (near * 3.5), 0, 0.75)
    s_, n_ = sorted((G["lat0"], G["lat0"] + G["dlat"] * (G["z"].shape[0] - 1)))
    w_, e_ = sorted((G["lon0"], G["lon0"] + G["dlon"] * (G["z"].shape[1] - 1)))
    edge = np.minimum.reduce([lat - s_, n_ - lat, lon - w_, e_ - lon])
    fog = np.maximum(fog, np.clip(1 - edge / 2.5, 0, 1))[..., None]
    sky_col = np.array([205, 228, 245], np.float32)
    img = img * (1 - fog) + sky_col * fog
    if not hit.all():
        tsky = np.clip((G["v"] - 0) / (H / 2), 0, 1)[..., None]
        sky = np.array([120, 175, 230], np.float32) * tsky + np.array([205, 228, 245], np.float32) * (1 - tsky)
        img[~hit] = sky[~hit]
    # vignette
    yy, xx = np.ogrid[0:H, 0:W]
    vig = 1 - 0.35 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    img *= np.clip(vig, 0.55, 1)[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def march_range(C, d, E, level, lo, hi):
    """Per-pixel march inside [lo, hi] (refinement pass)."""
    z, (dlat, dlon, lat0, lon0) = G["z"], (G["dlat"], G["dlon"], G["lat0"], G["lon0"])
    kx = 111.32 * math.cos(math.radians(G["vlat"])); ky = 111.2
    from scipy.ndimage import map_coordinates
    dx, dy, dz = d[..., 0].ravel(), d[..., 1].ravel(), d[..., 2].ravel()

    def h_at(t, ii, order):
        r = (G["vlat"] + (C[1] + t * dy[ii]) / ky - lat0) / dlat
        c = (G["vlon"] + (C[0] + t * dx[ii]) / kx - lon0) / dlon
        if order == 0:
            hz = z[np.clip(np.rint(r).astype(np.int32), 0, z.shape[0] - 1), np.clip(np.rint(c).astype(np.int32), 0, z.shape[1] - 1)]
        else:
            hz = map_coordinates(z, [r, c], order=1, mode="nearest")
        return np.maximum(hz, level) * E / 1000

    a, b = lo.ravel().astype(np.float64), hi.ravel().astype(np.float64)
    out = np.full(a.size, np.nan, np.float32)
    idx = np.nonzero(b > a)[0]
    a, b = a[idx], b[idx]
    # if the ray already starts under the surface at lo, it hits at lo
    under = C[2] + a * dz[idx] <= h_at(a, idx, 0)
    out[idx[under]] = a[under]
    idx, a, b = idx[~under], a[~under], b[~under]
    prev = a.copy()
    n = 12
    for k in range(1, n + 1):
        if idx.size == 0:
            break
        t = a + (b - a) * (k / n)
        hit = C[2] + t * dz[idx] <= h_at(t, idx, 0)
        if hit.any():
            lo_, hi_, ii = prev[hit], t[hit], idx[hit]
            for _ in range(5):
                mid = (lo_ + hi_) / 2
                below = C[2] + mid * dz[ii] <= h_at(mid, ii, 1)
                hi_ = np.where(below, mid, hi_); lo_ = np.where(below, lo_, mid)
            out[ii] = hi_
            keep = ~hit
            idx, a, b, t = idx[keep], a[keep], b[keep], t[keep]
        prev = t
    return out.reshape(lo.shape)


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
    prev_view, prev_level, prev_count = None, 0.0, None
    for s in tl["shots"]:
        p = CFG["shots"][s["id"]]
        t_at = word_time(s["words"], p.get("at"), s["end"] - 0.3)
        level = p.get("level", prev_level)               # journey reels leave the sea alone
        count = p.get("count", prev_count)
        sh = {**p, "id": s["id"], "s0": s["start"], "s1": s["end"], "words": s["words"], "level": level,
              "t_level": t_at, "from_level": prev_level, "from_view": prev_view or p["view"],
              "count": count, "from_count": prev_count if prev_count is not None else count,
              "t_count": word_time(s["words"], p.get("count_at", p.get("at")), s["end"] - 0.3),
              "t_head": word_time(s["words"], p.get("head_at"), s["start"] + 0.4)}
        if p.get("route"):
            r = p["route"]
            t0 = word_time(s["words"], r.get("at"), s["start"] + FLY * 0.8)
            sh["t_route"] = t0
            sh["d_route"] = r.get("dur") or max(0.8, s["end"] - 0.35 - t0)
            sh["route_pts"] = dense([tuple(q) for q in r["pts"]], 16)
        shots.append(sh)
        prev_view, prev_level, prev_count = p["view"], level, count
    return shots


def count_at(sh, t):
    """The counter's number when the map counts something other than sea level (years, km, people...)."""
    a, b = sh.get("from_count"), sh.get("count")
    if b is None:
        return None
    if a is None or a == b:
        return b
    t0 = sh["s0"] + (FLY * 0.6 if sh["from_view"] is not sh["view"] else 0.4)
    return a + (b - a) * ease((t - t0) / max(0.4, sh["t_count"] - t0))


def route_frac(sh, t):
    if not sh.get("route"):
        return None
    return ease((t - sh["t_route"]) / sh["d_route"])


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
    rel = relief_of(a) + (relief_of(b) - relief_of(a)) * k
    f = route_frac(sh, t)
    if f is not None and sh["route"].get("follow") and f > 0:
        (hl, ho), _ = path_point(sh["route_pts"], f)       # lat/lon of the head (path_point works on any 2-D list)
        wgt = ease((t - sh["t_route"]) / 0.8) * sh["route"].get("follow", 1.0)
        lat, lon = lat + (hl - lat) * wgt, lon + (ho - lon) * wgt
    view = (lat, lon, wdt * push, tilt, rel)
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


SOURCE_LINE = "Relief: NOAA ETOPO1 / ETOPO 2022 · Imagery: NASA Blue Marble"


def dense(pts, n=12):
    """Subdivide a polyline so it drapes over the 3D surface."""
    out = [pts[0]]
    for (a1, b1), (a2, b2) in zip(pts, pts[1:]):
        out += [(a1 + (a2 - a1) * k / n, b1 + (b2 - b1) * k / n) for k in range(1, n + 1)]
    return out


def path_point(sp, f):
    seg = [math.dist(sp[i], sp[i + 1]) for i in range(len(sp) - 1)]
    goal, acc = sum(seg) * min(max(f, 0), 1), 0.0
    for i, L in enumerate(seg):
        if acc + L >= goal and L > 0:
            k = (goal - acc) / L
            ang = math.atan2(sp[i + 1][1] - sp[i][1], sp[i + 1][0] - sp[i][0])
            return (sp[i][0] + (sp[i + 1][0] - sp[i][0]) * k, sp[i][1] + (sp[i + 1][1] - sp[i][1]) * k), ang
        acc += L
    return sp[-1], 0.0


def stamp(im, draw_fn, size, anchor, scale=1.0, alpha=1.0):
    """Draw an icon at 2x on its own small canvas (anti-aliased), then composite it at `anchor` (bottom-centre)."""
    if scale <= 0.02 or alpha <= 0.02:
        return
    S = int(size * 2)
    c = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(c), S)
    k = max(1, int(size * scale))
    c = c.resize((k, k), Image.LANCZOS)
    if alpha < 1:
        a = c.getchannel("A").point(lambda v: int(v * alpha)); c.putalpha(a)
    x, y = int(anchor[0] - k / 2), int(anchor[1] - k)
    im.alpha_composite(c, (x, y)) if im.mode == "RGBA" else im.paste(c, (x, y), c)


def draw_plug(d, S):
    cx = S / 2
    # ring + stem
    d.ellipse([cx - S * .13, S * .08, cx + S * .13, S * .34], outline=(0, 0, 0), width=int(S * .07))
    d.ellipse([cx - S * .13, S * .08, cx + S * .13, S * .34], outline=(205, 210, 218), width=int(S * .04))
    d.rectangle([cx - S * .04, S * .3, cx + S * .04, S * .46], fill=(205, 210, 218), outline=(0, 0, 0), width=int(S * .02))
    # rubber stopper (trapezoid)
    poly = [(cx - S * .36, S * .44), (cx + S * .36, S * .44), (cx + S * .27, S * .9), (cx - S * .27, S * .9)]
    d.polygon(poly, fill=(40, 40, 46), outline=(0, 0, 0), width=int(S * .035))
    d.line([(cx - S * .3, S * .53), (cx + S * .3, S * .53)], fill=(95, 95, 105), width=int(S * .035))


def draw_rig(d, S):
    blk, yel, gry = (0, 0, 0), (255, 210, 63), (225, 228, 232)
    w = int(S * .025)
    # legs
    for x in (.3, .42, .58, .7):
        d.line([(S * x, S * .62), (S * (x + (x - .5) * .25), S * .98)], fill=blk, width=w * 3)
        d.line([(S * x, S * .62), (S * (x + (x - .5) * .25), S * .98)], fill=gry, width=w)
    d.line([(S * .27, S * .82), (S * .73, S * .82)], fill=blk, width=w * 3); d.line([(S * .27, S * .82), (S * .73, S * .82)], fill=gry, width=w)
    # deck
    d.rectangle([S * .18, S * .55, S * .82, S * .64], fill=yel, outline=blk, width=w * 2)
    d.rectangle([S * .22, S * .45, S * .46, S * .55], fill=(255, 255, 255), outline=blk, width=w * 2)
    # derrick
    tower = [(S * .52, S * .55), (S * .62, S * .08), (S * .72, S * .55)]
    d.line(tower, fill=blk, width=w * 3); d.line(tower, fill=gry, width=w)
    for y in (.2, .32, .44):
        dx = (.55 - y) / .47 * .1
        d.line([(S * (.62 - dx), S * y), (S * (.62 + dx), S * y)], fill=blk, width=w * 2)
    # flare boom + flame
    d.line([(S * .82, S * .58), (S * .95, S * .4)], fill=blk, width=w * 2)
    d.ellipse([S * .91, S * .27, S * .99, S * .4], fill=(255, 140, 40), outline=blk, width=w)


def person(phase):
    def fn(d, S):
        blk, wh = (0, 0, 0), (255, 255, 255)
        cx = S / 2
        sw = math.sin(phase) * S * .14
        lines = [((cx, S * .32), (cx, S * .62)),                       # body
                 ((cx, S * .62), (cx + sw, S * .95)), ((cx, S * .62), (cx - sw, S * .95)),   # legs
                 ((cx, S * .38), (cx - sw * .8, S * .58)), ((cx, S * .38), (cx + sw * .8, S * .58))]  # arms
        for a, b in lines:
            d.line([a, b], fill=blk, width=int(S * .16))
        d.ellipse([cx - S * .12, S * .04, cx + S * .12, S * .28], fill=blk)
        for a, b in lines:
            d.line([a, b], fill=wh, width=int(S * .08))
        d.ellipse([cx - S * .085, S * .075, cx + S * .085, S * .245], fill=wh)
    return fn


# ---------- journeys (holiday map reels, Dec 20): a route that draws on with a moving icon ----------
# route: {pts: [[lat, lon], ...], at: WORD, dur: s, icon: plane|ship|walker|dot, color: "#FFD23F", dashed: bool,
#         arc: km (lift the line like a flight path), follow: 0..1 (camera tracks the head),
#         stops: [[NAME, lat, lon], ...] (pin + label pop when the line reaches them), label: "6,000 KM"}
def draw_plane(d, S):
    blk, wh = (0, 0, 0), (255, 255, 255)
    body = [(S * .12, S * .5), (S * .3, S * .44), (S * .86, S * .44), (S * .95, S * .5), (S * .86, S * .56), (S * .3, S * .56)]
    wing = [(S * .45, S * .47), (S * .62, S * .47), (S * .42, S * .12), (S * .35, S * .12)]
    wing2 = [(S * .45, S * .53), (S * .62, S * .53), (S * .42, S * .88), (S * .35, S * .88)]
    tail = [(S * .14, S * .49), (S * .24, S * .49), (S * .16, S * .3), (S * .11, S * .3)]
    tail2 = [(S * .14, S * .51), (S * .24, S * .51), (S * .16, S * .7), (S * .11, S * .7)]
    for poly in (wing, wing2, tail, tail2, body):
        d.polygon(poly, fill=wh, outline=blk, width=max(2, int(S * .03)))


def draw_ship(d, S):
    blk = (0, 0, 0)
    d.polygon([(S * .1, S * .55), (S * .9, S * .55), (S * .75, S * .75), (S * .22, S * .75)], fill=(160, 40, 40), outline=blk, width=int(S * .03))
    d.rectangle([S * .3, S * .38, S * .62, S * .55], fill=(255, 255, 255), outline=blk, width=int(S * .03))
    d.rectangle([S * .48, S * .22, S * .56, S * .38], fill=(255, 210, 63), outline=blk, width=int(S * .025))


def draw_dot(d, S):
    d.ellipse([S * .3, S * .3, S * .7, S * .7], fill=(255, 210, 63), outline=(0, 0, 0), width=int(S * .06))


def stamp_rot(im, draw_fn, size, centre, angle_deg, alpha=1.0):
    S = int(size * 2)
    c = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(c), S)
    c = c.rotate(angle_deg, resample=Image.BICUBIC).resize((size, size), Image.LANCZOS)
    if alpha < 1:
        c.putalpha(c.getchannel("A").point(lambda v: int(v * alpha)))
    im.paste(c, (int(centre[0] - size / 2), int(centre[1] - size / 2)), c)


def draw_route(im, sh, view, level, t):
    f = route_frac(sh, t)
    if not f or f <= 0:
        return
    r = sh["route"]
    pts = sh["route_pts"]
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg) or 1.0
    acc, cum = 0.0, [0.0]
    for L in seg:
        acc += L; cum.append(acc / tot)
    arc = r.get("arc", 0)
    def scr(i):
        la, lo = pts[i]
        return to_screen(view, la, lo, ground_h(view, level, la, lo) + arc * math.sin(math.pi * cum[i]))
    sp = []
    for i in range(len(pts)):
        if cum[i] > f:
            # interpolate the head between i-1 and i
            k = (f - cum[i - 1]) / max(1e-9, cum[i] - cum[i - 1])
            la = pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k
            lo = pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k
            q = to_screen(view, la, lo, ground_h(view, level, la, lo) + arc * math.sin(math.pi * f))
            if q:
                sp.append(q)
            break
        q = scr(i)
        if q:
            sp.append(q)
    d = ImageDraw.Draw(im)
    col = hexs(r.get("color", "#FFD23F"))[0]
    if len(sp) >= 2:
        if r.get("dashed"):                               # even dashes along the screen length: 26 px on, 18 off
            pos, on = 0.0, []
            for a_, b_ in zip(sp, sp[1:]):
                L = math.dist(a_, b_)
                k0 = 0.0
                while k0 < L:
                    ph = (pos + k0) % 44
                    step = min(L - k0, (26 - ph) if ph < 26 else (44 - ph))
                    if ph < 26:
                        on.append(((a_[0] + (b_[0] - a_[0]) * k0 / L, a_[1] + (b_[1] - a_[1]) * k0 / L),
                                   (a_[0] + (b_[0] - a_[0]) * (k0 + step) / L, a_[1] + (b_[1] - a_[1]) * (k0 + step) / L)))
                    k0 += max(step, 0.5)
                pos += L
            for a_, b_ in on:
                d.line([a_, b_], fill=(0, 0, 0), width=15)
            for a_, b_ in on:
                d.line([a_, b_], fill=col, width=9)
        else:
            d.line(sp, fill=(0, 0, 0), width=15, joint="curve")
            d.line(sp, fill=col, width=9, joint="curve")
    # stops: pin + label once the line reaches them
    fl = font("Montserrat-VF.ttf", 36, "ExtraBold")
    for name, la, lo, *side in r.get("stops", []):
        j = min(range(len(pts)), key=lambda i: (pts[i][0] - la) ** 2 + (pts[i][1] - lo) ** 2)
        k = ease((f - cum[j] + 0.05) / 0.06) if f >= cum[j] - 0.05 else 0   # pops as the line arrives
        if k <= 0:
            continue
        q = to_screen(view, la, lo, ground_h(view, level, la, lo) + arc * math.sin(math.pi * cum[j]))
        if not q:
            continue
        rr = 10 + 6 * k
        d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(255, 59, 141), outline=(255, 255, 255), width=4)
        g = int(255 * k)
        text_c(d, (q[0] + 26, q[1]) if side == ["r"] else (q[0] - 26, q[1]) if side == ["l"] else (q[0], q[1] - 46),
               name, fl, (g, g, g), 5, "lm" if side == ["r"] else "rm" if side == ["l"] else "mm")
    # the moving icon at the head
    if sp:
        head = sp[-1]
        prev = sp[-2] if len(sp) >= 2 else head
        ang = -math.degrees(math.atan2(head[1] - prev[1], head[0] - prev[0]))
        icon = r.get("icon", "dot")
        if icon == "walker":
            stamp(im, person(t * 10), 60, (head[0], head[1] + 6))
        else:
            fn = {"plane": draw_plane, "ship": draw_ship, "dot": draw_dot}.get(icon, draw_dot)
            stamp_rot(im, fn, 110 if icon != "dot" else 46, head, ang if icon == "plane" else 0)
    if r.get("label") and f >= 0.98 and len(sp) >= 2:
        m = sp[len(sp) // 2]
        text_c(d, (m[0], m[1] + 70), r["label"], font("BebasNeue-Regular.ttf", 84), (255, 255, 255), 7)



def icons(im, sh, view, level, t):
    draw_route(im, sh, view, level, t)
    u = t - sh["s0"]
    d = ImageDraw.Draw(im)
    if sh.get("plug"):
        lat, lon = sh["plug"]
        p = to_screen(view, lat, lon)
        if p:
            lift = ease((u - 0.5) / 1.3)
            # whirlpool: rotating arcs that tighten as the plug comes out
            for i in range(4):
                r = 38 + i * 30
                a0 = (u * 260 + i * 70) % 360
                box = [p[0] - r, p[1] - r * .45, p[0] + r, p[1] + r * .45]
                d.arc(box, a0, a0 + 200, fill=(0, 40, 80), width=9)
                d.arc(box, a0, a0 + 200, fill=(235, 250, 255), width=5)
            y = p[1] - 340 * lift
            # chain up out of frame
            for k in range(0, 40):
                cy = y - 70 - k * 26
                if cy < -30:
                    break
                d.ellipse([p[0] - 8, cy - 14, p[0] + 8, cy + 14], outline=(0, 0, 0), width=6)
                d.ellipse([p[0] - 8, cy - 14, p[0] + 8, cy + 14], outline=(205, 210, 218), width=3)
            stamp(im, draw_plug, 130, (p[0], y + 30), 1.0, 1.0 - ease((u - 2.6) / 0.8))
    if sh.get("rig"):
        lat, lon = sh["rig"]
        p = to_screen(view, lat, lon, ground_h(view, level, lat, lon))
        k = ease((u - FLY * 0.8) / 0.45)
        if p and k > 0:
            stamp(im, draw_rig, 170, (p[0], p[1] + 8), 0.6 + 0.4 * k, k)
    if sh.get("walkers"):
        ta = word_time(sh["words"], sh["walkers"], sh["s0"] + FLY + 0.2)
        for pts, _, at_w in sh.get("lines", []):
            sp = [to_screen(view, a, b, ground_h(view, level, a, b)) for a, b in dense(pts)]
            sp = [q for q in sp if q]
            if len(sp) < 2:
                continue
            for j in range(3):
                f = (t - ta - 0.6 - j * 0.28) / 1.5
                if f <= 0:
                    continue
                (x, y), _ = path_point(sp, f)
                stamp(im, person(t * 10 + j * 2.1), 54, (x, y - 6), 1.0, ease(f * 6))


# ---------- video clip opener (owner, Dec 20: "a quick transition of ice melting") ----------
# `clip: {url | file, start, until (word), focus_x, credit}`: real footage from the shot start until the word,
# cropped to portrait, then a quick dissolve into the map. Credit shown as a small tag.
def clip_path(c):
    if c.get("file"):
        return Path(c["file"])
    return DATA_DIR / "clips" / Path(c["url"].split("?")[0]).name


def clip_end(sh):
    return word_time(sh["words"], sh["clip"].get("until"), sh["s0"] + 2.5) - 0.05


def clip_frame(sh, t):
    c = sh["clip"]
    src = c.get("start", 0.0) + max(0.0, t - sh["s0"]) * c.get("speed", 1.0)
    fx = c.get("focus_x", 0.5)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{src:.3f}", "-i", str(clip_path(c)), "-frames:v", "1",
                        "-vf", f"scale=-2:{H},crop={W}:{H}:(iw-{W})*{fx}:0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(H, W, 3)


def clip_overlay(im, c):
    d = ImageDraw.Draw(im)
    f = font("Montserrat-VF.ttf", 26, "ExtraBold")
    tag = c.get("credit", "")
    if tag:
        tw = d.textlength(tag, font=f)
        d.rounded_rectangle([W / 2 - tw / 2 - 18, 1290, W / 2 + tw / 2 + 18, 1336], 10, fill=(0, 0, 0))
        d.text((W / 2, 1313), tag, font=f, fill=(255, 255, 255), anchor="mm")


# ---------- drowned-landmark cutaway (owner, Dec 20: "show how real life would look if it drowned") ----------
# A shot with `drown:` cuts from the map to a real photo of the place; water rises from today's waterline to
# the true height (scaled from the structure's known height), drawn in code: reflection, ripples, foam line.
# Tagged ILLUSTRATIVE; the depth is a sourced claim. Keys: photo (name in `photos:`), at (word, default shot
# start), base / top (y of today's waterline and of the structure's top, as fractions of the photo height),
# x (structure x, fraction), height_m, water_m (rise above `base`), focus_x / focus_y (crop centre), name.
def photo_path(name):
    p = Path(name)
    return p if p.exists() else ROOT / "work" / CFG["id"] / "img" / f"{name}.jpg"


def load_photo(d):
    """The photo on a 1080x1920 canvas. fit "cover" (default) fills the frame; fit "width" shows the whole
    photo across the frame (wide landmarks), today's waterline at `base_y` px, sky extended above and the
    river continued below as drawn water."""
    from scipy.ndimage import gaussian_filter
    im = Image.open(photo_path(d["photo"])).convert("RGB")
    w, h = im.size
    if d.get("fit") == "width":
        s = W / w * d.get("zoom", 1.0)
        sw, sh_ = int(round(w * s)), int(round(h * s))
        ox = int((sw - W) * d.get("focus_x", 0.5))
        oy = int(d["base"] * sh_ - d.get("base_y", 1150))
        a = np.asarray(im.resize((sw, sh_), Image.LANCZOS)).astype(np.float32)[:, ox:ox + W]
        canvas = np.zeros((H, W, 3), np.float32)
        y0, y1 = max(0, -oy), min(H, sh_ - oy)
        canvas[y0:y1] = a[y0 + oy:y1 + oy]
        if y0 > 0:                                    # sky above: a smooth gradient from the photo's top edge
            strip = gaussian_filter(a[:20].mean(0), (W / 3, 0), mode="nearest")
            g = np.linspace(0.82, 1.0, y0, dtype=np.float32)[:, None, None]
            canvas[:y0] = strip[None] * g
            f = min(90, y1 - y0)                      # feather the seam into the photo
            k = np.linspace(0, 1, f, dtype=np.float32)[:, None, None]
            canvas[y0:y0 + f] = canvas[y0:y0 + f] * k + strip[None] * (1 - k)
        floor = y1
    else:
        s = max(W / w, H / h)
        sw, sh_ = int(round(w * s)), int(round(h * s))
        ox = int((sw - W) * d.get("focus_x", 0.5)); oy = int((sh_ - H) * d.get("focus_y", 0.5))
        canvas = np.asarray(im.resize((sw, sh_), Image.LANCZOS).crop((ox, oy, ox + W, oy + H))).astype(np.float32)
        floor = H
    grid(d, canvas, sh_, oy, sw, ox)
    return {"img": canvas, "base": d["base"] * sh_ - oy, "top": d["top"] * sh_ - oy,
            "x": d.get("x", 0.5) * sw - ox, "floor": floor}


def grid(d, canvas, sh_, oy, sw, ox):
    """review/<id>/drown-<photo>.jpg: the bare photo with a grid in photo fractions (x and y, every 0.05) and
    the current base/top marks, so `base`, `top` and `x` can be read off exactly. Pure review material."""
    try:
        im = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
        f = font("Montserrat-VF.ttf", 22, "Bold")
        for k in range(0, 21):
            fy = k / 20; y = fy * sh_ - oy
            if 0 <= y < H:
                dr.line([(0, y), (W, y)], fill=(255, 255, 0) if k % 2 == 0 else (255, 255, 255), width=1)
                dr.text((4, y), f"{fy:.2f}", font=f, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
            fx = k / 20; x = fx * sw - ox
            if 0 <= x < W:
                dr.line([(x, 0), (x, H)], fill=(0, 255, 255), width=1)
                dr.text((x + 2, 40), f"{fx:.2f}", font=f, fill=(0, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        for key, col in (("base", (255, 60, 60)), ("top", (60, 255, 60))):
            y = d[key] * sh_ - oy
            dr.line([(0, y), (W, y)], fill=col, width=3)
            dr.text((W - 10, y - 30), f"{key} {d[key]}", font=f, fill=col, anchor="ra", stroke_width=2, stroke_fill=(0, 0, 0))
        x = d.get("x", 0.5) * sw - ox
        dr.line([(x, 0), (x, H)], fill=(255, 60, 255), width=3)
        out = ROOT / "review" / CFG["id"]; out.mkdir(parents=True, exist_ok=True)
        im.save(out / f"drown-{Path(str(d['photo'])).stem}.jpg", quality=88)
    except Exception as e:   # never fail a build over review material
        print("  (grid skipped:", e, ")")


def drown_state(sh, t):
    d = sh["drown"]
    t0 = word_time(sh["words"], d.get("at"), sh["s0"])
    return d, t0


def drown_frame(sh, t):
    d, t0 = drown_state(sh, t)
    P = G["photos"][d["photo"]]
    u = t - t0
    target = P["base"] - d["water_m"] / d["height_m"] * (P["base"] - P["top"])
    rise = ease((u - 0.3) / (2.0 if d.get("submerge") else 2.6))
    yw = P["base"] + (target - P["base"]) * rise
    X = np.arange(W, dtype=np.float32)
    ywx = yw + 5 * np.sin(X * 0.017 + u * 2.1) + 2.5 * np.sin(X * 0.051 - u * 3.3)
    img = P["img"].copy()
    Y = G["Yg"]; Xg = G["Xg"]
    under = (Y > ywx[None, :]) | (Y >= P["floor"])
    if under.any():
        yy, xx = np.nonzero(under)
        dd = np.maximum(yy - ywx[xx], 0)                   # depth below the surface, px (= nearer the camera)
        N = G["noise"]; n = N.shape[0]
        sc = 1 + dd / 140.0                                # ripples grow towards the camera (perspective)
        from scipy.ndimage import map_coordinates
        fx = xx / (7.0 * sc) + u * 6
        fy = dd / (1.6 * sc) + u * 22
        n1 = map_coordinates(N, [fy, fx], order=1, mode="grid-wrap")
        n2 = map_coordinates(N, [fy + n / 3, fx + n / 2], order=1, mode="grid-wrap")
        nx = map_coordinates(N, [fy, fx + 1.5], order=1, mode="grid-wrap")
        amp = 1.5 + dd * 0.028
        sx = np.clip(xx + amp * n1 * 2.2, 0, W - 1).astype(np.int32)
        sy = np.clip(2 * ywx[xx] - yy + amp * n2 * 0.8, 0, H - 1).astype(np.int32)
        refl = P["img"][sy, sx]
        k = (0.55 * np.exp(-dd / 320.0) + 0.12)[:, None]   # more mirror near the far surface, murkier near camera
        murk = np.array([40, 70, 76], np.float32) * (1 - np.clip(dd / 1100, 0, 0.4))[:, None]
        col = refl * k * np.array([0.8, 0.9, 0.95], np.float32) + murk * (1 - k)
        # light on ripple crests (slope of the noise), stronger where the reflection is bright
        crest = np.clip(n1 - nx, 0, None)
        bright = refl.mean(-1) / 255.0
        col += (np.clip(crest * 6 - 0.45, 0, 1) * (15 + 35 * bright) * np.exp(-dd / 600.0))[:, None]
        # foam at the waterline
        foam = np.clip(1 - dd / 6.0, 0, 1)[:, None] * 0.5
        col = col * (1 - foam) + 235 * foam
        img[yy, xx] = col
    if d.get("submerge"):
        k = float(np.clip((80 - yw) / 260.0, 0, 1))
        if k > 0:
            from scipy.ndimage import map_coordinates
            if "uw" not in P:
                from scipy.ndimage import gaussian_filter
                src = P["img"].copy()
                if P["floor"] < H:                         # below the photo: the photo's bottom rows, mirrored
                    n_ = H - P["floor"]
                    src[P["floor"]:] = src[max(0, P["floor"] - n_):P["floor"]][::-1][:n_]
                b = gaussian_filter(src, (6, 6, 0))
                P["uw"] = b * np.array([0.38, 0.62, 0.66], np.float32) + np.array([8, 34, 44], np.float32)
            N = G["noise"]
            Yf, Xf = G["Yg"], G["Xg"]
            wob = map_coordinates(N, [Yf / 9 + u * 9, Xf / 9], order=1, mode="grid-wrap")
            sx = np.clip(Xf + wob * 6, 0, W - 1).astype(np.int32)
            uw = P["uw"][Yf.astype(np.int32), sx]
            ca = map_coordinates(N, [Yf / 11 - u * 7, Xf / 11 + u * 2], order=1, mode="grid-wrap")
            caust = np.clip(1 - np.abs(ca) * 3.2, 0, 1) ** 2 * np.exp(-Yf / 700.0) * 26
            depth = np.clip(Yf / H, 0, 1)[..., None]
            uw = uw * (1 - 0.35 * depth) + caust[..., None] * np.array([0.8, 1.0, 1.0], np.float32)
            img = img * (1 - k) + uw * k
    return np.clip(img, 0, 255).astype(np.uint8), {"yw": yw, "base": P["base"], "x": P["x"], "rise": rise,
                                                   "target": target, "d": d, "u": u}


def drown_overlay(im, info, level):
    d = ImageDraw.Draw(im)
    if info["rise"] > 0.02:
        # today's waterline (dashed) and a depth arrow to the new surface
        y0, y1, x = info["base"], info["yw"], min(W - 120, max(120, info["x"] + 230))
        for x0 in range(30, W - 30, 46):
            d.line([(x0, y0), (x0 + 24, y0)], fill=(0, 0, 0), width=7)
            d.line([(x0, y0), (x0 + 24, y0)], fill=(255, 255, 255), width=3)
        text_c(d, (40, y0 + 34), info["d"].get("today", "TODAY"), font("Montserrat-VF.ttf", 30, "ExtraBold"), (255, 255, 255), 5, "lm")
        y1 = max(y1, 470)
        if y0 - y1 > 60:
            d.line([(x, y0 - 6), (x, y1 + 14)], fill=(0, 0, 0), width=14)
            d.line([(x, y0 - 6), (x, y1 + 14)], fill=(255, 210, 63), width=8)
            d.polygon([(x - 20, y1 + 30), (x + 20, y1 + 30), (x, y1 + 2)], fill=(255, 210, 63), outline=(0, 0, 0))
            m = int(round(info["d"]["water_m"] * info["rise"]))
            left = x > W - 260
            text_c(d, (x - 30 if left else x + 30, (y0 + y1) / 2), f"+{m} M", font("BebasNeue-Regular.ttf", 84),
                   (255, 210, 63), 7, "rm" if left else "lm")
    if info["d"].get("name"):
        text_c(d, (W / 2, 440), info["d"]["name"], font("Montserrat-VF.ttf", 40, "ExtraBold"), (255, 255, 255), 6)
    # tag: the water is drawn, the photo is real
    f = font("Montserrat-VF.ttf", 26, "ExtraBold")
    tag = "ILLUSTRATIVE · WATER DRAWN TO SCALE"
    tw = d.textlength(tag, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 18, 1290, W / 2 + tw / 2 + 18, 1336], 10, fill=(0, 0, 0))
    d.text((W / 2, 1313), tag, font=f, fill=(255, 255, 255), anchor="mm")


def overlay(img, shots, sh, view, level, t, pages, cut=None):
    im = Image.fromarray(img)
    if cut and cut.get("clip"):
        clip_overlay(im, cut["clip"])
    elif cut:
        drown_overlay(im, cut, level)
    else:
        icons(im, sh, view, level, t)
    d = ImageDraw.Draw(im)
    fc = font("BebasNeue-Regular.ttf", 96)
    fk = font("Montserrat-VF.ttf", 34, "ExtraBold")
    fl = font("Montserrat-VF.ttf", 36, "ExtraBold")
    fcap = font("Montserrat-VF.ttf", 58, "Bold")
    # counter (always on)
    cnt = count_at(sh, t)
    if cnt is not None:                                    # counting something else: years, km, people...
        v = int(round(cnt))
        txt = CFG["counter"].format(v=str(v) if CFG.get("counter_plain") else f"{v:,}") if CFG["counter"] else ""
    else:
        lvl = int(round(level))
        txt = CFG["counter"].format(v=f"{'-' if lvl < 0 else '+' if lvl > 0 else ''}{abs(lvl):,}") if CFG["counter"] else ""
    if txt and not (cut and cut.get("clip")):
        text_c(d, (W / 2, 150), txt, fc, (255, 255, 255), 7)
    # headline: pops on its word
    if sh.get("head") and t >= sh["t_head"] and not cut:
        k = ease((t - sh["t_head"]) / 0.35)
        big = font("BebasNeue-Regular.ttf", int(118 * (0.7 + 0.3 * k)) if len(sh["head"][0]) < 18 else int(92 * (0.7 + 0.3 * k)))
        text_c(d, (W / 2, 268), sh["head"][0], big, (255, 210, 63), 8)
        small = font("Montserrat-VF.ttf", 40 if len(sh["head"][1]) < 24 else 32, "ExtraBold")
        text_c(d, (W / 2, 352), sh["head"][1], small, (255, 255, 255), 5)
    # labels (fade in at shot start + fly), pins, lines (draw on)
    la = 0 if cut else ease((t - sh["s0"] - FLY * 0.8) / 0.4)
    if la > 0:
        for name, lat, lon, *side in sh.get("labels", []):
            p = to_screen(view, lat, lon, ground_h(view, level, lat, lon))
            if p and 60 < p[0] < W - 60 and 420 < p[1] < 1320:
                g = int(255 * la)
                text_c(d, (p[0], p[1] - 70) if side == ["u"] else (p[0] + 26, p[1]) if side else (p[0], p[1] - (44 if sh.get("pins") else 0) - (190 if sh.get("rig") and name == "MUMBAI HIGH" else 0)), name, fl, (g, g, g), 5, "lm" if side == ["r"] else "mm")
        for lat, lon in sh.get("pins", []):
            p = to_screen(view, lat, lon, ground_h(view, level, lat, lon))
            if p:
                r = 16
                d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 59, 141), outline=(255, 255, 255), width=5)
    for pts, label, at_w in ([] if cut else sh.get("lines", [])):
        ta = word_time(sh["words"], at_w, sh["s0"] + FLY + 0.2) - 0.1
        k = ease((t - ta) / 0.9)
        if k <= 0:
            continue
        sp = [to_screen(view, a, b, ground_h(view, level, a, b)) for a, b in dense(pts)]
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
            m = sp[len(sp) // 2] if len(pts) > 2 else ((sp[0][0] + sp[-1][0]) / 2, (sp[0][1] + sp[-1][1]) / 2 + 70)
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
    if not (cut and cut.get("clip")):
        d.text((W - 40, H - 60), SOURCE_LINE, font=font("Montserrat-VF.ttf", 24, "SemiBold"), fill=(230, 230, 230),
               anchor="rm", stroke_width=3, stroke_fill=(0, 0, 0))
    return np.asarray(im)


def frame(args):
    i, fps, shots, pages = args
    t = i / fps
    sh, view, level = state_at(shots, t)
    if sh.get("clip"):
        te = clip_end(sh)
        if t < te + 0.3:
            img = clip_frame(sh, min(t, te))
            if t > te:                                     # quick dissolve into the map
                k = ease((t - te) / 0.3)
                img = (img * (1 - k) + render_map(view, level) * k).astype(np.uint8)
            return overlay(img, shots, sh, view, level, t, pages, cut={"clip": sh["clip"]}).tobytes()
    if sh.get("drown"):
        d, t0 = drown_state(sh, t)
        if t >= t0:
            img, info = drown_frame(sh, t)
            k = ease((t - t0) / 0.3)                       # quick dissolve from the map
            if k < 1:
                img = (render_map(view, level) * (1 - k) + img * k).astype(np.uint8)
            return overlay(img, shots, sh, view, level, t, pages, cut=info).tobytes()
    return overlay(render_map(view, level), shots, sh, view, level, t, pages).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", type=Path)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--seconds", type=float)
    ap.add_argument("--still", type=float, nargs="*", help="write PNG stills at these times instead of a video")
    a = ap.parse_args()
    ep = yaml.safe_load(a.episode.read_text())
    configure(ep)
    ensure_data()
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
    init_worker()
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
    shutil.copyfile(final, out / "upload.mp4")      # what produce.py posts
    print("final:", final)


if __name__ == "__main__":
    main()
