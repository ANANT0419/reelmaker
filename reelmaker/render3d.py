"""Render a 3D reel (format: 3d) from its folder in reels3d/ into out/<id>-<slug>/upload.mp4.

  python -m reelmaker.render3d episodes/0093-you-are-the-sea.yaml

The folder (episode key `reel3d`) holds the scenes, the narration (voice.flac), timeline.json and sound.py: see
reels3d/README.md. Frames are drawn by four headless browsers without a graphics card, about 20-30 minutes for a
one-minute reel. A run that stopped continues from the frames it already has. FRAMES=n renders only the first n (tests).
SHARD=i/n draws only part i (0 to n-1) of the frames and stops: GitHub's machines are about ten times slower than ours,
so render-check.yml draws the parts on several machines at once and then runs this once more to finish the video.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "work" / "3d-tools"
PINS = {"three": "0.188.0", "playwright": "1.63.0"}
FPS, WORKERS = 60, 4
# How the mix is finished (episode key `master`). "dense" keeps everything at one level; "natural" leaves the quiet
# parts quiet, for a sound.py that is written with real pauses.
MASTER = {
    "dense": "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1,volume=11.3dB,"
             "alimiter=limit=0.72:level=false",
    "natural": "acompressor=threshold=-14dB:ratio=2:attack=10:release=180:makeup=1,volume=8.5dB,"
               "alimiter=limit=0.8:level=false",
}


def tools() -> Path:
    """three.js, Playwright and its browser, installed once per machine. Returns the node_modules folder."""
    mods = TOOLS / "node_modules"
    have = {n: json.loads(f.read_text())["version"] if (f := mods / n / "package.json").exists() else None for n in PINS}
    if have != PINS:
        TOOLS.mkdir(parents=True, exist_ok=True)
        subprocess.run(["npm", "install", "--no-audit", "--no-fund", "--prefix", str(TOOLS),
                        *(f"{n}@{v}" for n, v in PINS.items())], check=True)
    deps = ["--with-deps"] if os.environ.get("CI") and sys.platform == "linux" else []
    if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH"):
        subprocess.run([str(mods / ".bin" / "playwright"), "install", *deps, "chromium"], check=True)
    return mods


def render(ep_path: Path) -> Path:
    ep = yaml.safe_load(Path(ep_path).read_text())
    reel = ROOT / ep["reel3d"]
    work = ROOT / "work" / ep["id"]
    frames = work / "frames"
    out = ROOT / "out" / f"{ep['id']}-{ep['slug']}" / "upload.mp4"
    frames.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    mods = tools()
    env = {**os.environ, "REEL": str(reel), "NODE_PATH": str(mods)}

    def cmd(a: int, b: int, step: int) -> list[str]:
        return ["node", str(ROOT / "reels3d/lib/render.cjs"), str(mods / "three"), str(frames), "1", str(FPS),
                str(a), str(b), str(step)]

    subprocess.run(cmd(0, 1, 1), env=env, check=True)      # one frame first: also writes cuts.json (cuts and length)
    cuts = json.loads((frames / "cuts.json").read_text())
    full = round(cuts["dur"] * FPS)
    n = min(int(os.environ.get("FRAMES") or full), full)
    shard, shards = map(int, os.environ.get("SHARD", "0/1").split("/"))
    a, b = n * shard // shards, n * (shard + 1) // shards
    print(f"rendering frames {a} to {b} of {n} with {WORKERS} browsers", flush=True)
    procs = [subprocess.Popen(cmd(a + i, b, WORKERS), env=env) for i in range(WORKERS)]
    if any([p.wait() for p in procs]):
        sys.exit("3D render failed (see the log above)")
    if shards > 1:
        return frames
    missing = [i for i in range(n) if not (frames / f"{i:05d}.jpg").exists()]
    if missing:
        sys.exit(f"3D render: {len(missing)} frames missing, first {missing[0]}")

    raw, mix = work / "mix0.wav", work / "mix.wav"
    subprocess.run([sys.executable, str(reel / "sound.py"), str(raw), str(reel / "voice.flac"),
                    str(reel / "timeline.json"), str(frames / "cuts.json")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                    MASTER[ep.get("master", "dense")] + ",aresample=48000", str(mix)], check=True)
    tmp = out.with_name("part.mp4")     # moved into place when complete, so a broken file is never posted
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "%05d.jpg"), "-i", str(mix),
                    "-frames:v", str(n), "-c:v", "libx264", "-preset", "fast", "-crf", "19",
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(tmp)], check=True)
    tmp.replace(out)
    ends = [*cuts["cuts"][1:], cuts["dur"]]                # reelmaker/review.py takes one still from each shot
    (work / "timeline.json").write_text(json.dumps({"shots": [
        {"id": f"shot{i + 1:02d}", "start": a, "end": b} for i, (a, b) in enumerate(zip(cuts["cuts"], ends))]}))
    print(f"3D reel: {out} ({out.stat().st_size // 1_000_000} MB, {n / FPS:.1f} s)")
    return out


if __name__ == "__main__":
    render(Path(sys.argv[1]))
