"""Photo scouting: candidates for each `photos_wanted` entry, ranked, with a suggested pick (module 3).

    python -m reelmaker.scout episodes/0018-gobekli-tepe.yaml

For each wanted photo not yet in `photos:`:
  1. Exact place first: Wikidata gives the place's own Commons category (P373); Commons is searched
     inside it (deepcat), so "Lake Nasser" no longer returns fish.
  2. Then every open source in photos.SOURCES (Commons, museums, Library of Congress, Openverse, …).
  3. Near-duplicates are dropped (difference hash), also across the episode's other shots.
  4. If open_clip is installed (the Mac runner installs it), each thumbnail is scored against the `need:`
     text; resolution and portrait fit add a little. Without it, the order is: exact place, then size.
Writes review/<id>/photos/: README.md (ranked list, ★ = suggested), <name>.jpg contact sheets, and
suggested.yaml (name: ref) to copy into `photos:` after a look.

This file only makes review material, so it is outside the render fingerprint (reelmaker/master.py).
"""
from __future__ import annotations

import argparse
import io
import time
from pathlib import Path

from reelmaker import photos, sources

ROOT = Path(__file__).resolve().parent.parent


# ---------- images ----------
def _thumb(url: str):
    from PIL import Image
    r = photos._get(url, timeout=60)
    if r.status_code != 200 or not r.headers.get("content-type", "").startswith("image/"):
        raise RuntimeError(f"HTTP {r.status_code} {r.headers.get('content-type', '')}")
    return Image.open(io.BytesIO(r.content)).convert("RGB")


def dhash(im, size: int = 8) -> int:
    g = im.convert("L").resize((size + 1, size))
    px = list(g.getdata())
    bits = 0
    for y in range(size):
        for x in range(size):
            bits = bits << 1 | (px[y * (size + 1) + x] > px[y * (size + 1) + x + 1])
    return bits


def near(a: int, b: int, max_bits: int = 6) -> bool:
    return bin(a ^ b).count("1") <= max_bits


# ---------- CLIP (optional) ----------
_clip: dict = {}


def clip_scores(text: str, ims: list) -> list[float] | None:
    try:
        import open_clip
        import torch
    except ImportError:
        return None
    if not _clip:
        model, _, prep = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
        _clip.update(model=model.eval(), prep=prep, tok=open_clip.get_tokenizer("ViT-B-32"))
    m = _clip["model"]
    with torch.no_grad():
        t = m.encode_text(_clip["tok"]([text]))
        t = t / t.norm(dim=-1, keepdim=True)
        x = torch.stack([_clip["prep"](im) for im in ims])
        v = m.encode_image(x)
        v = v / v.norm(dim=-1, keepdim=True)
        return (v @ t.T).squeeze(1).tolist()


# ---------- candidates ----------
def place_candidates(q: str, n: int = 12) -> tuple[str | None, list[dict]]:
    cat = sources.commons_category(q)
    if not cat:
        return None, []
    rest = " ".join(w for w in q.split() if w.lower() not in cat.lower())
    try:
        rows = photos.commons_search(f'deepcat:"{cat}" {rest}'.strip(), n)
        if len(rows) < 4 and rest:   # the extra words were too narrow: the whole category
            rows += photos.commons_search(f'deepcat:"{cat}"', n)
    except Exception as e:
        print(f"(commons category {cat}: {e})")
        return cat, []
    return cat, [dict(r, source="commons", place=True) for r in rows]


def fit_bonus(r: dict) -> float:
    w, h = r.get("width") or 0, r.get("height") or 0
    if not h:
        return 0.0   # museums don't say; don't punish
    b = 0.02 if h >= 1900 else -0.03
    return b + (0.01 if h >= w else 0.0)   # portrait-friendly


def rank(want: dict, rows: list[dict], seen: list[int], per: int) -> list[tuple[dict, object, float]]:
    out, hashes = [], []
    for r in rows:
        if len(out) >= per * 2:
            break
        try:
            im = _thumb(r["thumb"])
        except Exception as e:
            print(f"   (thumbnail {r['ref']}: {e})")
            continue
        h = dhash(im)
        if any(near(h, s) for s in hashes + seen):
            continue
        hashes.append(h)
        out.append((r, im, h))
        time.sleep(2 if r["source"] == "commons" else 0.5)
    scores = clip_scores(f"a photo of {want.get('need') or want['q']}", [im for _, im, _ in out]) if out else None
    ranked = []
    for k, (r, im, h) in enumerate(out):
        s = (scores[k] if scores else 0.0) + fit_bonus(r) + (0.03 if r.get("place") else 0.0)
        ranked.append((r, im, s, h))
    if not scores:   # no CLIP: keep exact-place first, then the size order photos.search gave
        ranked.sort(key=lambda t: (not t[0].get("place"),))
    else:
        ranked.sort(key=lambda t: -t[2])
    return ranked[:per]


def sheet(tiles: list, path: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont
    cells = []
    for k, (r, im, s, _) in enumerate(tiles):
        im = im.copy()
        im.thumbnail((300, 400))
        tile = Image.new("RGB", (300, 430), (20, 20, 24))
        tile.paste(im, ((300 - im.width) // 2, (400 - im.height) // 2))
        mark = "★ " if k == 0 else ""
        size = f"{r['width']}x{r['height']}" if r.get("height") else "size ?"
        ImageDraw.Draw(tile).text((6, 408), f"{mark}{k + 1} {r['source']} {size} {s:+.2f}", fill=(255, 220, 120),
                                  font=ImageFont.load_default())
        cells.append(tile)
    out = Image.new("RGB", (300 * min(4, len(cells)), 430 * ((len(cells) + 3) // 4)), (0, 0, 0))
    for k, tile in enumerate(cells):
        out.paste(tile, (300 * (k % 4), 430 * (k // 4)))
    out.save(path, quality=82)


def scout(ep_path: Path, per: int = 8) -> Path:
    import yaml
    ep = yaml.safe_load(ep_path.read_text())
    out = ROOT / "review" / ep["id"] / "photos"
    out.mkdir(parents=True, exist_ok=True)
    md = [f"# Photo candidates for {ep['id']}-{ep['slug']}", "",
          "★ = suggested (best score). Scores: CLIP match to `need:` + small bonus for size, portrait fit and "
          "the exact place's Commons category. Check every pick by eye; copy from suggested.yaml into `photos:`.", ""]
    suggested, seen = {}, []
    for name, want in (ep.get("photos_wanted") or {}).items():
        if name in (ep.get("photos") or {}):
            continue
        cat, rows = place_candidates(want["q"])
        refs = {r["ref"] for r in rows}
        rows += [r for r in photos.search(want["q"]) if r.get("thumb") and r["ref"] not in refs]
        tiles = rank(want, [r for r in rows if r.get("thumb")], seen, per)
        md += [f"## {name}: {want.get('need', '')}",
               f"query: `{want['q']}`" + (f" · place category: `{cat}`" if cat else ""), ""]
        for k, (r, _, s, h) in enumerate(tiles):
            size = f"{r['width']}x{r['height']}" if r.get("height") else "size ?"
            md.append(f"{k + 1}. {'★ ' if k == 0 else ''}`{r['ref']}` {size} · {r['license']} · "
                      f"{(r.get('author') or '')[:40]} · score {s:+.2f} · {r['page']}")
        if tiles:
            sheet(tiles, out / f"{name}.jpg")
            md.append(f"\n![{name}]({name}.jpg)")
            suggested[name] = tiles[0][0]["ref"]
            seen.append(tiles[0][3])
        else:
            md.append("(nothing found: try another `q:`)")
        md.append("")
    (out / "README.md").write_text("\n".join(md))
    (out / "suggested.yaml").write_text(yaml.safe_dump({"photos": suggested}, allow_unicode=True, sort_keys=False))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episodes", nargs="+", type=Path)
    ap.add_argument("--per", type=int, default=8)
    a = ap.parse_args()
    for p in a.episodes:
        print("candidates:", scout(p, a.per))
