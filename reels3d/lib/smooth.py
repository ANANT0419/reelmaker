"""python lib/smooth.py reel.mp4 [cuts.json] [fps]: lists what a viewer feels as a crack, with times to go and look at.
JUMP: something leaps between two frames inside a shot. FROZEN: nothing moves for a quarter second or more.
DEAD CUT: a scene change with no melt (right on an impact, wrong elsewhere). Captions are left out. About 20 s for a minute of film."""
import json
import subprocess
import sys

import numpy as np

W, H, FPS = 270, 480, int(sys.argv[3]) if len(sys.argv) > 3 else 60  # 20 for a small test film
film = sys.argv[1]
cuts = json.load(open(sys.argv[2]))["cuts"][1:] if len(sys.argv) > 2 else []
pipe = subprocess.Popen(["ffmpeg", "-v", "error", "-i", film, "-vf", f"fps={FPS},scale={W}:{H}:flags=area", "-pix_fmt", "gray",
                         "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
keep = np.ones((H, W), bool)
keep[int(.71 * H):int(.82 * H)] = False  # the caption band
d, big, last = [0.0], [0.0], None
while len(raw := pipe.stdout.read(W * H)) == W * H:
    now = np.frombuffer(raw, np.uint8).reshape(H, W).astype(np.int16)
    if last is not None:
        diff = np.abs(now - last)[keep]
        d.append(float(diff.mean()))
        big.append(float((diff > 25).mean()))
    last = now
d, big = np.array(d), np.array(big)
near = lambda i: any(-3 <= i - c * FPS <= 12 for c in cuts)
for i in range(3, len(d) - 3):
    around = np.median(np.r_[d[i - 3:i], d[i + 1:i + 4]])
    if d[i] > 2.2 * around and d[i] > .6 and big[i] > .004:
        if d[i] > 10:
            print(f"{i / FPS:7.2f}  DEAD CUT")
        elif not near(i):
            print(f"{i / FPS:7.2f}  JUMP     {d[i]:.1f} against {around:.1f} around it")
start = None
for i, still in enumerate(list(d < .02) + [False]):
    if still and start is None:
        start = i
    elif not still and start is not None:
        if start and i - start >= FPS / 4:
            print(f"{start / FPS:7.2f}  FROZEN   {(i - start) / FPS:.2f} s")
        start = None
