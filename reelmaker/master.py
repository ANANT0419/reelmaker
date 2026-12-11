"""Render once: keep the reviewed full-quality video and post that same file.

The review build (render-check.yml) calls `put` after a reel renders. It stores out/<id>-<slug>/upload.mp4
as an asset of a GitHub release named master-<id>, with a fingerprint in the release notes. The post run
(produce.yml) calls `get` first: if the fingerprint still matches, it downloads that file instead of
rendering again. The fingerprint covers only what the episode asks for (the YAML minus text that never
reaches the picture: status, checks, claims, titles, description, hashtags, photos_wanted). Code changes do
NOT invalidate a master: the owner approved that exact file, so it is what gets posted (owner, Dec 9: render
each reel once). To re-render one on purpose (e.g. a visual bug fixed in a template), run `drop` and push
it to a render/* branch again.

  python -m reelmaker.master put episodes/0006-fax-1843.yaml
  python -m reelmaker.master get episodes/0006-fax-1843.yaml     exit 0 = got it, 1 = must render
  python -m reelmaker.master check episodes/0006-fax-1843.yaml   same answer, without downloading (lets
                                                                 produce.yml skip the render toolchain)
  python -m reelmaker.master drop episodes/0006-fax-1843.yaml    forget the master (next post renders fresh)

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
# episode fields that never reach the picture or sound: editing them keeps the master
TEXT_ONLY = {"status", "checks", "claims", "upload_title", "description", "hashtags", "photos_wanted",
             "special", "special_at",   # posting time only (trend specials, docs/16-trends.md)
             "cover"}   # the thumbnail (reelmaker/cover.py), not in the video


def fingerprint(ep_path: Path) -> str:
    import json
    ep = yaml.safe_load(Path(ep_path).read_text())
    keep = {k: v for k, v in ep.items() if k not in TEXT_ONLY}
    return "ep-" + hashlib.sha256(json.dumps(keep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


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


def drop(ep_path: Path) -> bool:
    tag, _ = _paths(ep_path)
    r = _gh("release", "edit", tag, "--notes", "dropped (re-render on next build)")
    print(f"master: {tag} dropped" if r.returncode == 0 else f"master: no {tag}")
    return r.returncode == 0


def relabel(ep_path: Path) -> bool:
    """One-off (Dec 9) when the fingerprint rule changed: mark an existing, finished master as matching
    the episode as it is now. Only for masters already rendered from this same YAML."""
    tag, _ = _paths(ep_path)
    r = _gh("release", "view", tag, "--json", "body", "--jq", ".body")
    if r.returncode != 0 or not r.stdout.startswith("fingerprint "):
        print(f"master: {tag} has no finished master ({r.stdout.strip() or r.stderr.strip()})")
        return False
    fp = fingerprint(ep_path)
    _gh("release", "edit", tag, "--notes", f"fingerprint {fp}")
    print(f"master: {tag} relabelled {r.stdout.strip()} -> {fp}")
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
    if len(sys.argv) != 3 or sys.argv[1] not in ("put", "get", "check", "drop", "relabel") or not os.environ.get("GH_TOKEN"):
        sys.exit("usage: GH_TOKEN=… python -m reelmaker.master put|get|check|drop|relabel episodes/NNNN-slug.yaml")
    ok = {"put": put, "get": get, "check": check, "drop": drop, "relabel": relabel}[sys.argv[1]](Path(sys.argv[2]))
    sys.exit(0 if ok else 1)
