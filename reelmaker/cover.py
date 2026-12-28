"""Cover (thumbnail) for a reel: one 1080x1920 JPEG per episode, for the YouTube Shorts thumbnail and the
Instagram Reel cover. Design and evidence: docs/18-thumbnails.md.

What it draws (all from style/stylesheet.yaml, read-only):
  - one real photo, full bleed, cropped around `focus` (the subject's centre, 0-1 of the photo)
  - one short question or claim, 3-6 words, in the headline font, one key word in the episode's accent colour
  - a small kicker (the place) above it
  - a truth label when the picture is not a photo (legend art / AI reconstruction), per the visual truth code

Where the text sits: inside every crop the platforms make of a 9:16 cover:
  - Instagram feed: centre 1:1 (y 420-1500); profile grid: centre 3:4 (y 240-1680)
  - YouTube Shorts player UI: title and buttons over the bottom ~22% and the right edge
  - the Home "Shorts" shelf shows the cover at ~200 px wide, so the words must be huge
So the text block lives in y 430-900 and the subject in the middle. `python -m reelmaker.cover --sheet` adds
a review sheet with the crops and a shelf-size copy.

Episode YAML (optional; defaults are derived from the episode when it is missing):
  cover:
    text: "Why *no front doors*?"   # 3-6 words; *stars* mark the accent word(s); must match a claim
    image: village                    # a key of photos: (default: the hook shot's image)
    focus: [0.5, 0.55]                # where the subject is in the photo (x, y), default centre
    kicker: "SHANI SHINGNAPUR"        # default: the hook shot's kicker
    color: subject                    # subject | sacred | pivot | emph (default: the hook shot's colour)
    file: reels3d/sea/cover.jpg       # a picture from this repo instead of a photo (3D reels)
    kind: photo                       # photo | legend | ai  (legend/ai add the truth label)
  A finished cover (1080x1920, words included) saved as covers/<id>.jpg replaces all of this (docs/18, section 9).

  python -m reelmaker.cover episodes/0051-*.yaml [--sheet] [--out DIR]
  python -m reelmaker.cover set-youtube [ID ...]   set the cover as the YouTube thumbnail of every uploaded
        Short that has none yet (all of them when no ID is given), once YouTube has finished processing it.
        Writes status/covers/<id>.jpg (public in the repo: Instagram's cover_url reads it) and
        status/covers.json. Workflow: .github/workflows/covers-set.yml (owner OK Dec 11).
"""
import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
W, H = 1080, 1920
TEXT_TOP, TEXT_BOTTOM = 430, 900          # inside the 1:1 feed crop and clear of the Shorts UI
SIDE = 70
STYLE = yaml.safe_load((ROOT / "style" / "stylesheet.yaml").read_text())
C = STYLE["colors"]
ACCENT = {"subject": C["accent_subject"], "sacred": C["sacred_gold"], "pivot": C["pivot_orange"],
          "emph": C["accent_emph"]}
TRUTH_LABEL = {"legend": "LEGEND", "ai": "AI RECONSTRUCTION"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def font(name: str, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def spec(ep: dict) -> dict:
    """The cover settings for an episode, with defaults from its hook shot and title."""
    shots = ep.get("shots") or []
    hook = next((s for s in shots if s.get("image")), {})
    top = (shots[0].get("top") if shots else None) or {}
    c = dict(ep.get("cover") or {})
    if not c.get("text"):
        t = re.sub(r"\s*#\w+", "", ep.get("upload_title") or "").strip()
        hook_line = f'{top.get("kicker", "")} *{top.get("head", "")}*'.strip()
        if len(t.split()) <= 6 or not top.get("head"):
            c["text"] = t
        else:   # the hook's own two-part line ("A HANGING" + "PILLAR?"), written to be read in one glance
            c["text"] = hook_line
    c.setdefault("image", hook.get("image"))
    c.setdefault("kicker", "")   # the default line already uses the hook's kicker; a place name goes in cover.kicker
    c.setdefault("color", top.get("color") or "emph")
    c.setdefault("focus", [0.5, 0.5])
    c.setdefault("kind", "photo")
    return c


def lint(c: dict) -> list[str]:
    """Rules from docs/18-thumbnails.md. Returns problems (empty = fine)."""
    words = re.sub(r"[*?!.,:']", " ", c["text"]).split()
    out = []
    if not 2 <= len(words) <= 7:
        out.append(f"cover text has {len(words)} words; use 3-6 (write a cover: line)")
    if EMOJI.search(c["text"]):
        out.append("no emoji on the cover")
    if c["text"].count("!") > 1:
        out.append("no shouting: at most one '!'")
    if c["kind"] not in ("photo", "legend", "ai"):
        out.append("kind must be photo, legend or ai")
    return out


def _photo(ep: dict, key: str, cache: Path) -> Image.Image:
    own = (ep.get("cover") or {}).get("file")   # a picture kept in this repo (3D reels have no photos)
    if own:
        return Image.open(ROOT / own).convert("RGB")
    ref = (ep.get("photos") or {}).get(key)
    if not ref:
        raise LookupError(f"{ep['id']}: no photo for cover image '{key}'")
    dest = cache / f"{ep['id']}-{key}.jpg"
    if not dest.exists():
        from reelmaker import photos
        photos.fetch(ref, dest)
    return Image.open(dest).convert("RGB")


def _finished(ep: dict) -> Image.Image | None:
    """A cover that is already complete (words included), used exactly as it is: `covers/<id>.jpg`, or
    `cover-final.jpg` next to cover.file."""
    own = (ep.get("cover") or {}).get("file")
    f = ROOT / "covers" / f"{ep['id']}.jpg"
    if not f.exists() and own:
        f = (ROOT / own).with_name("cover-final.jpg")
    if not f.exists():
        return None
    im = Image.open(f).convert("RGB")
    if im.size != (W, H):
        raise ValueError(f"{f.relative_to(ROOT)} is {im.size}, not {W}x{H}")
    return im


def _fill(im: Image.Image, focus) -> Image.Image:
    """Scale to cover 1080x1920 and crop around the focus point."""
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    fx, fy = focus
    x = min(max(round(fx * im.width - W / 2), 0), im.width - W)
    y = min(max(round(fy * im.height - H / 2), 0), im.height - H)
    return im.crop((x, y, x + W, y + H))


def _shade(im: Image.Image) -> Image.Image:
    """Darken behind the text (top) and under the platform UI (bottom); keep the middle bright."""
    m = Image.new("L", (1, H))
    for y in range(H):
        if y < TEXT_BOTTOM + 220:
            a = 185 * (1 - max(0, y - 330) / (TEXT_BOTTOM + 220 - 330)) ** 1.2 if y > 330 else 185
        elif y > 1450:
            a = 120 * ((y - 1450) / (H - 1450)) ** 1.6
        else:
            a = 0
        m.putpixel((0, y), int(a))
    black = Image.new("RGB", (W, H), "#000000")
    return Image.composite(black, im, m.resize((W, H)))


def _lines(words: list[tuple[str, bool]], f, width: int) -> list[list[tuple[str, bool]]]:
    lines, cur = [], []
    for w in words:
        trial = " ".join(x for x, _ in cur + [w])
        if cur and f.getlength(trial) > width:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    return lines + ([cur] if cur else [])


def _words(text: str) -> list[tuple[str, bool]]:
    out, hot = [], False
    text = text.replace("→", " TO ").replace("–", "-").replace("—", "-")   # glyphs Bebas Neue lacks
    for tok in text.upper().split():
        start, end = tok.startswith("*"), tok.endswith("*") or tok.endswith("*?") or tok.endswith("*!")
        hot = hot or start
        out.append((tok.replace("*", ""), hot))
        if end:
            hot = False
    if out and not any(h for _, h in out):   # no *stars*: the last word carries the accent
        out[-1] = (out[-1][0], True)
    return out


def render(ep: dict, cache: Path) -> Image.Image:
    done = _finished(ep)
    if done:
        return done
    c = spec(ep)
    im = _fill(_photo(ep, c["image"], cache), c["focus"])
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.06)
    im = _shade(im)
    d = ImageDraw.Draw(im)
    accent = ACCENT.get(c["color"], C["accent_emph"])

    # headline: the biggest size that fits in at most 3 lines (2 preferred) inside the text band
    words = _words(c["text"])
    for size in range(230, 110, -6):
        f = font("BebasNeue-Regular.ttf", size)
        lines = _lines(words, f, W - 2 * SIDE)
        lh = int(size * 0.98)
        if len(lines) <= (2 if size > 170 else 3) and len(lines) * lh <= TEXT_BOTTOM - TEXT_TOP - 70:
            break
    kick = (c.get("kicker") or "").upper()
    fk = font("Montserrat-VF.ttf", 40, 700)
    y = TEXT_TOP
    if kick:
        tw = d.textlength(kick, font=fk) + 0.18 * 40 * len(kick)
        x = (W - tw) / 2
        for ch in kick:   # letter-spaced, as the kicker style
            d.text((x, y), ch, font=fk, fill=C["ink"], stroke_width=3, stroke_fill="#000000")
            x += d.textlength(ch, font=fk) + 0.18 * 40
        y += 70
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    placed = []
    for ln in lines:
        lw = f.getlength(" ".join(w for w, _ in ln))
        x = (W - lw) / 2
        for w, hot in ln:
            placed.append((x, y, w, hot))
            gd.text((x, y + 8), w, font=f, fill=(0, 0, 0, 200))
            x += f.getlength(w + " ")
        y += lh
    im.paste(Image.new("RGB", (W, H), "#000000"), (0, 0), glow.filter(ImageFilter.GaussianBlur(14)).split()[3])
    d = ImageDraw.Draw(im)
    for x, yy, w, hot in placed:
        d.text((x, yy), w, font=f, fill=accent if hot else C["ink"], stroke_width=max(4, size // 36), stroke_fill="#000000")

    label = TRUTH_LABEL.get(c["kind"])
    if label:   # visual truth code: the picture is not a photograph
        fl = font("Montserrat-VF.ttf", 30, 800)
        tw = d.textlength(label, font=fl)
        bx, by = (W - tw) / 2 - 18, y + 18
        d.rounded_rectangle((bx, by, bx + tw + 36, by + 50), 10, fill=(0, 0, 0))
        d.text((bx + 18, by + 8), label, font=fl, fill=C["sacred_gold"])
    return im


def sheet(cover: Image.Image, ep: dict) -> Image.Image:
    """Review sheet: full 9:16, IG grid 3:4, IG feed 1:1, the Shorts UI overlay, and shelf size."""
    h = 640
    full = cover.resize((360, h))
    grid = cover.crop((0, 240, W, 1680)).resize((480, h))
    feed = cover.crop((0, 420, W, 1500)).resize((h, h))
    ui = cover.copy()
    ud = ImageDraw.Draw(ui, "RGBA")   # rough Shorts player chrome: title/channel at the bottom, buttons on the right
    ud.rectangle((0, 1500, W, H), fill=(0, 0, 0, 90))
    ud.rectangle((40, 1560, 760, 1600), fill=(255, 255, 255, 170))
    ud.rectangle((40, 1630, 560, 1660), fill=(255, 255, 255, 120))
    for i in range(5):
        ud.ellipse((950, 980 + i * 140, 1040, 1070 + i * 140), fill=(255, 255, 255, 150))
    ui = ui.resize((360, h))
    shelf = cover.resize((180, 320))
    out = Image.new("RGB", (360 + 480 + h + 360 + 180 + 6 * 20, h + 70), "#111111")
    d = ImageDraw.Draw(out)
    x = 20
    for img, lab in ((full, "9:16 cover"), (grid, "IG grid 3:4"), (feed, "IG feed 1:1"), (ui, "Shorts player UI"),
                     (shelf, "Home shelf size")):
        out.paste(img, (x, 20))
        d.text((x, h + 32), lab, fill="#dddddd", font=font("Montserrat-VF.ttf", 24, 600))
        x += img.width + 20
    d.text((x - 180 - 20, 360), f"{ep['id']}\n{spec(ep)['text']}", fill="#aaaaaa", font=font("Montserrat-VF.ttf", 20, 500))
    return out


STATE = ROOT / "status" / "covers.json"
STORE = ROOT / "status" / "covers"
RAW = "https://raw.githubusercontent.com/ANANT0419/reelmaker/main/status/covers/{}.jpg"


def public_url(eid: str) -> str | None:
    """Public URL of an episode's cover (for Instagram's cover_url), if one has been made and pushed."""
    return RAW.format(eid) if (STORE / f"{eid}.jpg").exists() else None


def _episode(eid: str) -> Path | None:
    return next((ROOT / "episodes").glob(f"{eid}-*.yaml"), None)


def make(eid: str) -> Path:
    """Render status/covers/<id>.jpg (9:16, under 2 MB, within Instagram's 8 MB and YouTube's limits)."""
    ep = yaml.safe_load(_episode(eid).read_text())
    for prob in lint(spec(ep)):
        print(f"{eid}: {prob}")
    STORE.mkdir(parents=True, exist_ok=True)
    f = STORE / f"{eid}.jpg"
    render(ep, ROOT / "work" / "cover-photos").save(f, quality=86, optimize=True, progressive=True)
    return f


def set_youtube(ids: list[str]) -> int:
    import requests
    from reelmaker.upload import yt_token
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    todo = {}
    for f in sorted((ROOT / "episodes" / "uploads").glob("*.json")):
        vid = (json.loads(f.read_text()).get("youtube") or {}).get("id")
        if vid and (f.stem in ids if ids else not (state.get(f.stem) or {}).get("set_at")) and _episode(f.stem):
            todo[f.stem] = vid
    if not todo:
        print("covers: nothing to do"); return 0
    tok = yt_token()
    H = {"Authorization": f"Bearer {tok}"}
    proc = {}
    vids = list(todo.values())
    for i in range(0, len(vids), 50):
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, timeout=30,
                         params={"part": "processingDetails", "id": ",".join(vids[i:i + 50])})
        r.raise_for_status()
        proc |= {it["id"]: (it.get("processingDetails") or {}).get("processingStatus") for it in r.json().get("items", [])}
    bad = 0
    for eid, vid in todo.items():
        if proc.get(vid) != "succeeded":   # YouTube: set a Short's thumbnail only after processing succeeded
            print(f"{eid}: processing {proc.get(vid) or 'unknown'}; later"); continue
        try:
            f = make(eid)
        except Exception as e:
            print(f"{eid}: cover failed: {e}"); bad += 1; continue
        r = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set", timeout=120,
                          params={"videoId": vid}, headers={**H, "Content-Type": "image/jpeg"}, data=f.read_bytes())
        rec = state.setdefault(eid, {})
        rec |= {"video": vid, "text": spec(yaml.safe_load(_episode(eid).read_text()))["text"]}
        if r.ok:
            rec["set_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"); rec.pop("error", None)
            print(f"{eid}: thumbnail set ({vid})")
        else:
            err = (r.json().get("error") or {}) if r.headers.get("content-type", "").startswith("application/json") else {}
            rec["error"] = f"{r.status_code} {err.get('message', r.text[:160])}"
            print(f"{eid}: thumbnail NOT set: {rec['error']}")
            bad += 1
            if r.status_code == 403:   # unverified channel or the daily custom-thumbnail limit: stop for today
                print("covers: 403 from YouTube (channel not phone-verified, or the daily thumbnail limit); stopping")
                break
        time.sleep(2)
    STATE.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    return 1 if bad else 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "set-youtube":
        return set_youtube([a for a in sys.argv[2:] if re.fullmatch(r"\d{4}", a)])
    ap = argparse.ArgumentParser()
    ap.add_argument("episodes", nargs="+")
    ap.add_argument("--out", default=str(ROOT / "out" / "covers"))
    ap.add_argument("--sheet", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cache = ROOT / "work" / "cover-photos"
    bad = 0
    for p in a.episodes:
        ep = yaml.safe_load(Path(p).read_text())
        c = spec(ep)
        for prob in lint(c):
            print(f"{ep['id']}: {prob}")
        try:
            im = render(ep, cache)
        except Exception as e:   # one bad episode doesn't stop the rest
            print(f"{ep['id']}: cover failed: {e}")
            bad += 1
            continue
        f = out / f"{ep['id']}.jpg"
        im.save(f, quality=90, optimize=True, progressive=True)
        if a.sheet:
            sheet(im, ep).save(out / f"{ep['id']}-sheet.jpg", quality=85)
        print(f"{ep['id']}: {f.relative_to(ROOT) if f.is_relative_to(ROOT) else f}  \"{c['text']}\"  ({f.stat().st_size // 1024} KB)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
