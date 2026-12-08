"""Satellite zoom layers for the map_zoom template.

Imagery: "Sentinel-2 cloudless - https://s2maps.eu by EOX IT Services GmbH
(Contains modified Copernicus Sentinel data 2016)", CC BY 4.0. Credit is shown
on screen and in the description.

    python -m reelmaker.maptiles 20.0237 75.1795 work/0002/map

Writes layer_<z>.jpg (1080x1920 centred on lat/lon) and layers.json with the
pixel position of each pin per layer.
"""
from __future__ import annotations

import io
import json
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image

URL = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"
UA = {"User-Agent": "reelmaker/0.1 (open-source short-video research tool)"}
CREDIT = "Sentinel-2 cloudless 2016 © EOX IT Services GmbH · Copernicus data (CC BY 4.0)"
W, H = 1080, 1920
LEVELS = [5, 7, 9, 11, 13]


def world_px(lat: float, lon: float, z: int) -> tuple[float, float]:
    s = 256 * 2 ** z
    x = (lon + 180) / 360 * s
    r = math.radians(lat)
    y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * s
    return x, y


def tile(z: int, x: int, y: int) -> Image.Image:
    for i in range(4):
        r = requests.get(URL.format(z=z, x=x, y=y), headers=UA, timeout=30)
        if r.status_code == 200:
            return Image.open(io.BytesIO(r.content)).convert("RGB")
        time.sleep(2 * (i + 1))
    return Image.new("RGB", (256, 256), (10, 20, 30))


def layer(lat: float, lon: float, z: int, out: Path) -> tuple[float, float]:
    cx, cy = world_px(lat, lon, z)
    x0, y0 = cx - W / 2, cy - H / 2
    tx0, ty0 = int(x0 // 256), int(y0 // 256)
    tx1, ty1 = int((x0 + W) // 256), int((y0 + H) // 256)
    coords = [(tx, ty) for ty in range(ty0, ty1 + 1) for tx in range(tx0, tx1 + 1)]
    with ThreadPoolExecutor(4) as ex:
        tiles = list(ex.map(lambda c: tile(z, *c), coords))
    canvas = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for (tx, ty), im in zip(coords, tiles):
        canvas.paste(im, ((tx - tx0) * 256, (ty - ty0) * 256))
    ox, oy = x0 - tx0 * 256, y0 - ty0 * 256
    canvas.crop((int(ox), int(oy), int(ox) + W, int(oy) + H)).save(out, quality=92)
    return x0, y0


def build(lat: float, lon: float, dest: Path, pins: list | None = None) -> dict:
    dest.mkdir(parents=True, exist_ok=True)
    meta = {"center": [lat, lon], "credit": CREDIT, "layers": []}
    for z in LEVELS:
        f = dest / f"layer_{z}.jpg"
        x0, y0 = world_px(lat, lon, z)
        x0, y0 = x0 - W / 2, y0 - H / 2
        if not f.exists():
            layer(lat, lon, z, f)
        pinpx = []
        for plat, plon, name in pins or []:
            px, py = world_px(plat, plon, z)
            pinpx.append({"name": name, "x": round(px - x0, 1), "y": round(py - y0, 1)})
        # ground width of the frame in km (for the altitude-style readout)
        km = W * 156543.03 * math.cos(math.radians(lat)) / 2 ** z / 1000
        meta["layers"].append({"z": z, "file": f.name, "pins": pinpx, "width_km": round(km, 1)})
        print(f"z{z}: {km:,.0f} km wide", flush=True)
    (dest / "layers.json").write_text(json.dumps(meta, indent=1))
    return meta


if __name__ == "__main__":
    lat, lon, out = float(sys.argv[1]), float(sys.argv[2]), Path(sys.argv[3])
    pins = [[19.0760, 72.8777, "MUMBAI"], [18.5204, 73.8567, "PUNE"], [19.8762, 75.3433, "CHH. SAMBHAJINAGAR"],
            [20.0237, 75.1795, "ELLORA"]]
    build(lat, lon, out, pins)
