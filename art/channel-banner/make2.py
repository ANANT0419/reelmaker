"""Round 2 (owner: spiritual, Isha-inspired in feeling; "the monk who mastered the Ferrari": stillness + drive).
Original art only: no Isha logo, no likeness of a real person, no copy of a real shrine.
  python make2.py OUTDIR FONTDIR
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import make as m
from make import W, H, SAFE, fbm, lerp_colors, to_img, grain, font, name_text, previews, OUT, FONTS

INTER_XL = "/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf"
CORM = FONTS / "CormorantGaramond[wght].ttf"


# ---------------------------------------------------------------- 5. Stillness in motion
def stillness():
    """Streams of speed (amber to crimson light trails) part around a calm lens of gold light where the name sits:
    potential flow around an ellipse."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
    bg = lerp_colors(r * 1.6, [(0, (26, 8, 10)), (0.5, (10, 4, 6)), (1, (3, 2, 3))])
    img = to_img(bg).convert("RGBA")
    cx, cy, a, b = W / 2, H / 2 + 4, 860, 205            # the still lens
    lens = Image.new("L", (W, H), 0)
    ImageDraw.Draw(lens).ellipse((cx - a * 0.92, cy - b * 0.8, cx + a * 0.92, cy + b * 0.8), fill=110)
    img.paste((170, 110, 40), (0, 0), lens.filter(ImageFilter.GaussianBlur(110)))

    def vel(x, y):   # uniform flow around a unit circle in lens-scaled space
        X, Y = (x - cx) / a, (y - cy) / b
        r2 = X * X + Y * Y
        if r2 < 1.02:
            return None
        u = 1 - (X * X - Y * Y) / r2 ** 2
        v = -2 * X * Y / r2 ** 2
        return u * a, v * b
    rng = np.random.default_rng(13)
    trails = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(trails)
    for i in range(900):
        y0 = rng.normal(cy, 300)
        x, y = -40.0, float(y0)
        pts = [(x, y)]
        for _ in range(900):
            v = vel(x, y)
            if v is None or x > W + 40:
                break
            n = math.hypot(*v) or 1
            x += 4 * v[0] / n; y += 4 * v[1] / n
            pts.append((x, y))
        if len(pts) < 20:
            continue
        near = math.exp(-((y0 - cy) / 240) ** 2)
        base = np.array([255, 70 + 140 * near, 40 + 60 * near])          # crimson far out, amber-gold by the lens
        k = int(rng.integers(0, 120))
        while k < len(pts) - 2:
            ln = int(rng.integers(60, 260)); gap = int(rng.integers(80, 400))
            seg = pts[k:k + ln]
            for j in range(0, len(seg) - 1, 6):                           # tail fades in, bright head
                f = (j / max(len(seg) - 1, 1)) ** 2
                a_ = int((18 + 150 * near) * f * rng.uniform(0.6, 1))
                d.line(seg[j:j + 7], fill=tuple(int(c) for c in base) + (a_,), width=2 if near > 0.4 else 1)
            k += ln + gap
    img.alpha_composite(trails.filter(ImageFilter.GaussianBlur(0.9)))
    glow = trails.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(glow)
    # the rim of stillness: a fine gold ellipse line
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(rim).ellipse((cx - a, cy - b, cx + a, cy + b), outline=(240, 196, 120, 70), width=2)
    img.alpha_composite(rim.filter(ImageFilter.GaussianBlur(1.2)))
    img = grain(img.convert("RGB"), 3)
    return img, dict(fnt=font(INTER_XL, 124), color=(252, 236, 210, 255), tracking=0.34, upper=True,
                     glow=(255, 190, 110, 110))


# ---------------------------------------------------------------- 6. Dawn sitting: a meditator against first light
def meditator_mask(cx, base, h):
    """Original, simple seated silhouette (cross-legged, hands on knees), drawn at 4x and smoothed."""
    S = 4
    w2, h2 = int(h * 1.6 * S), int(h * 1.15 * S)
    mk = Image.new("L", (w2, h2), 0); d = ImageDraw.Draw(mk)
    X = lambda v: w2 / 2 + v * h * S
    Y = lambda v: h2 - v * h * S                               # v: 0 at the base, 1 at the crown
    d.ellipse((X(-0.60), Y(0.21), X(0.60), Y(-0.02)), fill=255)                                 # crossed legs
    d.polygon([(X(-0.27), Y(0.15)), (X(0.27), Y(0.15)), (X(0.19), Y(0.50)), (X(0.17), Y(0.64)), (X(-0.17), Y(0.64)), (X(-0.19), Y(0.50))], fill=255)  # torso, waist in
    d.ellipse((X(-0.235), Y(0.71), X(0.235), Y(0.57)), fill=255)                                # sloped shoulders
    d.rectangle((X(-0.045), Y(0.79), X(0.045), Y(0.68)), fill=255)                              # neck
    d.ellipse((X(-0.095), Y(0.98), X(0.095), Y(0.76)), fill=255)                                # head
    for sgn in (-1, 1):                                                                         # relaxed arms, elbows out, hands on knees
        d.line([(X(sgn * 0.215), Y(0.64)), (X(sgn * 0.30), Y(0.44)), (X(sgn * 0.40), Y(0.30)), (X(sgn * 0.48), Y(0.17))],
               fill=255, width=int(0.065 * h * S), joint="curve")
        d.ellipse((X(sgn * 0.48) - 0.045 * h * S, Y(0.20), X(sgn * 0.48) + 0.045 * h * S, Y(0.12)), fill=255)
    mk = mk.filter(ImageFilter.GaussianBlur(3 * S)).point(lambda v: 255 if v > 120 else 0)
    mk = mk.resize((w2 // S, h2 // S), Image.LANCZOS)
    full = Image.new("L", (W, H), 0); full.paste(mk, (int(cx - w2 / S / 2), int(base - h2 / S)))
    return full


def dawn():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sky = lerp_colors(yy / H, [(0, (22, 20, 48)), (0.36, (78, 44, 78)), (0.56, (214, 110, 62)), (0.66, (250, 186, 108)), (1, (250, 200, 130))])
    img = to_img(sky)
    sx, sy = 820, 905                                   # the sun rising behind the sitter, a halo for the head
    halo = Image.new("L", (W, H), 0); ImageDraw.Draw(halo).ellipse((sx - 210, sy - 210 - 190, sx + 210, sy + 210 - 190), fill=255)
    img.paste((255, 226, 170), (0, 0), halo.filter(ImageFilter.GaussianBlur(70)))
    disc = Image.new("L", (W, H), 0); ImageDraw.Draw(disc).ellipse((sx - 150, sy - 340, sx + 150, sy - 40), fill=230)
    img.paste((255, 238, 200), (0, 0), disc.filter(ImageFilter.GaussianBlur(3)))
    for base, amp, seed, col in [(980, 130, 61, (120, 64, 70)), (1060, 110, 62, (70, 36, 48)), (1150, 90, 63, (36, 18, 28))]:
        prof = fbm(1, W, seed, base=3, octaves=5)[0]
        top = base - amp * prof
        hill = Image.fromarray((np.clip((yy - top[None, :]) / 3, 0, 1) * 255).astype(np.uint8), "L")
        img.paste(col, (0, 0), hill)
    # the sitter on the nearest ridge, centred on the sun
    sil = meditator_mask(sx, 925, 400)
    rock = Image.new("L", (W, H), 0)   # a rock outcrop he sits on, running down into the hills
    rr = np.random.default_rng(3); top = []
    for x in range(-20, W + 40, 12):   # a ridge spur rising from the nearest hills to a seat under him
        u = (x - sx) / 520
        y = min(1400, 922 + 330 * max(0, abs(u) - 0.32) ** 1.15 + 8 * math.sin(x / 37) + rr.normal(0, 2.5))
        top.append((x, y))
    ImageDraw.Draw(rock).polygon(top + [(W + 40, H), (-20, H)], fill=255)
    img.paste((36, 18, 28), (0, 0), rock.filter(ImageFilter.GaussianBlur(1.5)))
    img.paste((26, 12, 20), (0, 0), sil)
    img = grain(img, 2.5)
    return img, dict(fnt=font(CORM, 176, 500), color=(255, 247, 236, 255), tracking=0.05, y=598,
                     shadow=(40, 10, 20, 255)), (1120, None)


# ---------------------------------------------------------------- 7. Inner flame: a lamp between the two names
def flame():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / W * 1.6, (yy - H / 2) / H)
    bg = lerp_colors(r, [(0, (44, 16, 14)), (0.45, (22, 8, 8)), (1, (8, 4, 4))])
    bg += (fbm(H, W, 71, base=30, octaves=3)[..., None] - 0.5) * 8
    img = to_img(bg).convert("RGBA")
    cx, cy = W / 2, H / 2 + 10
    rings = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rings)
    for k in range(1, 9):                                # ripples of stillness
        rr = 70 * k ** 1.25
        rd.ellipse((cx - rr * 1.15, cy - rr * 0.5 + 60, cx + rr * 1.15, cy + rr * 0.5 + 60), outline=(232, 170, 90, int(60 / k ** 0.6)), width=2)
    img.alpha_composite(rings.filter(ImageFilter.GaussianBlur(1.5)))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((cx - 260, cy - 300, cx + 260, cy + 200), fill=170)
    img.paste((255, 150, 60), (0, 0), glow.filter(ImageFilter.GaussianBlur(110)))
    # the lamp: a clay bowl and a teardrop flame (layers from orange rim to white core)
    lamp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lamp)
    ld.chord((cx - 110, cy - 20, cx + 110, cy + 120), 0, 180, fill=(120, 58, 30, 255))
    ld.ellipse((cx - 110, cy + 20, cx + 110, cy + 60), fill=(150, 76, 38, 255))
    ld.ellipse((cx - 96, cy + 26, cx + 96, cy + 52), fill=(60, 26, 14, 255))
    def drop(hgt, wid, col, lift=0):
        left, right = [], []
        for sfr in np.linspace(0, 1, 80):                        # sfr: 0 at the wick, 1 at the tip
            half = wid * math.sin(math.pi * min(1, sfr * 1.35) ** 0.8) * (1 - sfr) ** 0.9 if sfr < 1 else 0
            yv = cy + 30 - lift - hgt * sfr
            left.append((cx - half, yv)); right.append((cx + half, yv))
        ld.polygon(left + right[::-1], fill=col)
    for hgt, wid, col, lift in [(260, 70, (255, 110, 30, 225), 0), (215, 54, (255, 160, 50, 240), 4),
                                (160, 38, (255, 214, 120, 250), 8), (95, 22, (255, 250, 230, 255), 12)]:
        drop(hgt, wid, col, lift)
    ld.line([(cx, cy + 30), (cx, cy + 6)], fill=(40, 20, 14, 255), width=5)   # the wick
    img.alpha_composite(lamp.filter(ImageFilter.GaussianBlur(1.2)))
    img.alpha_composite(lamp.filter(ImageFilter.GaussianBlur(26)).point(lambda v: v // 2))
    img = grain(img.convert("RGB"), 3)
    return img, None


def split_name(img, fnt, color, tracking, gap):
    """ANANT  (flame)  GARG: the two words either side of the centre."""
    d = ImageDraw.Draw(img)
    size = fnt.size
    def width(t):
        return sum(d.textlength(c, font=fnt) for c in t) + tracking * size * (len(t) - 1)
    asc, desc = fnt.getmetrics(); y = (H - asc) / 2 + 30
    boxes = []
    for word, x in (("ANANT", W / 2 - gap - width("ANANT")), ("GARG", W / 2 + gap)):
        xx = x
        for c in word:
            d.text((xx, y), c, font=fnt, fill=color); xx += d.textlength(c, font=fnt) + tracking * size
        boxes.append((x, y, xx, y + asc))
    return boxes


if __name__ == "__main__":
    for key, fn in [("5-stillness", stillness), ("6-dawn", dawn), ("7-flame", flame)]:
        res = fn()
        art, txt = res[0], res[1]
        if key == "7-flame":
            boxes = split_name(art, font(CORM, 124, 500), (255, 232, 200), 0.14, 175)
            box = (boxes[0][0], boxes[0][1], boxes[1][2], boxes[1][3])
        elif key == "6-dawn":
            # name to the right of the sitter, left-aligned in the safe area
            fnt = txt["fnt"]; d = ImageDraw.Draw(art)
            x0, y0 = 1080, 600
            d.text((x0 + 3, y0 + 5), m.NAME, font=fnt, fill=(60, 20, 30))
            d.text((x0, y0), m.NAME, font=fnt, fill=txt["color"])
            box = (x0, y0, x0 + d.textlength(m.NAME, font=fnt), y0 + fnt.getmetrics()[0])
        else:
            box = name_text(art, **txt)
        assert SAFE[0] <= box[0] and box[2] <= SAFE[2] and SAFE[1] <= box[1] and box[3] <= SAFE[3], (key, box, SAFE)
        art.save(OUT / f"banner-{key}.png", optimize=True)
        previews(art, f"Option {key}").save(OUT / f"preview-{key}.jpg", quality=86)
        print(key, "ok", [round(v) for v in box])
