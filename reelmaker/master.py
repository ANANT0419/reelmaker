"""Render once: keep the reviewed full-quality video and post that same file.

The review build (render-check.yml) calls `put` after a reel renders. It stores out/<id>-<slug>/upload.mp4
as an asset of a GitHub release named master-<id>, with a fingerprint in the release notes. The post run
(produce.yml) calls `get` first: if the fingerprint still matches, it downloads that file instead of
rendering again. The fingerprint covers the episode YAML, the code and templates under reelmaker/ that make
the video, and style/, so any change that could alter the picture or sound makes it miss, and the reel is
rendered fresh. Files that only post, review or plan (NOT_RENDER) are left out, so fixing them keeps masters.

  python -m reelmaker.master put episodes/0006-fax-1843.yaml
  python -m reelmaker.master get episodes/0006-fax-1843.yaml     exit 0 = got it, 1 = must render
  python -m reelmaker.master check episodes/0006-fax-1843.yaml   same answer, without downloading (lets
                                                                 produce.yml skip the render toolchain)

Needs the gh CLI and GH_TOKEN (the workflow's own token, contents: write). Masters are prerelease assets in
this private repo; they don't count against Actions minutes.
"""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
# these never change the video; anything else under reelmaker/ (new files too) is in the fingerprint
NOT_RENDER = {f"reelmaker/{n}.py" for n in ("master", "posting", "upload", "review", "dots", "score", "scout")}


def fingerprint(ep_path: Path) -> str:
    # the status line changes after review (draft -> ready) without changing the video, so it is left out
    text = "".join(l for l in Path(ep_path).read_text().splitlines(True) if not l.startswith("status:"))
    h = hashlib.sha256(text.encode())
    files = subprocess.run(["git", "ls-files", "reelmaker", "style"], cwd=ROOT, capture_output=True,
                           text=True, check=True).stdout.split()   # tracked files only: same set on every runner
    for f in sorted(set(files) - NOT_RENDER):
        h.update(f.encode())
        h.update((ROOT / f).read_bytes())
    return h.hexdigest()[:16]


def _gh(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *args], cwd=ROOT, capture_output=True, text=True)


def _paths(ep_path: Path) -> tuple[str, Path]:
    ep = yaml.safe_load(Path(ep_path).read_text())
    return f"master-{ep['id']}", ROOT / "out" / f"{ep['id']}-{ep['slug']}" / "upload.mp4"


def put(ep_path: Path) -> bool:
    tag, video = _paths(ep_path)
    if not video.exists():
        print("master: no video to keep", file=sys.stderr)
        return False
    fp = fingerprint(ep_path)
    if _gh("release", "view", tag).returncode != 0:
        r = _gh("release", "create", tag, "--prerelease", "--title", tag, "--notes", "pending")
        if r.returncode != 0:
            print("master: could not create release:", r.stderr.strip(), file=sys.stderr)
            return False
    # notes first say "pending", so a half-uploaded asset never matches a fingerprint
    _gh("release", "edit", tag, "--notes", "pending")
    r = _gh("release", "upload", tag, str(video), "--clobber")
    if r.returncode != 0:
        print("master: upload failed:", r.stderr.strip(), file=sys.stderr)
        return False
    _gh("release", "edit", tag, "--notes", f"fingerprint {fp}")
    print(f"master: kept {video.name} as {tag} ({fp})")
    return True


def check(ep_path: Path) -> bool:
    tag, _ = _paths(ep_path)
    r = _gh("release", "view", tag, "--json", "body", "--jq", ".body")
    if r.returncode != 0 or r.stdout.strip() != f"fingerprint {fingerprint(ep_path)}":
        print(f"master: no matching reviewed render for {tag}; rendering", flush=True)
        return False
    return True


def get(ep_path: Path) -> bool:
    tag, video = _paths(ep_path)
    if not check(ep_path):
        return False
    video.parent.mkdir(parents=True, exist_ok=True)
    r = _gh("release", "download", tag, "--pattern", "upload.mp4", "--dir", str(video.parent), "--clobber")
    if r.returncode != 0 or not video.exists() or video.stat().st_size < 100_000:
        print("master: download failed; rendering:", r.stderr.strip(), flush=True)
        return False
    print(f"master: using the reviewed render {tag} ({video.stat().st_size // 1_000_000} MB)", flush=True)
    return True


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("put", "get", "check") or not os.environ.get("GH_TOKEN"):
        sys.exit("usage: GH_TOKEN=… python -m reelmaker.master put|get|check episodes/NNNN-slug.yaml")
    ok = {"put": put, "get": get, "check": check}[sys.argv[1]](Path(sys.argv[2]))
    sys.exit(0 if ok else 1)
