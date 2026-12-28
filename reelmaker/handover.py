"""Upload the finished video itself, instead of drawing the reel a second time on GitHub.

A cloud chat makes the video and the owner approves it, but the chat can't create GitHub releases. So it passes the
file through the PRIVATE repo, and masters.yml (which can) keeps it as master-<id>. Posting then uses it as usual.

  python -m reelmaker.handover send episodes/0107-the-knob.yaml video.mp4     in the chat, only after the owner's yes
  python -m reelmaker.handover send ... --check                               the whole trip, but no release at the end
  python -m reelmaker.handover receive episodes/0107-the-knob.yaml <commit>   on GitHub (masters.yml)

send: the video goes as one commit of 45 MB parts on top of the chat's own branch in reelmaker-private, then
masters.yml is started on the chat's branch here (episode file committed and pushed first).
receive: joins the parts, compares the checksum and the episode's fingerprint, keeps the release, and takes the commit
off the private branch again. The release is public, so this starts only once the upload is approved.
Steps for a chat: reels3d/README.md, "Upload".
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from reelmaker import cleanup, master

ROOT = master.ROOT
REPO = "ANANT0419/reelmaker"
PRIVATE = "ANANT0419/reelmaker-private"
PART = 45_000_000      # GitHub warns above 50 MB a file and refuses above 100
DIR = "handover"       # folder of the parts inside the private commit


def git(repo: Path, *args: str, **kw) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, stdout=subprocess.PIPE, text=True, **kw).stdout.strip()


def sha256(f: Path) -> str:
    with f.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def problems(video: Path) -> list[str]:
    """Why this file should not be posted (empty = fine)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate:format=duration", "-of", "json",
                        str(video)], capture_output=True, text=True)
    if r.returncode:
        return ["not a readable video"]
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    want = {"codec_name": "h264", "width": 1080, "height": 1920, "pix_fmt": "yuv420p", "r_frame_rate": "60/1"}
    bad = [f"{k} is {v.get(k)}, not {w}" for k, w in want.items() if v.get(k) != w]
    if not any(s["codec_type"] == "audio" for s in d["streams"]):
        bad.append("no sound")
    if float(d["format"].get("duration", 0)) > 180:
        bad.append("longer than 3 minutes, so not a Short")
    full = video.parent / "masters" / f"{video.stem}-full.mp4"
    if full.exists():
        bad.append(f"this is the smaller copy; send {full}")
    return bad


def pack(repo: Path, branch: str, ep_path: Path, video: Path) -> str:
    """One commit with the video in parts on top of `branch` (or main, if the branch isn't there yet). No checkout."""
    heads = dict(reversed(x.split("\t")) for x in git(repo, "ls-remote", "origin", f"refs/heads/{branch}", "refs/heads/main").splitlines())
    parent = heads.get(f"refs/heads/{branch}") or heads["refs/heads/main"]
    git(repo, "fetch", "-q", "origin", parent)
    if DIR in git(repo, "ls-tree", "--name-only", parent).split():
        sys.exit(f"an earlier handover is still on {branch} in the private repo: receive it, or take that commit off, first")
    env = {**os.environ, "GIT_INDEX_FILE": str(Path(tempfile.mkdtemp()) / "index")}
    git(repo, "read-tree", parent, env=env)

    def add(name: str, data: bytes) -> None:
        blob = subprocess.run(["git", "-C", str(repo), "hash-object", "-w", "--stdin"], input=data, check=True,
                              stdout=subprocess.PIPE).stdout.decode().strip()
        git(repo, "update-index", "--add", "--cacheinfo", f"100644,{blob},{DIR}/{name}", env=env)

    n = 0
    with video.open("rb") as fh:
        while data := fh.read(PART):
            add(f"part{n:02d}", data)
            n += 1
    add("manifest.json", json.dumps({"episode": ep_path.stem, "fingerprint": master.fingerprint(ep_path), "branch": branch,
                                     "parts": n, "size": video.stat().st_size, "sha256": sha256(video)}, indent=1).encode())
    return git(repo, "commit-tree", git(repo, "write-tree", env=env), "-p", parent, "-m", f"handover {ep_path.stem} (temporary)")


def send(ep_path: Path, video: Path, repo: Path, check_only: bool) -> None:
    branch = git(ROOT, "rev-parse", "--abbrev-ref", "HEAD")
    if branch in ("main", "HEAD"):
        sys.exit("run this on the chat's own branch, not main")
    if bad := problems(video):
        sys.exit("not sent: " + "; ".join(bad))
    rel = ep_path.resolve().relative_to(ROOT)
    git(ROOT, "fetch", "-q", "origin", branch)
    there = subprocess.run(["git", "-C", str(ROOT), "show", f"FETCH_HEAD:{rel}"], capture_output=True)
    if there.returncode or there.stdout != ep_path.read_bytes():
        sys.exit(f"commit and push {rel} on {branch} first: GitHub checks the video against it")
    commit = pack(repo, branch, ep_path, video)
    git(repo, "push", "-q", "origin", f"{commit}:refs/heads/{branch}")
    print(f"sent {video.name} ({video.stat().st_size // 1_000_000} MB) as private commit {commit[:10]}", flush=True)
    subprocess.run(["gh", "api", "-X", "POST", f"repos/{REPO}/actions/workflows/masters.yml/dispatches", "-f", f"ref={branch}",
                    "-f", f"inputs[cmd]={'receive-check' if check_only else 'receive'}",
                    "-f", f"inputs[episodes]={ep_path.stem}", "-f", f"inputs[commit]={commit}"], check=True)
    print(f"masters.yml started on {branch}; when it is green, set status: ready and merge")


def unpack(repo: Path, commit: str, ep_path: Path, video: Path) -> dict:
    """Write the video and return its manifest; stops on anything that doesn't match."""
    def blob(name: str) -> bytes:
        return subprocess.run(["git", "-C", str(repo), "cat-file", "blob", f"{commit}:{DIR}/{name}"], check=True,
                              stdout=subprocess.PIPE).stdout
    m = json.loads(blob("manifest.json"))
    if m["episode"] != ep_path.stem or m["fingerprint"] != master.fingerprint(ep_path):
        sys.exit("handover: this video was sent for a different version of the episode")
    video.parent.mkdir(parents=True, exist_ok=True)
    tmp = video.with_name("part.mp4")
    with tmp.open("wb") as fh:
        for i in range(m["parts"]):
            fh.write(blob(f"part{i:02d}"))
    if tmp.stat().st_size != m["size"] or sha256(tmp) != m["sha256"]:
        sys.exit("handover: the video arrived damaged")
    tmp.replace(video)
    return m


def tidy(repo: Path, commit: str, branch: str) -> None:
    """Take the handover commit off the private branch, unless something was added after it."""
    parent = git(repo, "rev-parse", f"{commit}^")
    r = subprocess.run(["git", "-C", str(repo), "push", "-q", f"--force-with-lease=refs/heads/{branch}:{commit}", "origin",
                        f"{parent}:refs/heads/{branch}"], capture_output=True, text=True)
    print("handover: private copy removed" if r.returncode == 0 else "handover: private copy NOT removed (the branch moved on)")


def receive(ep_path: Path, commit: str, repo: Path, check_only: bool) -> None:
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        sys.exit("handover: bad commit")
    tag, video = master._paths(ep_path)
    if not check_only and tag.removeprefix("master-") in cleanup.posted():
        sys.exit("handover: this reel is already posted")
    git(repo, "fetch", "-q", "--depth=2", "origin", commit)
    m = unpack(repo, commit, ep_path, video)
    print(f"handover: {m['episode']} arrived whole ({m['size'] // 1_000_000} MB, {m['fingerprint']})", flush=True)
    if check_only:
        print("handover: check only, no release made")
    elif not master.put(ep_path):
        sys.exit("handover: the release could not be made; the private copy is kept, so this run can be repeated")
    tidy(repo, commit, m["branch"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["send", "receive"])
    ap.add_argument("episode", type=Path)
    ap.add_argument("what", help="send: the video file; receive: the private commit")
    ap.add_argument("--private", type=Path, help="checkout of reelmaker-private (default: next to this repo, or private/)")
    ap.add_argument("--check", action="store_true", help="the whole trip, but make no release")
    a = ap.parse_args()
    repo = a.private or next((p for p in (ROOT / "private", ROOT.parent / "reelmaker-private") if (p / ".git").exists()), None)
    if repo is None:
        sys.exit(f"no checkout of {PRIVATE} found; pass --private")
    if a.cmd == "send":
        send(a.episode, Path(a.what), repo, a.check)
    else:
        receive(a.episode, a.what, repo, a.check)
