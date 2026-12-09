"""One command from episode YAML to an uploaded reel.

  python -m reelmaker.produce episodes/0003-x.yaml            build only (photos, map, voice, music, render)
  python -m reelmaker.produce --next --upload                 take the next queued episode, build, upload, mark published

Queue: an episode is queued when its YAML has `status: ready` and its id is not in episodes/published.json.
Steps are skipped when their output already exists, so a failed run can be resumed.
"""
import os
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PUBLISHED = ROOT / "episodes" / "published.json"


def run(*args: str) -> None:
    print("→", " ".join(args), flush=True)
    subprocess.run([sys.executable, "-m", *args], cwd=ROOT, check=True)


def fetch_photos(ep: dict) -> None:
    from reelmaker import commons
    img = ROOT / "work" / ep["id"] / "img"
    img.mkdir(parents=True, exist_ok=True)
    for name, title in ep.get("photos", {}).items():
        dst = img / f"{name}.jpg"
        if dst.exists():
            continue
        item = commons.by_title(title)
        commons.download(item, dst)
        (img / f"{name}.json").write_text(json.dumps({k: item.get(k) for k in ("title", "page", "author", "license", "url")}, indent=1))
        print(f"  photo {name}: {item.get('author')} · {item.get('license')}", flush=True)
        time.sleep(1)   # be polite to Wikimedia


def build_map(ep: dict) -> None:
    from reelmaker import maptiles
    for sh in ep["shots"]:
        if sh["template"] == "map_zoom":
            out = ROOT / "work" / ep["id"] / "map"
            if (out / "layers.json").exists():
                return
            m = sh["map"]
            maptiles.build(m["lat"], m["lon"], out, [*m.get("pins", []), [m["lat"], m["lon"], m["label"]]])
            return


def write_upload_text(ep_path: Path, ep: dict) -> None:
    """Description and credits from the claims and photo metadata (skipped if hand-written)."""
    dst = ROOT / "episodes" / f"{ep['id']}-upload.md"
    if dst.exists():
        return
    img = ROOT / "work" / ep["id"] / "img"
    used = {s["image"] for s in ep["shots"] if s.get("image")}
    cred = []
    for n in sorted(used):
        f = img / f"{n}.json"
        if f.exists():
            m = json.loads(f.read_text())
            cred.append(f"- {m['title'][5:]} by {m['author']}, {m['license']}: {m['page']}")
    srcs = sorted({u.split(" ")[0] for c in ep["claims"] for u in c["sources"]})
    has_map = any(s["template"] == "map_zoom" for s in ep["shots"])
    dst.write_text(f"""# Upload text for {ep['id']} · {ep['upload_title']}

## Title
{ep['upload_title']}

## Caption (Instagram) / description (YouTube)
{ep['description'].strip()}

{' '.join(ep.get('hashtags', []))}

## Credits (paste in description)
Photos, Wikimedia Commons:
{chr(10).join(cred)}
{"Satellite imagery: Sentinel-2 cloudless 2016 © EOX IT Services GmbH (Copernicus data), CC BY 4.0" + chr(10) if has_map else ""}Music and sound: original.

Sources:
{chr(10).join('- ' + u for u in srcs)}
""")


def produce(ep_path: Path) -> Path:
    ep = yaml.safe_load(ep_path.read_text())
    work = ROOT / "work" / ep["id"]
    out = ROOT / "out" / f"{ep['id']}-{ep['slug']}"
    fetch_photos(ep)
    build_map(ep)
    if not (work / "timeline.json").exists() or ep_path.stat().st_mtime > (work / "timeline.json").stat().st_mtime:
        run("reelmaker.narrate", str(ep_path))
    run("reelmaker.score", str(ep_path))
    if not (out / "upload.mp4").exists() or (out / "upload.mp4").stat().st_mtime < (work / "timeline.json").stat().st_mtime:
        run("reelmaker.compose", str(ep_path), "--render")
    write_upload_text(ep_path, ep)
    return out / "upload.mp4"


def next_episode() -> Path | None:
    done = set(json.loads(PUBLISHED.read_text())) if PUBLISHED.exists() else set()
    for p in sorted((ROOT / "episodes").glob("[0-9][0-9][0-9][0-9]-*.yaml")):
        ep = yaml.safe_load(p.read_text())
        if ep.get("status") == "ready" and ep["id"] not in done:
            return p
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", nargs="?", type=Path)
    ap.add_argument("--next", action="store_true", help="take the next queued episode")
    ap.add_argument("--upload", action="store_true", help="upload to YouTube and Instagram, then mark published")
    ap.add_argument("--privacy", default=os.environ.get("YT_PRIVACY") or "private")
    a = ap.parse_args()
    path = next_episode() if a.next else a.episode
    if path is None:
        print("queue empty: no episode with status: ready left")
        sys.exit(0)
    print("episode:", path.name, flush=True)
    video = produce(path)
    print("video:", video)
    if a.upload:
        run("reelmaker.upload", str(path), "--youtube", "--instagram", "--privacy", a.privacy)
        ep = yaml.safe_load(path.read_text())
        log = ROOT / "episodes" / "uploads" / f"{ep['id']}.json"
        if not log.exists() or not json.loads(log.read_text()):
            print("nothing was uploaded (no secrets?); the episode stays in the queue")
            sys.exit(0)
        done = json.loads(PUBLISHED.read_text()) if PUBLISHED.exists() else []
        PUBLISHED.write_text(json.dumps(sorted(set(done) | {ep["id"]}), indent=1) + "\n")
