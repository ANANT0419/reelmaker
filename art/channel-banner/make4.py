"""Round 4: "Two halves" (owner's reference: a split painted figure, saffron / deep blue). Original art from code:
a meditating ascetic, bust, split down the middle: the monk (saffron, eyes closed, rudraksha) and the master
(deep blue, eye open, crescent, white beads), on a painterly navy | vermilion ground with a glowing seam.
  python make4.py OUTDIR FONTDIR
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import make as m
from make import W, H, SAFE, fbm, font, previews, OUT, FONTS

CX = W // 2
CORM = FONTS / "CormorantGaramond[wght].ttf"


def painterly(base, light, dark, seed, strokes=9000, wmin=6, wmax=26, lmin=30, lmax=150, vertical=0.6, size=(W, H)):
    """Acrylic-like texture: mottled base plus many short translucent brush strokes along a noise flow."""
    w, h = size
    rng = np.random.default_rng(seed)
    mot = fbm(h, w, seed, base=6, octaves=5)[..., None]
    arr = np.array(base, np.float32) * (1 - mot * 0.35) + np.array(light, np.float32) * (mot * 0.35)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    ang = fbm(90, 160, seed + 1, base=2, octaves=3) * math.pi * 2
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(strokes):
        x, y = rng.uniform(-50, w + 50), rng.uniform(-50, h + 50)
        a = ang[int(np.clip(y / h * 89, 0, 89)), int(np.clip(x / w * 159, 0, 159))]
        a = a * (1 - vertical) + (math.pi / 2 + rng.normal(0, 0.25)) * vertical
        L = rng.uniform(lmin, lmax); wd = int(rng.uniform(wmin, wmax))
        pts = []
        for k in range(6):
            pts.append((x, y)); x += math.cos(a) * L / 5; y += math.sin(a) * L / 5; a += rng.normal(0, 0.12)
        t = rng.random()
        c = tuple(int(v) for v in (np.array(dark) * (1 - t) + np.array(light) * t))
        d.line(pts, fill=c + (int(rng.uniform(18, 60)),), width=wd, joint="curve")
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))
    # dry-brush speckle
    sp = (fbm(h, w, seed + 2, base=160, octaves=2) > 0.72).astype(np.uint8) * 60
    img.paste(tuple(light), (0, 0), Image.fromarray(sp, "L").filter(ImageFilter.GaussianBlur(0.7)))
    return img.convert("RGB")


def catmull(pts, n=12):
    """Smooth closed-or-open curve through control points (Catmull-Rom)."""
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.array(P[j], float) for j in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
    out.append(tuple(P[-2]))
    return out


def _mask(draw_fn, S=3):
    mk = Image.new("L", (W * S, H * S), 0)
    draw_fn(ImageDraw.Draw(mk), S)
    return mk.resize((W, H), Image.LANCZOS)


HEAD = (CX, 612, 84, 110)            # centre x, y, rx, ry


def head_pts(S):
    cx, cy, rx, ry = HEAD
    pts = []
    for th in np.linspace(0, math.tau, 160, endpoint=False):
        x = rx * math.sin(th) * (1 - 0.24 * max(0.0, -math.cos(th)) ** 1.5)   # narrower towards the chin
        y = -ry * math.cos(th)
        pts.append(((cx + x) * S, (cy + y) * S))
    return pts


def body_pts(S):
    right = [(36, 700), (42, 782), (110, 806), (200, 832), (258, 862), (292, 915), (302, 1000), (306, 1150), (316, 1300), (330, 1460)]
    sm = catmull(right, 10)
    pts = [(CX + x, y) for x, y in sm] + [(CX - x, y) for x, y in reversed(sm)]
    return [(x * S, y * S) for x, y in pts]


def hair_pts(S):
    right = [(0, 470), (60, 482), (104, 520), (118, 600), (132, 690), (165, 780), (214, 860), (248, 930), (232, 975), (196, 960), (150, 990), (90, 960), (0, 975)]
    sm = catmull(right, 10)
    pts = [(CX + x, y) for x, y in sm] + [(CX - x, y) for x, y in reversed(sm)]
    return [(x * S, y * S) for x, y in pts]


def render():
    left = painterly((10, 18, 62), (40, 66, 150), (2, 4, 18), 401, vertical=0.7)
    right = painterly((214, 52, 22), (250, 128, 34), (150, 26, 12), 402, vertical=0.7)
    img = left.copy(); img.paste(right.crop((CX, 0, W, H)), (CX, 0))
    hair = _mask(lambda d, S: (d.polygon(hair_pts(S), fill=255), d.ellipse((S * (CX - 50), S * 432, S * (CX + 50), S * 512), fill=255)))
    head = _mask(lambda d, S: d.polygon(head_pts(S), fill=255))
    body = _mask(lambda d, S: d.polygon(body_pts(S), fill=255))

    def split_paint(cl, cr, seed, **kw):
        a = painterly(*cl, seed, strokes=6000, wmin=4, wmax=14, lmin=20, lmax=80, vertical=0.35, **kw)
        b = painterly(*cr, seed + 50, strokes=6000, wmin=4, wmax=14, lmin=20, lmax=80, vertical=0.35, **kw)
        a.paste(b.crop((CX, 0, W, H)), (CX, 0)); return a

    def shade(im, mk, k=0.4, blur=34):
        inner = np.asarray(mk.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255
        return Image.fromarray(np.clip(np.asarray(im).astype(np.float32) * ((1 - k) + k * inner[..., None]), 0, 255).astype(np.uint8))

    skin = split_paint(((240, 132, 34), (255, 180, 80), (204, 90, 16)), ((26, 38, 128), (60, 84, 200), (8, 10, 46)), 403)
    hairc = split_paint(((190, 86, 18), (240, 140, 40), (120, 44, 8)), ((12, 16, 62), (40, 56, 150), (2, 4, 20)), 405)
    ink = (14, 8, 10)

    def outline(mk, wpx=7):
        ring = np.clip(np.asarray(mk.filter(ImageFilter.MaxFilter(wpx))).astype(np.int16) - np.asarray(mk), 0, 255).astype(np.uint8)
        img.paste(ink, (0, 0), Image.fromarray(ring, "L").filter(ImageFilter.GaussianBlur(0.9)))
    # hair behind, with strands clipped to the hair
    img.paste(shade(hairc, hair, 0.35), (0, 0), hair)
    strands = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(strands)
    rng = np.random.default_rng(7)
    for sgn, col in ((-1, (255, 176, 70, 120)), (1, (110, 140, 255, 120))):
        for k in range(26):
            x0 = CX + sgn * rng.uniform(10, 100); pts = []
            for t in np.linspace(0, 1, 40):
                pts.append((x0 + sgn * (150 * t ** 1.2 * rng.uniform(0.6, 1.1)) + 8 * math.sin(t * 10 + k), 470 + t * 500))
            sd.line(pts, fill=col, width=int(rng.integers(2, 4)), joint="curve")
    img.paste(strands, (0, 0), Image.fromarray(np.minimum(np.asarray(strands.split()[3]), np.asarray(hair)), "L"))
    outline(hair)
    # body and head on top
    img.paste(shade(skin, body, 0.38, 40), (0, 0), body); outline(body)
    img.paste(shade(skin, head, 0.30, 26), (0, 0), head); outline(head, 5)
    d = ImageDraw.Draw(img, "RGBA")
    inkA = ink + (255,)
    # brushed anatomy lines (light touch): collarbones, chest, arm separation
    for sgn in (-1, 1):
        d.line(catmull([(CX + sgn * 30, 828), (CX + sgn * 110, 838), (CX + sgn * 190, 850)], 10), fill=ink + (150,), width=3)
        d.line(catmull([(CX + sgn * 16, 905), (CX + sgn * 100, 930), (CX + sgn * 180, 915)], 10), fill=ink + (120,), width=3)
        d.line(catmull([(CX + sgn * 238, 965), (CX + sgn * 226, 1100), (CX + sgn * 222, 1300)], 10), fill=ink + (170,), width=4)
        for k in range(3):
            y = 1010 + k * 60
            d.arc((CX + sgn * 20 - 45, y - 14, CX + sgn * 20 + 45, y + 14), 20 if sgn > 0 else 200, 160 if sgn > 0 else 340, fill=ink + (90,), width=3)
    cx, cy = HEAD[0], HEAD[1]
    ey = cy - 2
    # monk side: closed eye, brow, earring, rudraksha mala
    ex = cx - 40
    d.arc((ex - 28, ey - 14, ex + 28, ey + 14), 15, 165, fill=inkA, width=5)
    for k in range(5):
        a = math.radians(35 + k * 27)
        d.line((ex + 28 * math.cos(a), ey + 14 * math.sin(a), ex + 34 * math.cos(a), ey + 21 * math.sin(a)), fill=inkA, width=3)
    d.arc((cx - 72, ey - 50, cx - 12, ey - 30), 200, 335, fill=inkA, width=5)
    d.ellipse((cx - 98, cy + 22, cx - 80, cy + 44), outline=inkA, width=4)
    # master side: open eye, brow, crescent in the hair, white beads
    ex = cx + 40
    d.ellipse((ex - 30, ey - 13, ex + 30, ey + 13), fill=(246, 240, 228, 255), outline=inkA, width=4)
    d.ellipse((ex - 11, ey - 12, ex + 11, ey + 12), fill=(16, 14, 26, 255))
    d.ellipse((ex - 4, ey - 7, ex + 2, ey - 1), fill=(255, 255, 255, 235))
    d.arc((cx + 12, ey - 50, cx + 72, ey - 30), 205, 340, fill=(220, 225, 255, 255), width=5)
    # nose and mouth, quiet, across the seam
    d.line(catmull([(cx - 4, ey + 18), (cx - 10, ey + 52), (cx + 2, ey + 60)], 8), fill=ink + (190,), width=3)
    d.line(catmull([(cx - 22, cy + 82), (cx, cy + 86), (cx + 22, cy + 82)], 8), fill=ink + (200,), width=3)
    moon = Image.new("L", (W, H), 0); md = ImageDraw.Draw(moon)
    mx, my = cx + 70, 470
    md.ellipse((mx - 50, my - 50, mx + 50, my + 50), fill=255); md.ellipse((mx - 30, my - 70, mx + 64, my + 28), fill=0)
    img.paste((250, 248, 242), (0, 0), moon.filter(ImageFilter.GaussianBlur(1)))
    d = ImageDraw.Draw(img, "RGBA")
    for sgn, fillc, n, r in ((-1, (86, 26, 10, 255), 13, 10), (1, (246, 242, 232, 255), 10, 13)):
        P0, P1, P2 = np.array([cx + sgn * 46, 796.0]), np.array([cx + sgn * 150, 905.0]), np.array([cx + sgn * 12, 968.0])
        for k in range(n):
            t = k / (n - 1)
            x, y = (1 - t) ** 2 * P0 + 2 * (1 - t) * t * P1 + t * t * P2
            d.ellipse((x - r, y - r, x + r, y + r), fill=fillc, outline=inkA, width=2)
    # arm bands
    for sgn, fillc in ((-1, (80, 24, 8, 255)), (1, (240, 236, 226, 255))):
        d.line(catmull([(cx + sgn * 240, 1030), (cx + sgn * 272, 1040), (cx + sgn * 304, 1032)], 8), fill=inkA, width=18)
        d.line(catmull([(cx + sgn * 242, 1030), (cx + sgn * 272, 1040), (cx + sgn * 302, 1032)], 8), fill=fillc, width=11)
    # the seam
    seam = Image.new("L", (W, H), 0); ImageDraw.Draw(seam).line((CX, 0, CX, H), fill=255, width=4)
    img.paste((210, 190, 255), (0, 0), seam.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v // 2))
    img.paste((246, 240, 255), (0, 0), seam.filter(ImageFilter.GaussianBlur(1.2)))
    return img


def names(img):
    fnt = font(CORM, 116, 600)
    d = ImageDraw.Draw(img)
    tr = 0.18 * fnt.size
    def wid(s):
        return sum(d.textlength(c, font=fnt) for c in s) + tr * (len(s) - 1)
    y = 650
    out = []
    for word, x, col in (("ANANT", 580, (255, 158, 50)), ("GARG", W - 580 - wid("GARG"), (18, 26, 96))):
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); xx = x
        for c in word:
            ld.text((xx, y), c, font=fnt, fill=col + (255,)); xx += d.textlength(c, font=fnt) + tr
        sh = lay.split()[3].filter(ImageFilter.GaussianBlur(14))
        img.paste((0, 0, 0) if word == "ANANT" else (120, 20, 6), (0, 0), sh.point(lambda v: v // 2))
        img.paste(lay, (0, 0), lay)
        out.append((x, y, xx - tr, y + fnt.getmetrics()[0]))
    return (out[0][0], out[0][1], out[1][2], out[1][3]), out


DY = 88


def shifted():
    """Render, then move the figure (everything that differs from the plain ground) down by DY."""
    art = render()
    left = painterly((10, 18, 62), (40, 66, 150), (2, 4, 18), 401, vertical=0.7)
    right = painterly((214, 52, 22), (250, 128, 34), (150, 26, 12), 402, vertical=0.7)
    bg = left.copy(); bg.paste(right.crop((CX, 0, W, H)), (CX, 0))
    diff = np.abs(np.asarray(art).astype(np.int16) - np.asarray(bg).astype(np.int16)).sum(axis=2) > 6
    mk = Image.fromarray((diff * 255).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(3))
    out = bg.copy()
    out.paste(art.crop((0, 0, W, H - DY)), (0, DY), mk.crop((0, 0, W, H - DY)))
    seam = Image.new("L", (W, H), 0); ImageDraw.Draw(seam).line((CX, 0, CX, H), fill=255, width=4)
    out.paste((210, 190, 255), (0, 0), seam.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v // 2))
    out.paste((246, 240, 255), (0, 0), seam.filter(ImageFilter.GaussianBlur(1.2)))
    return m.grain(out, 3)


if __name__ == "__main__":
    img = shifted()
    plain = img.copy()
    box, words = names(img)
    assert SAFE[0] <= box[0] and box[2] <= SAFE[2] and SAFE[1] <= box[1] and box[3] <= SAFE[3], (box, SAFE)
    hairx = (CX - 200, CX + 200)
    assert words[0][2] < hairx[0] and words[1][0] > hairx[1], ("name hits the figure", words)
    img.save(OUT / "banner-9-two-halves.png", optimize=True)
    plain.save(OUT / "banner-9-two-halves-notext.png", optimize=True)
    previews(img, "Option 9: Two halves").save(OUT / "preview-9-two-halves.jpg", quality=88)
    img.resize((1280, 720), Image.LANCZOS).save(OUT / "look-9-two-halves.jpg", quality=90)
    print("ok", [round(v) for v in box])
