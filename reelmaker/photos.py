"""Photos from several open platforms, picked for accuracy first, then resolution.

An episode's `photos:` maps a name to a reference:
  "File:Foo.jpg"      Wikimedia Commons (CC / public domain; credit required)
  "flickr:53412345"   Flickr photo id, CC BY / BY-SA / CC0 / PD only     (FLICKR_API_KEY)
  "pexels:1234567"    Pexels photo id, Pexels licence                    (PEXELS_API_KEY)
  "unsplash:AbC123"   Unsplash photo id, Unsplash licence                (UNSPLASH_ACCESS_KEY)

Search across all of them, largest first, while scripting:
  python -m reelmaker.photos search "rani ki vav stepwell" [--min-height 1900]

Rules: real places get real photos of that exact place; check each pick before it goes
in a script (stock sites mislabel). Every photo is credited in the upload text, even
where the licence doesn't require it. Keys are optional: a source without one is skipped.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import requests

from reelmaker import commons

ROOT = Path(__file__).resolve().parent.parent

UA = commons.UA
FLICKR_OK = {"4": "CC BY 2.0", "5": "CC BY-SA 2.0", "7": "No known copyright restrictions",
             "9": "CC0", "10": "Public Domain Mark"}   # flickr.photos.licenses.getInfo ids
FRAME_H = 2200   # 1920 px frame + room for push-ins


def _key(name: str) -> str | None:
    return (os.environ.get(name) or "").strip() or None


def _get(url: str, **kw) -> requests.Response:
    timeout, headers = kw.pop("timeout", 60), {**UA, **kw.pop("headers", {})}
    for i in range(5):
        r = requests.get(url, timeout=timeout, headers=headers, **kw)
        if r.status_code not in (429, 503):
            return r
        wait = r.headers.get("Retry-After", "")
        time.sleep(max(int(wait) if wait.isdigit() and int(wait) < 600 else 0, min(20 * 2 ** i, 240)))
    return r


# ---------- Flickr ----------
def _flickr(method: str, **params) -> dict:
    r = _get("https://api.flickr.com/services/rest/", params={
        "method": method, "api_key": _key("FLICKR_API_KEY"), "format": "json", "nojsoncallback": 1, **params})
    r.raise_for_status()
    d = r.json()
    if d.get("stat") != "ok":
        raise RuntimeError(f"Flickr {method}: {d.get('message')}")
    return d


def _flickr_best(sizes: list[dict]) -> dict:
    """Smallest size that fills the frame, else the largest available."""
    sizes = sorted(sizes, key=lambda s: int(s["height"]) * int(s["width"]))
    for s in sizes:
        if int(s["height"]) >= FRAME_H and int(s["width"]) >= 1240:
            return s
    return sizes[-1]


def flickr_item(pid: str) -> dict:
    info = _flickr("flickr.photos.getInfo", photo_id=pid)["photo"]
    lic = FLICKR_OK.get(str(info["license"]))
    if not lic:
        raise ValueError(f"flickr:{pid}: licence id {info['license']} is not on the allowed list")
    best = _flickr_best(_flickr("flickr.photos.getSizes", photo_id=pid)["sizes"]["size"])
    owner = info["owner"].get("realname") or info["owner"].get("username")
    return {"title": info["title"]["_content"], "url": best["source"], "width": int(best["width"]),
            "height": int(best["height"]), "page": f"https://www.flickr.com/photos/{info['owner']['nsid']}/{pid}",
            "author": owner, "license": lic, "source": "flickr"}


def flickr_search(q: str, n: int = 15) -> list[dict]:
    d = _flickr("flickr.photos.search", text=q, license=",".join(FLICKR_OK), sort="relevance", content_type=1,
                media="photos", per_page=n, extras="url_o,url_k,url_h,url_m,owner_name,license")
    out = []
    for p in d["photos"]["photo"]:
        for k in ("o", "k", "h"):
            if p.get(f"url_{k}"):
                out.append({"ref": f"flickr:{p['id']}", "title": p.get("title", ""), "width": int(p[f"width_{k}"]),
                            "height": int(p[f"height_{k}"]), "license": FLICKR_OK.get(str(p["license"]), "?"),
                            "author": p.get("ownername", ""), "page": f"https://www.flickr.com/photos/{p['owner']}/{p['id']}",
                            "thumb": p.get("url_m")})
                break
    return out


# ---------- Pexels ----------
def _pexels(path: str, **params) -> dict:
    r = _get(f"https://api.pexels.com/v1/{path}", params=params, headers={"Authorization": _key("PEXELS_API_KEY")})
    r.raise_for_status()
    return r.json()


def pexels_item(pid: str) -> dict:
    p = _pexels(f"photos/{pid}")
    w, h = p["width"], p["height"]
    url = p["src"]["original"]
    if h > FRAME_H * 1.6:   # Pexels resizes on the fly: ask for just enough
        url += f"?auto=compress&cs=tinysrgb&h={FRAME_H}"
        w, h = round(w * FRAME_H / h), FRAME_H
    return {"title": p.get("alt") or f"Pexels {pid}", "url": url, "width": w, "height": h, "page": p["url"],
            "author": p["photographer"], "license": "Pexels License", "source": "pexels"}


def pexels_search(q: str, n: int = 15) -> list[dict]:
    d = _pexels("search", query=q, per_page=n)
    return [{"ref": f"pexels:{p['id']}", "title": p.get("alt", ""), "width": p["width"], "height": p["height"],
             "license": "Pexels License", "author": p["photographer"], "page": p["url"], "thumb": p["src"]["medium"]} for p in d["photos"]]


# ---------- Unsplash ----------
def _unsplash(path: str, **params) -> dict:
    r = _get(f"https://api.unsplash.com/{path}", params=params,
             headers={"Authorization": f"Client-ID {_key('UNSPLASH_ACCESS_KEY')}", "Accept-Version": "v1"})
    r.raise_for_status()
    return r.json()


def unsplash_item(pid: str) -> dict:
    p = _unsplash(f"photos/{pid}")
    w, h = p["width"], p["height"]
    url = p["urls"]["raw"] + f"&fm=jpg&q=88&h={min(h, FRAME_H)}"
    return {"title": p.get("alt_description") or f"Unsplash {pid}", "url": url, "width": round(w * min(h, FRAME_H) / h),
            "height": min(h, FRAME_H), "page": p["links"]["html"], "author": p["user"]["name"],
            "license": "Unsplash License", "source": "unsplash", "track": p["links"]["download_location"]}


def unsplash_search(q: str, n: int = 15) -> list[dict]:
    d = _unsplash("search/photos", query=q, per_page=n)
    return [{"ref": f"unsplash:{p['id']}", "title": p.get("alt_description") or "", "width": p["width"],
             "height": p["height"], "license": "Unsplash License", "author": p["user"]["name"],
             "page": p["links"]["html"], "thumb": p["urls"]["small"]} for p in d["results"]]


# ---------- Commons ----------
def commons_search(q: str, n: int = 15) -> list[dict]:
    return [{"ref": it["title"], "title": it["description"][:60], "width": it.get("width", 0),
             "height": it.get("height", 0), "license": it["license"], "author": it["author"], "page": it["page"],
             "thumb": commons._thumb(it["orig"], it.get("width", 0), 330)}
            for it in commons.search(q, limit=n, min_width=0)]


SOURCES = {  # name: (env key or None, search, item)
    "commons": (None, commons_search, None),
    "flickr": ("FLICKR_API_KEY", flickr_search, flickr_item),
    "pexels": ("PEXELS_API_KEY", pexels_search, pexels_item),
    "unsplash": ("UNSPLASH_ACCESS_KEY", unsplash_search, unsplash_item),
}


def fetch(ref: str, dest: Path) -> dict:
    """Download one photo reference to dest (jpg) and return its credit record."""
    src, _, pid = ref.partition(":")
    if src in SOURCES and src != "commons":
        key = SOURCES[src][0]
        if not _key(key):
            raise RuntimeError(f"{ref}: needs {key} (a free key; see docs/07-pipeline.md)")
        item = SOURCES[src][2](pid)
        r = _get(item["url"], timeout=120)
        r.raise_for_status()
        if item.get("track"):   # Unsplash API terms: report each download
            _unsplash(item.pop("track").split("api.unsplash.com/", 1)[1])
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(r.content)
    else:
        item = commons.by_title(ref)
        commons.download(item, dest)
        item["source"] = "commons"
    return {k: item.get(k) for k in ("title", "page", "author", "license", "url", "source")}


FALLBACK = {"unsplash"}   # owner: use Unsplash sparingly (its guidelines discourage automated use; 50 req/h)


def search(q: str, min_height: int = 0, enough: int = 4) -> list[dict]:
    """Commons (and any other open source) first; fallback sources only when fewer than
    `enough` results are tall enough to fill the frame."""
    out = []
    for name, (key, fn, _) in sorted(SOURCES.items(), key=lambda kv: kv[0] in FALLBACK):
        if name in FALLBACK and sum(r["height"] >= max(min_height, 1900) for r in out) >= enough:
            continue
        if key and not _key(key):
            print(f"({name}: skipped, no {key})")
            continue
        try:
            out += [dict(r, source=name) for r in fn(q)]
        except Exception as e:   # one platform down shouldn't stop the search
            print(f"({name}: {e})")
    out = [r for r in out if r["height"] >= min_height]
    return sorted(out, key=lambda r: -min(r["height"], r["width"] * 1920 / 1080))


def scout(ep_path: Path, per: int = 8) -> Path:
    """For each photos_wanted entry not yet in photos:, search every platform and write a
    contact sheet + list to review/<id>/photos/ so a person (or Claude) can pick by eye."""
    import yaml
    from PIL import Image, ImageDraw, ImageFont
    ep = yaml.safe_load(ep_path.read_text())
    out = ROOT / "review" / ep["id"] / "photos"
    out.mkdir(parents=True, exist_ok=True)
    md = [f"# Photo candidates for {ep['id']}-{ep['slug']}", ""]
    for name, want in (ep.get("photos_wanted") or {}).items():
        if name in (ep.get("photos") or {}):
            continue
        rows = [r for r in search(want["q"]) if r.get("thumb")][:per]
        md += [f"## {name}: {want.get('need', '')}", f"query: `{want['q']}`", ""]
        tiles = []
        for k, r in enumerate(rows):
            md.append(f"{k + 1}. `{r['ref']}` {r['width']}x{r['height']} · {r['license']} · {r['author'][:40]} · {r['page']}")
            try:
                resp = _get(r["thumb"], timeout=60)
                if resp.status_code != 200 or not resp.headers.get("content-type", "").startswith("image/"):
                    raise RuntimeError(f"HTTP {resp.status_code} {resp.headers.get('content-type', '')}")
                im = Image.open(__import__("io").BytesIO(resp.content)).convert("RGB")
                im.thumbnail((300, 400))
                tile = Image.new("RGB", (300, 430), (20, 20, 24))
                tile.paste(im, ((300 - im.width) // 2, (400 - im.height) // 2))
                ImageDraw.Draw(tile).text((6, 408), f"{k + 1} {r['source']} {r['width']}x{r['height']}", fill=(255, 220, 120),
                                          font=ImageFont.load_default())
                tiles.append(tile)
            except Exception as e:
                md.append(f"   (thumbnail failed: {e})")
            time.sleep(4 if r["source"] == "commons" else 1)
        if tiles:
            sheet = Image.new("RGB", (300 * min(4, len(tiles)), 430 * ((len(tiles) + 3) // 4)), (0, 0, 0))
            for k, tile in enumerate(tiles):
                sheet.paste(tile, (300 * (k % 4), 430 * (k // 4)))
            sheet.save(out / f"{name}.jpg", quality=82)
            md.append(f"\n![{name}]({name}.jpg)")
        md.append("")
    (out / "README.md").write_text("\n".join(md))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["search", "scout"])
    ap.add_argument("query", nargs="+", help="search words, or an episode YAML for scout")
    ap.add_argument("--min-height", type=int, default=0)
    a = ap.parse_args()
    if a.cmd == "scout":
        for q in a.query:
            print("candidates:", scout(Path(q)))
        raise SystemExit
    for r in search(" ".join(a.query), a.min_height):
        print(f"{r['width']:>5}x{r['height']:<5} {r['source']:8} {r['license'][:16]:16} {r['ref'][:48]:48} {r['title'][:50]}")
        print(f"{'':12}{r['page']}")
