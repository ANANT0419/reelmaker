"""Fetch free data for the maps sample into work/data/ (not committed).
Imagery: NASA Blue Marble Next Generation via NASA GIBS WMS (public domain).
Relief:  NOAA ETOPO 2022 15 arc-second windows via ERDDAP (public domain), for close-ups."""
import io, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work" / "data"
OUT.mkdir(parents=True, exist_ok=True)
GIBS = ("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1"
        "&LAYERS=BlueMarble_NextGeneration&SRS=EPSG:4326&BBOX={w},{s},{e},{n}&WIDTH={W}&HEIGHT={H}&FORMAT=image/jpeg")
ETOPO = ("https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.nc?"
         "z%5B({s}):1:({n})%5D%5B({w}):1:({e})%5D")
BOX = (-28, 40, 42, 118)   # s, n, w, e
WINDOWS = {"palk": (8.0, 11.2, 78.2, 81.2), "mumbai": (17.5, 21.0, 69.8, 73.8),
           "ridge": (-1.0, 13.0, 68.0, 78.0), "trench": (-14.0, -4.0, 100.0, 112.0)}


def get(url):
    for _ in range(4):
        r = subprocess.run(["curl", "-s", "--fail", "--max-time", "600", url], capture_output=True)
        if r.returncode == 0 and len(r.stdout) > 1000:
            return r.stdout
    raise SystemExit(f"failed: {url[:120]}")


def imagery(name, box, ppd, tile=8):
    s, n, w, e = box
    path = OUT / f"bmng-{name}.npy"
    if path.exists():
        return
    Wt, Ht = int((e - w) * ppd), int((n - s) * ppd)
    img = np.zeros((Ht, Wt, 3), np.uint8)
    xs = np.linspace(0, Wt, tile + 1).astype(int); ys = np.linspace(0, Ht, tile + 1).astype(int)
    for i in range(tile):
        for j in range(tile):
            x0, x1, y0, y1 = xs[j], xs[j + 1], ys[i], ys[i + 1]
            bb = dict(w=w + x0 / ppd, e=w + x1 / ppd, n=n - y0 / ppd, s=n - y1 / ppd, W=x1 - x0, H=y1 - y0)
            img[y0:y1, x0:x1] = np.asarray(Image.open(io.BytesIO(get(GIBS.format(**bb)))).convert("RGB"))
    np.save(path, img)   # row 0 = north
    print("imagery", name, img.shape, flush=True)


def relief(name, box):
    path = OUT / f"etopo22-{name}.npz"
    if path.exists():
        return
    s, n, w, e = box
    nc = path.with_suffix(".nc")
    nc.write_bytes(get(ETOPO.format(s=s, n=n, w=w, e=e)))
    from scipy.io import netcdf_file
    f = netcdf_file(str(nc), "r", mmap=False)
    np.savez_compressed(path, z=f.variables["z"].data.astype(np.int16),
                        lat=f.variables["latitude"].data, lon=f.variables["longitude"].data)
    nc.unlink()
    print("relief", name, f.variables["z"].data.shape, flush=True)


if __name__ == "__main__":
    imagery("india", BOX, 120)
    for k in ("palk", "mumbai"):
        imagery(k, WINDOWS[k], 360, tile=2)
    for k, b in WINDOWS.items():
        relief(k, b)
