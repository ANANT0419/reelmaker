"""Contact sheet + log for reviewing a render without the video: review/<id>/sheet.jpg."""
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

if __name__ == "__main__":
    ep = yaml.safe_load(Path(sys.argv[1]).read_text())
    out = ROOT / "out" / f"{ep['id']}-{ep['slug']}"
    dst = ROOT / "review" / ep["id"]
    dst.mkdir(parents=True, exist_ok=True)
    video = out / "upload.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "fps=2/3,scale=216:-1,tile=8x5",
                    "-frames:v", "1", "-q:v", "4", str(dst / "sheet.jpg")], check=True)
    # the very first frame: the poster in the Shorts feed and Instagram's default cover (docs/18-thumbnails.md)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-frames:v", "1", "-vf", "scale=360:-1",
                    "-q:v", "4", str(dst / "frame0.jpg")], check=True)
    tl = json.loads((ROOT / "work" / ep["id"] / "timeline.json").read_text())
    for s in tl["shots"]:   # one sharp frame from the middle of every shot
        t = (s["start"] + s["end"]) / 2
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=360:-1", "-q:v", "4", str(dst / f"{s['id']}.jpg")], check=True)
    for p in sorted((ROOT / "work" / ep["id"] / "img").glob("*.json")):
        m = json.loads(p.read_text())
        print(p.stem, "·", m.get("title"), "·", m.get("license"))
    (dst / "photos.txt").write_text("\n".join(
        f"{p.stem}: {json.loads(p.read_text()).get('title')}" for p in sorted((ROOT / "work" / ep["id"] / "img").glob("*.json"))))
    print("review:", dst)
