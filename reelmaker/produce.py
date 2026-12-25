"""One command from episode YAML to an uploaded reel.

  python -m reelmaker.produce episodes/0003-x.yaml            build only (photos, map, voice, music, render)
  python -m reelmaker.produce --next --upload                 take the next due episode, build, upload, mark published

Queue (reelmaker/posting.py): an episode is due when its YAML has `status: ready`, its id is not in
episodes/published.json, and episodes/settings/<id>.json says approved, with at least one platform,
and a publish_at that has passed (or none). Platforms, privacy and text overrides come from that file.
Steps are skipped when their output already exists, so a failed run can be resumed.
"""
import argparse
import json
import os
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


def cached_photo_ok(img: Path, name: str, ref: str) -> bool:
    """True if work/<id>/img/<name>.jpg was fetched for this same reference. The cache (and the photo
    caches in render-check.yml and ~/.reelmaker/work on the Mac) is per key, so pointing a key at a new file
    must not reuse the old photo (0033 `temple`, Dec 10). Older sidecars have no `ref`: compare the title."""
    jpg, meta = img / f"{name}.jpg", img / f"{name}.json"
    if not jpg.exists():
        return False
    try:
        m = json.loads(meta.read_text())
    except (OSError, ValueError):
        return False
    if "ref" in m:
        return m["ref"] == ref
    norm = lambda t: str(t or "").removeprefix("File:").replace("_", " ").strip()
    return norm(m.get("title")) == norm(ref)


def fetch_photos(ep: dict) -> None:
    from reelmaker import photos
    img = ROOT / "work" / ep["id"] / "img"
    img.mkdir(parents=True, exist_ok=True)
    for name, title in ep.get("photos", {}).items():
        dst = img / f"{name}.jpg"
        if cached_photo_ok(img, name, title):
            continue
        dst.unlink(missing_ok=True)
        item = photos.fetch(title, dst)
        (img / f"{name}.json").write_text(json.dumps({**item, "ref": title}, indent=1))
        print(f"  photo {name}: {item.get('author')} · {item.get('license')}", flush=True)
        time.sleep(4)   # be polite to the photo hosts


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
    has_map = any(s.get("template") == "map_zoom" for s in ep["shots"])
    dst.write_text(f"""# Upload text for {ep['id']} · {ep['upload_title']}

## Title
{ep['upload_title']}

## Caption (Instagram) / description (YouTube)
{ep['description'].strip()}

{' '.join(ep.get('hashtags', []))}

## Credits (paste in description)
Photos, Wikimedia Commons:
{chr(10).join(cred)}
{"Satellite imagery: Sentinel-2 cloudless 2016 © EOX IT Services GmbH (Copernicus data), CC BY 4.0" + chr(10) if has_map else ""}{"Relief: NOAA ETOPO1 and ETOPO 2022 (public domain). Imagery: NASA Blue Marble Next Generation via NASA GIBS (public domain)." + chr(10) if ep.get("format") == "map" else ""}Music and sound: original.

Sources:
{chr(10).join('- ' + u for u in srcs)}
""")


def produce(ep_path: Path) -> Path:
    ep = yaml.safe_load(ep_path.read_text())
    work = ROOT / "work" / ep["id"]
    out = ROOT / "out" / f"{ep['id']}-{ep['slug']}"
    is_map = ep.get("format") == "map"            # map reels: reelmaker/drain.py (photos only for cutaways)
    fetch_photos(ep)
    if ep.get("format") == "3d":                  # 3D reels: scenes, voice and sound live in reels3d/ (reelmaker/render3d.py)
        if not (out / "upload.mp4").exists():
            run("reelmaker.render3d", str(ep_path))
        write_upload_text(ep_path, ep)
        return out / "upload.mp4"
    if not is_map:
        build_map(ep)
    if not (work / "timeline.json").exists() or ep_path.stat().st_mtime > (work / "timeline.json").stat().st_mtime:
        run("reelmaker.narrate", str(ep_path))
    run("reelmaker.score", str(ep_path))
    if not (out / "upload.mp4").exists() or (out / "upload.mp4").stat().st_mtime < (work / "timeline.json").stat().st_mtime:
        run("reelmaker.drain" if is_map else "reelmaker.compose", str(ep_path), *([] if is_map else ["--render"]))
    write_upload_text(ep_path, ep)
    return out / "upload.mp4"


def next_episode() -> Path | None:
    from reelmaker import posting
    return posting.next_due()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", nargs="?", type=Path)
    ap.add_argument("--next", action="store_true", help="take the next queued episode")
    ap.add_argument("--upload", action="store_true", help="upload to YouTube and Instagram, then mark published")
    ap.add_argument("--privacy", choices=["private", "unlisted", "public"], help="override the episode's setting")
    a = ap.parse_args()
    path = next_episode() if a.next else a.episode
    if path is None:
        print("nothing due: no approved, ready episode whose publish time has passed")
        sys.exit(0)
    if a.upload and not a.next and PUBLISHED.exists():   # "Post now" on something already out: don't render it again
        if yaml.safe_load(path.read_text())["id"] in json.loads(PUBLISHED.read_text()):
            print(f"{path.name} is already published; nothing to do")
            sys.exit(0)
    print("episode:", path.name, flush=True)
    from reelmaker import master
    if a.upload and os.environ.get("GH_TOKEN") and master.get(path):   # render once: post the file that was reviewed
        ep = yaml.safe_load(path.read_text())
        fetch_photos(ep)              # only for the credits; cached photos aren't fetched again
        write_upload_text(path, ep)
        video = master._paths(path)[1]
    else:
        video = produce(path)
    print("video:", video)
    if a.upload:
        from reelmaker import posting
        ep = yaml.safe_load(path.read_text())
        s = posting.load(ep["id"])
        if not s["platforms"]:
            print("no platforms selected for this episode; nothing to upload")
            sys.exit(0)
        # Instagram has no scheduling: reelmaker/instagram.py posts it when the YouTube slot comes up.
        # The master stays until then (cleanup waits for every platform).
        if "youtube" not in s["platforms"]:
            print("YouTube not selected; Instagram posts at its own time (reelmaker/instagram.py)")
        else:
            run("reelmaker.upload", str(path), "--youtube", "--privacy", a.privacy or s["privacy"])
        log = ROOT / "episodes" / "uploads" / f"{ep['id']}.json"
        if "youtube" not in s["platforms"]:
            log.parent.mkdir(exist_ok=True)
            d = json.loads(log.read_text()) if log.exists() else {}
            d.setdefault("instagram_at", __import__("time").time())   # post to Instagram from now on
            log.write_text(json.dumps(d, indent=1))
        if not log.exists() or not json.loads(log.read_text()):
            print("nothing was uploaded (no secrets?); the episode stays in the queue")
            sys.exit(0)
        done = json.loads(PUBLISHED.read_text()) if PUBLISHED.exists() else []
        PUBLISHED.write_text(json.dumps(sorted(set(done) | {ep["id"]}), indent=1) + "\n")
