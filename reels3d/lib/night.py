"""Draw a 3D reel on the owner's Mac at night (.github/workflows/mac3d.yml).
  python reels3d/lib/night.py queue <reel>   commit and push the reel in reelmaker-private first; it is drawn at the next night render
  python reels3d/lib/night.py get <reel>     the next morning: fetches full.mp4, watch.mp4 and the log, checks them, removes the temporary branch"""
import glob
import json
import os
import subprocess
import sys

PRIV = os.environ.get("REELMAKER_PRIVATE", "/home/user/reelmaker-private")
REPO = "ANANT0419/reelmaker"


def git(*a):
    return subprocess.run(["git", "-C", PRIV, *a], check=True, stdout=subprocess.PIPE, text=True).stdout.strip()


if len(sys.argv) != 3 or sys.argv[1] not in ("queue", "get"):
    sys.exit(__doc__)
cmd, reel = sys.argv[1:]
if cmd == "queue":
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    git("fetch", "-q", "origin", branch)
    if git("status", "--porcelain", "--", f"reels3d/{reel}", "reels3d/kit") or git("rev-parse", "HEAD") != git("rev-parse", "FETCH_HEAD"):
        sys.exit("commit and push reelmaker-private first")
    subprocess.run(["gh", "api", "-X", "POST", f"repos/{REPO}/actions/workflows/mac3d.yml/dispatches", "-f", "ref=main",
                    "-f", f"inputs[reel]={reel}", "-f", f"inputs[branch]={branch}"], check=True)
    print("queued for the night render")
else:
    out = f"{os.environ.get('REEL_WORK', '/tmp/reels')}/{reel}/night"
    os.makedirs(out, exist_ok=True)
    git("fetch", "-q", "origin", f"night/{reel}")
    subprocess.run(f"git -C {PRIV} archive FETCH_HEAD handover | tar -x -C {out} --strip-components=1", shell=True, check=True)
    for f in ("full", "watch"):
        parts = sorted(glob.glob(f"{out}/{f}.a?"))
        if parts:
            with open(f"{out}/{f}.mp4", "wb") as o:
                for p in parts:
                    o.write(open(p, "rb").read())
                    os.remove(p)
    print(open(f"{out}/log.txt").read()[-1500:])
    if os.path.exists(f"{out}/sums"):
        subprocess.run(["sha256sum", "-c", "sums"], cwd=out, check=True)
        git("push", "-q", "origin", "--delete", f"night/{reel}")
        print("in", out)
