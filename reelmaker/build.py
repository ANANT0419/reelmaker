"""Build one short from an episode YAML.

    python -m reelmaker.build episodes/0001-kailasa-ellora.yaml [--music path.mp3]

Output in out/<id>-<slug>/: final.mp4, upload.json (title, description with
sources and image credits, tags), plus intermediates.
"""
from __future__ import annotations

import argparse
import time
import json
from pathlib import Path

import yaml

from . import commons, render, voice

ROOT = Path(__file__).resolve().parent.parent
GAP = 0.25          # silence between scenes (seconds)


def check(ep: dict) -> None:
    """Refuse to render an episode whose narration is not backed by its claim ledger."""
    ids = {c["id"]: c for c in ep["claims"]}
    for c in ep["claims"]:
        assert c["status"] in ("fact", "tradition", "estimate", "contested"), c
        assert c.get("sources"), f"claim {c['id']} has no source"
    for i, s in enumerate(ep["scenes"], 1):
        assert s.get("claims"), f"scene {i} narrates something with no claim behind it"
        for cid in s["claims"]:
            assert cid in ids, f"scene {i} cites unknown claim {cid}"


def build(path: Path, music: Path | None = None) -> Path:
    ep = yaml.safe_load(path.read_text())
    check(ep)
    out = ROOT / "out" / f"{ep['id']}-{ep['slug']}"
    (out / "img").mkdir(parents=True, exist_ok=True)

    clips, words, credits, t = [], [], [], 0.0
    import numpy as np, soundfile as sf
    audio = []
    for i, sc in enumerate(ep["scenes"], 1):
        # 1. visual
        img = out / "img" / f"{i:02d}.jpg"
        if not img.exists():
            meta = commons.by_title(sc["image"])
            time.sleep(2)  # be polite to Wikimedia
            commons.download(meta, img)
        meta = json.loads(img.with_suffix(".json").read_text())
        credits.append(f"{meta['title'].removeprefix('File:')} by {meta['author']} ({meta['license']}), {meta['page']}")
        # 2. voice
        wav = out / f"vo_{i:02d}.wav"
        dur, ws = voice.speak(sc["say"], wav, voice=ep.get("voice", "am_michael"), speed=ep.get("speed", 1.0))
        data, sr = sf.read(wav)
        audio += [data, np.zeros(int(GAP * sr))]
        words += [(w, s + t, e + t) for w, s, e in ws]
        scene_len = dur + GAP
        # 3. moving picture
        clips.append(render.scene_clip(img, scene_len, sc.get("motion", "push_in"), out / f"clip_{i:02d}.mp4"))
        t += scene_len
        print(f"  scene {i}: {scene_len:4.1f}s  {sc['say'][:60]}…")

    vo = out / "voice.wav"
    sf.write(vo, np.concatenate(audio), sr)
    ass = render.captions_ass(words, ep["title_lines"], t, out / "captions.ass")
    final = render.assemble(clips, vo, ass, out / "final.mp4", music)

    sources = sorted({u for c in ep["claims"] for u in c["sources"]})
    desc = "\n".join([
        " ".join(s["say"] for s in ep["scenes"][:1]),
        "",
        "Sources:", *[f"• {u}" for u in sources],
        "",
        "Images (Wikimedia Commons):", *[f"• {c}" for c in dict.fromkeys(credits)],
        "",
        " ".join(ep.get("hashtags", [])),
    ])
    (out / "upload.json").write_text(json.dumps({
        "title": ep["upload_title"], "description": desc,
        "tags": [h.lstrip("#") for h in ep.get("hashtags", [])],
        "file": str(final), "duration": round(t, 1),
    }, indent=2, ensure_ascii=False))
    print(f"done: {final}  ({t:.1f}s)")
    return final


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", type=Path)
    ap.add_argument("--music", type=Path)
    a = ap.parse_args()
    build(a.episode, a.music)
