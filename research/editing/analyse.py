"""Edit-rhythm analysis for a short video (ours or a study video).

Usage: python -I research/editing/analyse.py VIDEO OUTDIR [--label NAME]

Writes to OUTDIR:
  sheet-<label>.jpg   contact sheet, one frame every 0.5 s, timestamped
  cuts-<label>.csv    detected hard cuts (time, score)
  motion-<label>.csv  per-0.1 s mean frame difference (how much the picture moves)
  summary-<label>.txt duration, cuts, cuts per 10 s, mean/min/max shot length,
                      share of "still" time (frames that barely change)
Needs ffmpeg/ffprobe, numpy, Pillow. Study videos stay in scratch; only these
derived files go in the repo.
"""
import argparse, csv, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def probe_duration(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout
    return float(out.strip())


def frames(video, fps, w, h):
    """Yield greyscale frames (h, w) at the given fps."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(video), "-vf",
           f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = w * h
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w).astype(np.float32)
    p.wait()


def analyse(video, out, label):
    out.mkdir(parents=True, exist_ok=True)
    dur = probe_duration(video)

    # 1. per-0.1 s motion + cut detection (10 fps, 72x128 grey)
    fps, w, h = 10, 72, 128
    prev, diffs, hists = None, [], []
    for f in frames(video, fps, w, h):
        hist = np.histogram(f, bins=32, range=(0, 255))[0] / f.size
        if prev is not None:
            diffs.append(float(np.abs(f - prev[0]).mean()))
            hists.append(float(np.abs(hist - prev[1]).sum()))
        prev = (f, hist)
    diffs, hists = np.array(diffs), np.array(hists)
    # a cut = big pixel change AND big histogram change, well above local motion
    cuts = []
    for i, (d, hd) in enumerate(zip(diffs, hists)):
        lo = max(0, i - 5)
        local = np.median(diffs[lo:i + 6]) if i else 0
        if d > 18 and hd > 0.25 and d > 2.5 * max(local, 3):
            t = (i + 1) / fps
            if not cuts or t - cuts[-1][0] > 0.25:
                cuts.append((round(t, 2), round(d, 1)))
    with open(out / f"cuts-{label}.csv", "w", newline="") as fh:
        wr = csv.writer(fh); wr.writerow(["t_s", "diff"]); wr.writerows(cuts)
    with open(out / f"motion-{label}.csv", "w", newline="") as fh:
        wr = csv.writer(fh); wr.writerow(["t_s", "diff"])
        wr.writerows([(round((i + 1) / fps, 1), round(d, 2)) for i, d in enumerate(diffs)])

    bounds = [0.0] + [c[0] for c in cuts] + [dur]
    shots = np.diff(bounds)
    still = float((diffs < 1.0).mean()) if len(diffs) else 0
    summary = [
        f"video: {Path(video).name}",
        f"duration_s: {dur:.1f}",
        f"cuts: {len(cuts)}  shots: {len(shots)}",
        f"cuts_per_10s: {10 * len(cuts) / dur:.2f}",
        f"shot_len_s: mean {shots.mean():.2f}  median {np.median(shots):.2f}  min {shots.min():.2f}  max {shots.max():.2f}",
        f"mean_motion: {diffs.mean():.2f}  (frame diff, 0-255 grey, 10 fps)",
        f"still_share: {still:.0%}  (0.1 s steps with diff < 1.0)",
        "cut_times: " + " ".join(str(c[0]) for c in cuts),
    ]
    (out / f"summary-{label}.txt").write_text("\n".join(summary) + "\n")

    # 2. contact sheet every 0.5 s
    tw, th, cols = 144, 256, 10
    shots_img = []
    for i, f in enumerate(frames_rgb(video, 2, tw, th)):
        shots_img.append((i * 0.5, f))
    rows = (len(shots_img) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    cut_set = [c[0] for c in cuts]
    for k, (t, img) in enumerate(shots_img):
        x, y = (k % cols) * tw, (k // cols) * (th + 18)
        sheet.paste(img, (x, y + 18))
        mark = any(t - 0.5 < c <= t for c in cut_set)
        d.text((x + 3, y + 2), f"{t:5.1f}s" + ("  CUT" if mark else ""),
               fill=(255, 80, 80) if mark else (220, 220, 220), font=font)
    sheet.save(out / f"sheet-{label}.jpg", quality=82)
    print("\n".join(summary))


def frames_rgb(video, fps, w, h):
    cmd = ["ffmpeg", "-v", "error", "-i", str(video), "-vf",
           f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = w * h * 3
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        yield Image.frombytes("RGB", (w, h), buf)
    p.wait()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("outdir"); ap.add_argument("--label")
    a = ap.parse_args()
    analyse(Path(a.video), Path(a.outdir), a.label or Path(a.video).stem)
