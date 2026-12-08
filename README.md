# reelmaker

Researched, original, non-cringe heritage shorts for YouTube Shorts and Instagram Reels, rendered offline with free tools.

```
topic → research + claim ledger (Claude) → episodes/NNNN.yaml
      → images (Wikimedia Commons / AI) → voice (Kokoro, offline)
      → Ken Burns + captions + title (ffmpeg) → out/NNNN/final.mp4 + upload.json
      → (later) auto-upload to YouTube + Instagram on a schedule
```

## Quick start
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
./scripts/get-models.sh                 # Kokoro voice model, ~350 MB, one time
python -m reelmaker.build episodes/0001-kailasa-ellora.yaml
# optional: --music assets/music/track.mp3  (ducked under the voice)
```
This needs ffmpeg and the Inter font (`fonts-inter` on Debian/Ubuntu).

## Docs
- [01 Reference study](docs/01-reference-study.md): what makes the reference short work, beat by beat
- [02 Content bible](docs/02-content-bible.md): niche, formats, script rules, the cringe list, visual identity
- [03 Tools and free options](docs/03-tools-and-free-options.md): how we make volume for free, and the limits
- [04 Roadmap](docs/04-roadmap.md)

## Episode file
See `episodes/0001-kailasa-ellora.yaml`. Every scene cites claims; every claim has a status (`fact` / `tradition` / `estimate` / `contested`) and a source. The build refuses to render a scene with no claim behind it.
