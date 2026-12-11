"""YouTube channel banners for "Anant Garg": original generative art from code (numpy + Pillow), no images used.
2560x1440 PNG; everything important inside the 1546x423 centre safe area (YouTube's text-and-logo area).
  python make.py OUTDIR FONTDIR
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2560, 1440
SAFE = (W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2   # 507, 508, 2053, 931
NAME = "Anant Garg"
OUT = Path(sys.argv[1]); FONTS = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)


def fbm(h, w, seed, base=6, octaves=5, gain=0.5):
    """Smooth fractal noise in [0,1] from upsampled random grids (no external libs)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = base * 2 ** o
        g = rng.random((max(2, round(n * h / w)) + 1, n + 1)).astype(np.float32)
        up = np.asarray(Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC))
        acc += amp * up; tot += amp; amp *= gain
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)


def lerp_colors(t, stops):
    """t: array in [0,1]; stops: [(pos, (r,g,b)), ...] -> HxWx3 float."""
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,), np.float32)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (t >= p0) & (t <= p1)
        k = ((t - p0) / max(p1 - p0, 1e-6))[..., None]
        out[m] = (np.array(c0) * (1 - k) + np.array(c1) * k)[m]
    return out


def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def grain(img, amount=4, seed=1):
    a = np.asarray(img).astype(np.float32)
    a += np.random.default_rng(seed).normal(0, amount, a.shape[:2])[..., None]
    return to_img(a)


def font(name, size, wght=None):
    f = ImageFont.truetype(str(name), size)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


def name_text(img, fnt, color, tracking=0.0, y=None, shadow=None, glow=None, upper=False):
    """Centre the name in the safe area, letter-spaced by tracking (em)."""
    text = NAME.upper() if upper else NAME
    d = ImageDraw.Draw(img)
    size = fnt.size
    widths = [d.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * size * (len(text) - 1)
    x = (W - total) / 2
    asc, desc = fnt.getmetrics()
    y = (H - (asc - desc * 0.3)) / 2 if y is None else y
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    xx = x
    for ch, w in zip(text, widths):
        ld.text((xx, y), ch, font=fnt, fill=color)
        xx += w + tracking * size
    if glow:
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); g.paste(glow, (0, 0), layer)
        img.paste(g.filter(ImageFilter.GaussianBlur(28)), (0, 0), g.filter(ImageFilter.GaussianBlur(28)))
    if shadow:
        s = Image.new("RGBA", img.size, shadow); m = layer.split()[3].filter(ImageFilter.GaussianBlur(10))
        img.paste(s, (0, 6), m.point(lambda v: v * 0.5))
    img.paste(layer, (0, 0), layer)
    return (x, y, x + total, y + asc)


# ---------------------------------------------------------------- 1. Flow: dusk gradient + flow-field lines
def flow():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = 0.65 * (xx / W) + 0.35 * (yy / H) + 0.12 * (fbm(H, W, 3, base=3, octaves=3) - 0.5)
    bg = lerp_colors(t, [(0, (14, 18, 44)), (0.38, (28, 52, 92)), (0.68, (52, 112, 128)), (1.0, (236, 170, 140))])
    img = to_img(bg).convert("RGBA")
    ang = fbm(360, 640, 11, base=2, octaves=3) * math.tau * 1.6
    rng = np.random.default_rng(5)
    lines = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lines)
    for i in range(5200):
        x, y = rng.uniform(-100, W + 100), rng.uniform(-100, H + 100)
        pts = [(x, y)]
        for _ in range(160):
            a = ang[int(np.clip(y / 4, 0, 359)), int(np.clip(x / 4, 0, 639))]
            x += math.cos(a) * 6; y += math.sin(a) * 6
            pts.append((x, y))
        warm = (x / W) * 0.6 + (y / H) * 0.4
        col = (int(170 + 85 * warm), int(200 + 30 * warm), int(235 - 40 * warm), rng.integers(10, 26))
        d.line(pts, fill=col, width=2)
    lines = lines.filter(ImageFilter.GaussianBlur(0.8))
    img.alpha_composite(lines)
    # a soft dark veil behind the name so it reads on every crop
    veil = Image.new("L", (W, H), 0); ImageDraw.Draw(veil).ellipse((700, 560, 1860, 880), fill=120)
    img.paste((10, 14, 34), (0, 0), veil.filter(ImageFilter.GaussianBlur(120)))
    img = grain(img.convert("RGB"), 3)
    return img, dict(fnt=font("/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf", 132), color=(246, 240, 236, 255),
                     tracking=0.30, upper=True, glow=(255, 220, 200, 110))


# ---------------------------------------------------------------- 2. Aurora: minimal night sky
def aurora():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sky = lerp_colors(yy / H, [(0, (3, 6, 16)), (0.55, (8, 16, 34)), (1.0, (16, 30, 52))])
    n1 = fbm(H, W, 21, base=4, octaves=4)
    streak = fbm(1, W, 22, base=90, octaves=3)[0]            # vertical curtain texture along x
    out = sky.copy()
    for k, (yc0, amp, fr, ph, col, th) in enumerate([
            (560, 120, 1.3, 0.4, (90, 255, 190), 230), (470, 90, 2.1, 2.0, (120, 170, 255), 170),
            (640, 70, 0.9, 4.1, (190, 120, 255), 140)]):
        yc = yc0 + amp * np.sin(xx / W * math.tau * fr + ph) + 60 * (n1 - 0.5)
        below = np.clip((yy - yc) / th, 0, None)
        above = np.clip((yc - yy) / 40, 0, None)
        inten = np.exp(-below * 2.2) * np.exp(-above ** 2) * (0.35 + 0.65 * streak[None, :] ** 1.5)
        inten *= 0.75 + 0.25 * np.sin(xx / W * math.tau * 3 + k)
        out += inten[..., None] * np.array(col, np.float32) * (0.55 if k else 0.8)
    img = to_img(out)
    # stars, fewer near the aurora
    rng = np.random.default_rng(7); d = ImageDraw.Draw(img)
    for _ in range(1400):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.95)
        b = rng.power(6) * 255
        r = 2.2 if b > 235 else 1.2
        d.ellipse((x - r, y - r, x + r, y + r), fill=(int(b), int(b), int(min(255, b + 20))))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    # low horizon: two soft dark hills
    hill = Image.new("L", (W, H), 0); hd = ImageDraw.Draw(hill)
    for base, amp, fr, ph in [(1290, 50, 1.1, 0.7), (1340, 35, 2.3, 2.4)]:
        pts = [(x, base - amp * math.sin(x / W * math.tau * fr + ph)) for x in range(0, W + 20, 20)]
        hd.polygon(pts + [(W, H), (0, H)], fill=255)
    img.paste((2, 4, 10), (0, 0), hill.filter(ImageFilter.GaussianBlur(2)))
    img = grain(img, 2.5)
    return img, dict(fnt=font(FONTS / "CormorantGaramond[wght].ttf", 190, 400), color=(240, 246, 255, 255),
                     tracking=0.06, glow=(140, 255, 210, 90))


# ---------------------------------------------------------------- 3. Ink wash: misty ridges on warm paper
def ink():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    paper = lerp_colors(yy / H, [(0, (243, 238, 228)), (1, (232, 226, 214))])
    paper += (fbm(H, W, 31, base=40, octaves=3)[..., None] - 0.5) * 10
    img = to_img(paper)
    # the sun: a quiet vermilion disc, off-centre right, inside the desktop band
    sun = Image.new("L", (W, H), 0); ImageDraw.Draw(sun).ellipse((1872, 556, 2012, 696), fill=235)
    img.paste((196, 62, 44), (0, 0), sun.filter(ImageFilter.GaussianBlur(1.5)))
    ridges = [(900, 160, 41, (150, 158, 166), 0.55), (1010, 170, 42, (110, 120, 132), 0.7),
              (1120, 190, 43, (70, 80, 94), 0.82), (1240, 160, 44, (38, 44, 54), 0.95)]
    for base, amp, seed, col, op in ridges:
        prof = fbm(1, W, seed, base=5, octaves=6)[0]
        prof2 = fbm(1, W, seed + 100, base=2, octaves=2)[0]
        top = base - amp * (0.65 * prof + 0.55 * prof2)
        mask = np.clip((yy - top[None, :]) / 6, 0, 1)
        fog = np.clip(1 - (yy - top[None, :]) / 260, 0.15, 1)      # ink fades downward into mist
        texture = 0.85 + 0.15 * fbm(H, W, seed + 7, base=60, octaves=2)
        a = mask * fog * texture * op
        arr = np.asarray(img).astype(np.float32)
        arr = arr * (1 - a[..., None]) + np.array(col, np.float32) * a[..., None]
        img = to_img(arr)
        # a band of mist above the next ridge
        mist = np.clip(1 - np.abs(yy - (top[None, :] + 120)) / 140, 0, 1) * 0.35
        arr = np.asarray(img).astype(np.float32)
        img = to_img(arr * (1 - mist[..., None]) + np.array((240, 236, 226), np.float32) * mist[..., None])
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    img = grain(img, 3)
    return img, dict(fnt=font(FONTS / "CormorantGaramond[wght].ttf", 180, 500), color=(34, 36, 42, 255),
                     tracking=0.04, y=575)


# ---------------------------------------------------------------- 4. Geometric light: glass shapes in soft light
def geo():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bg = lerp_colors((xx / W) * 0.8 + (yy / H) * 0.2, [(0, (12, 12, 22)), (0.5, (20, 18, 36)), (1, (12, 20, 30))])
    img = to_img(bg).convert("RGBA")
    rng = np.random.default_rng(9)
    pal = [(255, 140, 120), (120, 200, 255), (190, 150, 255), (110, 240, 210), (255, 210, 140)]
    for i in range(16):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        cx = rng.uniform(150, W - 150); cy = rng.uniform(200, H - 200)
        if SAFE[0] - 80 < cx < SAFE[2] + 80 and SAFE[1] - 40 < cy < SAFE[3] + 40 and rng.random() < 0.7:
            cy = rng.choice([rng.uniform(80, 420), rng.uniform(1020, 1380)])
        r = rng.uniform(120, 360); col = pal[i % len(pal)]
        kind = i % 3
        if kind == 0:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (int(rng.uniform(18, 42)),))
        else:
            n = 3 if kind == 1 else 4
            rot = rng.uniform(0, math.tau)
            pts = [(cx + r * math.cos(rot + k * math.tau / n), cy + r * math.sin(rot + k * math.tau / n)) for k in range(n)]
            d.polygon(pts, fill=col + (int(rng.uniform(16, 36)),), outline=col + (70,), width=2)
        layer = layer.filter(ImageFilter.GaussianBlur(float(rng.choice([1, 6, 14, 28]))))
        img.alpha_composite(layer)
    # thin light lines crossing, like refraction
    lines = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lines)
    for k in range(9):
        y0 = rng.uniform(0, H); slope = rng.uniform(-0.35, 0.35)
        ld.line([(0, y0), (W, y0 + slope * W)], fill=(255, 255, 255, 26), width=2)
    img.alpha_composite(lines.filter(ImageFilter.GaussianBlur(1)))
    veil = Image.new("L", (W, H), 0); ImageDraw.Draw(veil).rounded_rectangle((760, 600, 1800, 840), 120, fill=150)
    img.paste((12, 12, 22), (0, 0), veil.filter(ImageFilter.GaussianBlur(90)))
    img = grain(img.convert("RGB"), 3)
    return img, dict(fnt=font("/usr/share/fonts/opentype/inter/Inter-Light.otf", 120), color=(250, 248, 255, 255),
                     tracking=0.38, upper=True, glow=(200, 180, 255, 80))


def previews(img, name):
    """Sheet: TV (full), desktop band, tablet, mobile, and a channel-page mock with a round profile photo."""
    def band(w):
        return img.crop(((W - w) // 2, SAFE[1], (W + w) // 2, SAFE[3]))
    tv = img.resize((960, 540))
    desk, tab, mob = band(2560).resize((960, 159)), band(1855).resize((696, 159)), band(1546).resize((580, 159))
    # channel page mock (desktop layout: banner band, round avatar + name below at the left)
    page = Image.new("RGB", (960, 330), (15, 15, 15)); page.paste(desk, (0, 0)); pd = ImageDraw.Draw(page)
    pd.ellipse((24, 180, 144, 300), fill=(120, 120, 120)); pd.text((62, 228), "photo", fill=(220, 220, 220), font=font("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 18))
    pd.text((164, 196), NAME, fill=(240, 240, 240), font=font("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 34))
    pd.text((164, 242), "@anantgarg · subscribers · videos", fill=(160, 160, 160), font=font("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 18))
    # phone mock (390 wide: the banner band shrinks a lot)
    phone = Image.new("RGB", (300, 330), (15, 15, 15)); m = band(1546).resize((300, 82)); phone.paste(m, (0, 0))
    ph = ImageDraw.Draw(phone); ph.ellipse((110, 100, 190, 180), fill=(120, 120, 120))
    ph.text((150, 205), NAME, anchor="mm", fill=(240, 240, 240), font=font("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 24))
    lab = font("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 20)
    sheet = Image.new("RGB", (1960, 1300), (32, 32, 36)); sd = ImageDraw.Draw(sheet)
    def put(im, xy, label):
        sheet.paste(im, xy); sd.text((xy[0], xy[1] + im.height + 8), label, fill=(210, 210, 215), font=lab)
    put(tv, (20, 20), "TV: the whole 2560x1440")
    put(page, (1000, 20), "Desktop channel page (mock): banner band + round profile photo")
    put(desk, (20, 620), "Desktop: 2560x423 band")
    put(tab, (20, 830), "Tablet: 1855x423")
    put(mob, (20, 1040), "Mobile: 1546x423 (safe area)")
    put(phone, (1000, 620), "Phone app (mock)")
    sd.text((1000, 1040), name, fill=(255, 255, 255), font=font("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 40))
    return sheet


if __name__ == "__main__":
    made = []
    for key, fn in [("1-flow", flow), ("2-aurora", aurora), ("3-ink", ink), ("4-geometric", geo)]:
        art, txt = fn()
        plain = art.copy()
        box = name_text(art, **txt)
        assert SAFE[0] <= box[0] and box[2] <= SAFE[2] and SAFE[1] <= box[1] and box[3] <= SAFE[3], (key, box, SAFE)
        art.save(OUT / f"banner-{key}.png", optimize=True)
        previews(art, f"Option {key}").save(OUT / f"preview-{key}.jpg", quality=86)
        made.append(key)
        if key == "2-aurora":   # the no-text variant
            plain.save(OUT / "banner-2-aurora-notext.png", optimize=True)
            previews(plain, "Option 2-aurora (no text)").save(OUT / "preview-2-aurora-notext.jpg", quality=86)
        print(key, "ok", box)
