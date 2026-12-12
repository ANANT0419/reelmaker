"""Round 3: "The fingerprint of time". A seated meditator at the centre; the ridges of a vast fingerprint ripple out
from him across the banner: ochre, painted and pigment-like on the left (the past), calm luminous gold around him
(the present), cyan dashes and data nodes on the right (the future). Original art from code.
  python make3.py OUTDIR FONTDIR [variant]
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import make as m
from make import W, H, SAFE, fbm, font, previews, OUT, FONTS
from make2 import meditator_mask

INTER_L = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
INTER_XL = "/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf"


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a * (1 - t) + b * t


def field(cx, base, h, aniso=0.36, q=3):
    """Signed, anisotropic distance (px) to the meditator's outline, smooth at full resolution."""
    w4, h4 = W // q, H // q
    mk = meditator_mask(cx, base, h).resize((w4, h4), Image.BILINEAR).point(lambda v: 255 if v > 127 else 0)
    er = mk.filter(ImageFilter.MinFilter(3))
    edge = np.argwhere((np.asarray(mk) > 0) & (np.asarray(er) == 0)).astype(np.float32)   # (y, x)
    yy, xx = np.mgrid[0:h4, 0:w4].astype(np.float32)
    d = np.full((h4, w4), 1e9, np.float32)
    for i in range(0, len(edge), 256):
        e = edge[i:i + 256]
        dy = yy[..., None] - e[None, None, :, 0]
        dx = (xx[..., None] - e[None, None, :, 1]) * aniso
        d = np.minimum(d, np.sqrt(dx * dx + dy * dy).min(axis=2))
    inside = np.asarray(mk) > 0
    d = np.where(inside, -d, d) * q
    up = np.asarray(Image.fromarray(d, "F").resize((W, H), Image.BICUBIC)).astype(np.float32)
    return box_blur(box_blur(box_blur(up, 7), 7), 7), inside


def box_blur(a, r):
    """Separable box blur (3 passes ~ Gaussian), keeps the distance field smooth to the pixel."""
    for axis in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if ax == axis else (0, 0) for ax in (0, 1)], mode="edge"), axis=axis)
        if axis == 0:
            a = (c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)
        else:
            a = (c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)
    return a


def render(variant="dawn"):
    cx, base, fh = W / 2, 905, 380
    f, _ = field(cx, base, fh)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = xx / W                                                   # time runs left (past) to right (future)
    near = np.exp(-np.clip(f, 0, None) / 260)                    # 1 at the figure, 0 far away
    # gentle organic warp, stronger far from the stillness at the centre
    warp = (fbm(H, W, 81, base=3, octaves=4) - 0.5) * 120 * (1 - near)
    g = f + warp
    # pixel-uniform anti-aliased ridge lines: distance to the nearest level of g, in pixels
    spacing = 25.0
    gy, gx = np.gradient(g)
    grad = np.sqrt(gx * gx + gy * gy) + 1e-3
    frac = np.abs(((g / spacing) % 1.0) - 0.5) * spacing          # distance to a level, in g units (0 on the line? no: at 0.5)
    dist = (spacing / 2 - frac) / grad                            # 0 on a ridge, pixels
    past, fut = 1 - smoothstep(0.30, 0.48, t), smoothstep(0.52, 0.70, t)
    present = np.clip(1 - past - fut, 0, 1)
    # line width: painted & uneven in the past, fine in the present, thin in the future
    paint = fbm(H, W, 83, base=40, octaves=3)
    width = past * (1.6 + 2.4 * paint) + present * 1.5 + fut * 1.2
    line = 1 - smoothstep(width * 0.55, width * 0.55 + 1.1, dist)
    # past: pigment breaks, dry-brush gaps
    line *= mix(1.0, smoothstep(0.30, 0.55, fbm(H, W, 84, base=90, octaves=2)), past * 0.85)
    # future: dashes along the ridge direction (cut by a field across it), like data
    along = yy * 0.92 + xx * 0.38                                # cuts the right-hand ridges across their run
    dash = smoothstep(-0.35, 0.35, np.sin(along / 8.0 + np.floor(g / spacing) * 1.7))
    line *= mix(1.0, dash, fut * smoothstep(0.62, 0.80, t))
    # fade lines in the far top/bottom so the banner breathes; keep them strongest in the desktop band
    band = np.exp(-((yy - H / 2) / 520) ** 2)
    line *= 0.25 + 0.75 * band
    inside = f < 0
    line = np.where(inside, line * 0.0, line)

    # palettes
    if variant == "dawn":
        bg_p, bg_n, bg_f = np.array([46, 22, 12]), np.array([16, 10, 26]), np.array([4, 20, 30])
        c_p, c_n, c_f = np.array([224, 138, 62]), np.array([255, 214, 140]), np.array([90, 236, 255])
    else:   # "ink": lighter, paper-like
        bg_p, bg_n, bg_f = np.array([238, 226, 206]), np.array([244, 240, 232]), np.array([226, 236, 240])
        c_p, c_n, c_f = np.array([160, 78, 34]), np.array([120, 80, 20]), np.array([20, 110, 140])
    P, N, F = past[..., None], present[..., None], fut[..., None]
    bg = bg_p * P + bg_n * N + bg_f * F
    vign = np.exp(-(((xx - cx) / 1500) ** 2 + ((yy - H / 2) / 900) ** 2))[..., None]
    bg = bg * (0.55 + 0.45 * vign) if variant == "dawn" else bg * (0.92 + 0.08 * vign)
    # past: cave-wall grain; future: a faint grid of points
    grain_ = (fbm(H, W, 85, base=10, octaves=4)[..., None] - 0.5) * (26 if variant == "dawn" else 14) * P
    grid = ((np.abs(((xx - 3) % 48) - 24) < 1.2) & (np.abs(((yy - 3) % 48) - 24) < 1.2)).astype(np.float32)[..., None] * F * 0.10
    col = c_p * P + c_n * N + c_f * F
    glowc = np.clip(near[..., None] * 1.0, 0, 1)
    col = mix(col, np.array([255, 236, 200]), glowc * 0.35 * N)
    out = bg + grain_ + grid * c_f
    # a soft aura behind the sitter
    aura = np.exp(-np.clip(f, 0, None) / 160)[..., None] * (0.55 if variant == "dawn" else 0.25)
    out = mix(out, np.array([255, 190, 110]) if variant == "dawn" else np.array([255, 220, 170]), aura * N * 0.6)
    a = line[..., None] * (0.92 if variant == "dawn" else 0.85)
    out = mix(out, col, a)
    # bloom on the lines (cheap: blur the line layer)
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")
    if variant == "dawn":
        lay = Image.fromarray(np.clip(col * line[..., None] * (0.6 * N + 0.5 * F + 0.25 * P), 0, 255).astype(np.uint8), "RGB")
        bl = np.asarray(lay.filter(ImageFilter.GaussianBlur(9))).astype(np.float32)
        img = Image.fromarray(np.clip(np.asarray(img).astype(np.float32) + bl * 0.9, 0, 255).astype(np.uint8), "RGB")
    # the sitter: a still, dark presence with a fine light rim and a point of light at the brow
    mk = meditator_mask(cx, base, fh)
    body = (16, 10, 22) if variant == "dawn" else (40, 30, 26)
    img.paste(body, (0, 0), mk)
    m_ = np.asarray(mk).astype(np.float32)
    outer = np.asarray(mk.filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32)
    rim = np.clip((outer - m_ * 0.98) * 4, 0, 255).astype(np.uint8)          # a fine soft line just outside the body
    img.paste((255, 214, 150) if variant == "dawn" else (150, 100, 40), (0, 0), Image.fromarray(rim, "L"))
    glow_ = mk.filter(ImageFilter.GaussianBlur(18)).point(lambda v: min(255, int(v * 0.5)))
    gl = Image.fromarray(np.clip(np.asarray(glow_).astype(np.float32) - m_, 0, 255).astype(np.uint8), "L")
    img.paste((255, 170, 90) if variant == "dawn" else (200, 150, 90), (0, 0), gl)
    brow = Image.new("L", (W, H), 0)
    by = base - fh * 0.885
    ImageDraw.Draw(brow).ellipse((cx - 7, by - 7, cx + 7, by + 7), fill=255)
    img.paste((255, 250, 235), (0, 0), brow.filter(ImageFilter.GaussianBlur(1)))
    halo = brow.filter(ImageFilter.GaussianBlur(26)).point(lambda v: min(255, v * 4))
    img.paste((255, 210, 140), (0, 0), halo)
    # future nodes: small glowing points riding the ridges on the right
    rng = np.random.default_rng(91); d = ImageDraw.Draw(img, "RGBA")
    ys, xs = np.nonzero((line > 0.9) & (fut > 0.6) & (band > 0.5))
    for k in rng.choice(len(ys), size=min(70, len(ys)), replace=False):
        x0, y0 = xs[k], ys[k]; r = rng.choice([3, 4, 6])
        d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=tuple(int(v) for v in c_f) + (230,))
        d.ellipse((x0 - r * 3, y0 - r * 3, x0 + r * 3, y0 + r * 3), outline=tuple(int(v) for v in c_f) + (60,), width=1)
    # past marks: pigment dots, like the dotted rows on cave walls
    ys, xs = np.nonzero((line > 0.9) & (past > 0.7) & (band > 0.5))
    for k in rng.choice(len(ys), size=min(90, len(ys)), replace=False):
        x0, y0 = xs[k], ys[k]; r = rng.uniform(3, 7)
        d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=tuple(int(v) for v in c_p) + (int(rng.uniform(120, 220)),))
    img = m.grain(img, 2.2)
    return img


def place_name(img, variant):
    """ANANT on the past side, GARG on the future side, level with the sitter's heart."""
    fnt = font(INTER_L, 90)
    d = ImageDraw.Draw(img)
    tr = 0.34 * fnt.size
    def wid(s):
        return sum(d.textlength(c, font=fnt) for c in s) + tr * (len(s) - 1)
    y = 668
    gap = 300
    boxes = []
    for word, x, colr in (("ANANT", W / 2 - gap - wid("ANANT"), (255, 232, 205) if variant == "dawn" else (90, 40, 16)),
                          ("GARG", W / 2 + gap, (215, 250, 255) if variant == "dawn" else (10, 70, 92))):
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        xx = x
        for c in word:
            ld.text((xx, y), c, font=fnt, fill=colr + (255,)); xx += d.textlength(c, font=fnt) + tr
        if variant == "dawn":   # a dark soft bed so the name reads over the ridges
            sh = lay.split()[3].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(22))
            img.paste((8, 6, 14), (0, 0), sh.point(lambda v: v * 0.8))
        img.paste(lay, (0, 0), lay)
        boxes.append((x, y, xx - tr, y + fnt.getmetrics()[0]))
    return (boxes[0][0], boxes[0][1], boxes[1][2], boxes[1][3])


if __name__ == "__main__":
    for variant in (sys.argv[3:] or ["dawn", "ink"]):
        img = render(variant)
        plain = img.copy()
        box = place_name(img, variant)
        assert SAFE[0] <= box[0] and box[2] <= SAFE[2] and SAFE[1] <= box[1] and box[3] <= SAFE[3], (variant, box, SAFE)
        key = f"8-time-{variant}"
        img.save(OUT / f"banner-{key}.png", optimize=True)
        plain.save(OUT / f"banner-{key}-notext.png", optimize=True)
        previews(img, f"Option 8: The fingerprint of time ({variant})").save(OUT / f"preview-{key}.jpg", quality=88)
        img.resize((1280, 720), Image.LANCZOS).save(OUT / f"look-{key}.jpg", quality=90)
        print(key, "ok", [round(v) for v in box])
