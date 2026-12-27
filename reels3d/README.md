# 3D reels from code

Vertical 1080x1920, 60 fps films made with three.js in headless Chromium. CPU only: no Mac, no Blender. The upload
pipeline builds one with `reelmaker/render3d.py` when an episode YAML says `format: 3d` and `reel3d: reels3d/<folder>`
(example: `episodes/0093-you-are-the-sea.yaml`). It needs `voice.flac`, `timeline.json` and `sound.py` in that folder.
The owner watches every film before its episode becomes `ready`.

- `lib/`: shared parts. `stage.js` (camera, captions, labels, cues from the voice, water and rock looks), `kit.js` (boxes, textures, stains, arm reach), `body.js` (people), `voice_orpheus.py` (voice takes, about 15 s of work per second of speech), `join.py` (trim, join, speed), `pace.py` (re-spaces a joined track, with its own pause after each sentence, from `gap` and `gaps` in script.json), `words.py` (checks the words, writes `timeline.json`), `render.cjs`.
- `sea/`: "You Are The Sea".  `ship/`: "Why Is This Ship Falling Over?". `building/`: the first test.

## Make one
1. `script.json`: `takes` for the voice, `sentences` in order.
2. Voice ("dan"), then `python lib/join.py voice.wav 1.12 .3 .34 a.wav b.wav ...` and `python lib/words.py voice.wav sea/timeline.json sea/script.json`. Cuts and captions follow the timeline.
3. In a scratch folder `npm i three@0.188`, then run four copies with start frames 0 to 3:
   `REEL=reels3d/sea NODE_PATH=$(npm root -g) node reels3d/lib/render.cjs <scratch>/node_modules/three <out> 1 60 <0-3> <frames> 4`.
   For stills, add a list of times as the last argument and use a small scale such as `.35`.
4. `python sea/sound.py mix.wav voice.wav sea/timeline.json <out>/cuts.json`, then ffmpeg at 60 fps.

Never run the voice and the render together; each slows the other several times over.
