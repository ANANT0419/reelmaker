# Code-made 3D test (Dec 25): "The building that turned"

Owner's yes: Dec 25, project thread. A 15.5 s engineering story in the simple 3D look of Explorix, made with three.js
in headless Chromium. No GPU, no Mac, no Blender, no downloaded models or footage. Not an episode; nothing here is in the live pipeline.

- `kit.js`: reusable parts (sized boxes, brick and plank textures, articulated people, two-bone arm reach).
- `bell.js`: the scenes, cameras, labels and captions. Every frame is a pure function of time.
- `render.cjs`: frames to JPEG. Run several copies with a different start and the same step to share the work.
- `voice.py`, `align.py`, `sound.py`: Kokoro voice, word timing pinned to the real pauses, mix from `reelmaker/score.py`.

Run: `npm i three` in a scratch folder, then
`node render.cjs <scratch>/node_modules/three <out> 1 60 0 927 4` (and 1, 2, 3), then ffmpeg at 60 fps with the mix.

## Claims
| Line | Label | Source |
|---|---|---|
| 11,000 tons, rotated 90 degrees, 1930 | fact | Wikipedia, AT&T Building (Indianapolis); Indiana Historical Society blog |
| Everyone inside still working; phones never stopped | fact | same two (service uninterrupted) |
| On rollers, moved by jacks | fact | Indiana Historical Society blog |
| Mostly hand-operated jacks, 3/8 inch a pump | fact, one secondary source | amusingplanet.com (2019) |
| Pipes and phone lines made flexible | fact | amusingplanet.com; Indiana Historical Society (slack cables) |
| "A month later" | fact, sources differ (30 to 34 days) | Wikipedia |

Simplified: the real move also slid the building 52 ft south and 100 ft west. The model's window layout, crew size, jack shape and
turning direction are illustrative.
