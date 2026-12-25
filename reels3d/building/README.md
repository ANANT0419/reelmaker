# Code-made 3D test (Dec 25): "The building that turned"

Owner's yes: Dec 25, project thread. A 17 s engineering story in the simple 3D look of Explorix, made with three.js
in headless Chromium. No GPU, no Mac, no Blender, no downloaded models or footage. Not an episode; nothing here is in the live pipeline.

Shared parts now live in `../lib/` (see `../README.md`); this folder keeps only this film's own files.

- `body.js`: people. Each garment, face and hand is one smooth surface grown from a distance field and bent by a skeleton (`lod: 0` for close-ups, `1` for crowds). `pt.html` + `pt.js` show them on their own.
- `kit.js`: reusable parts (sized boxes, brick and plank textures, `grime()` for stains, arm reach).
- `bell.js`: the scenes, cameras, labels and captions. Every frame is a pure function of time.
- `render.cjs`: frames to JPEG. Run several copies with a different start and the same step to share the work.
- `voice_orpheus.py`: Orpheus 3B voice on CPU (about 4 min a take). `words.py`: checks the words and writes `timeline.json`; cuts and captions follow it, so any voice take drops in. `sound.py`: mix from `reelmaker/score.py`. (`voice.py`, `align.py`: the version 1 Kokoro voice.)

Run it as described in `../README.md` with `REEL=reels3d/building`.

## Claims
| Line | Label | Source |
|---|---|---|
| 11,000 tons, rotated 90 degrees, 1930 | fact | Wikipedia, AT&T Building (Indianapolis); Indiana Historical Society blog |
| Everyone inside still working; phones never stopped | fact | same two (service uninterrupted) |
| More than 4,000 rollers on steel rails; eighteen 75 and 100 ton ratchet screw-jacks, helped by a steam engine and cables; turned on a pivot near one corner | fact, period newspaper | The Press (Christchurch), 15 Mar 1932, p. 13, Papers Past CHP19320315.2.109 |
| 3/8 inch a push | fact, two secondary sources that may share an origin | amusingplanet.com (2019); arch2o.com |
| Pipes and phone lines made flexible | fact | amusingplanet.com; Indiana Historical Society (slack cables) |
| "A month later" | fact, sources differ (30 to 34 days) | Wikipedia |

Simplified: the real move also slid the building 52 ft south and 100 ft west. The model's window layout, crew size, jack shape and
turning direction are illustrative.
