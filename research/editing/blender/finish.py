"""Finish a Blender test render: Zack-style captions (1-3 words, small, white, centred low, no box), the usual
narration + music mix, upscaled to 1080x1920.

    python research/editing/blender/finish.py FRAMES_DIR TIMELINE.json MIX.wav OUT.mp4 [FPS]
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
frames, tl, mix, out = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()), sys.argv[3], Path(sys.argv[4])
fps = int(sys.argv[5]) if len(sys.argv) > 5 else 30
words = [w for s in tl["shots"] for w in s["words"]]
groups, cur = [], []
for w in words:                                    # 1-3 words per caption, break after punctuation
    cur.append(w)
    if len(cur) == 3 or w["w"][-1] in ",.?!":
        groups.append(cur); cur = []
if cur:
    groups.append(cur)
caps = [(g[0]["s"], (groups[i + 1][0]["s"] if i + 1 < len(groups) else g[-1]["e"] + 0.4),
         " ".join(x["w"] for x in g).replace(" -", "-")) for i, g in enumerate(groups)]
files = sorted(frames.glob("f_*.png"))
tmp = frames / "cap"; tmp.mkdir(exist_ok=True)
for k, fp in enumerate(files):
    t = k / fps
    im = Image.open(fp).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    txt = next((c for s, e, c in caps if s <= t < e), "")
    if txt:
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(str(ROOT / "assets/fonts/Montserrat-VF.ttf"), 50)
        try:
            f.set_variation_by_name("ExtraBold")
        except Exception:
            pass
        d.text((540, 1250), txt, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(tmp / f"c_{k:05d}.png")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", str(tmp / "c_%05d.png"), "-i", mix,
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac",
                "-shortest", "-movflags", "+faststart", str(out)], check=True)
print("video:", out)
