# Owner's reference reels (Dec 20): animated elevation-map "what if" Shorts
Frame sheets (1 frame/s): drain-sea-india-sheet.jpg (65 s, 360p), land-above-1000m-sheet.jpg (54 s, 720p). Videos not committed.

## Common grammar (what makes them gripping)
- **No hard cuts at all** (scene-change detector: 0). One continuous camera over a real 3D terrain/bathymetry globe; every second the *data* changes, so the frame never sits still.
- **A live counter is the spine:** "SEA LEVEL -10 M … -6,500 M" / "KEEP ONLY LAND ABOVE 0 → 490 → 1,000 m", top centre, always on. Viewers stay to see the number move.
- **Escalation:** small step → surprising local payoff → bigger step. Drain: -1 m (coast) → -10 m (walk to Sri Lanka) → -75 m (Mumbai High oil rigs on dry land) → -120 m (20,000 yrs ago, Ice Age; walk Thailand→Bali) → -200 m (shelf 250 km) → -2 km drop → Maldives/Lakshadweep = 4 km mountain range → -5,000 m Ninetyeast Ridge (5,000 km, India's volcanic trail, India outline overlaid) → -6,500 m Java Trench → end question "Which would you walk to first?" (comment bait).
- **Camera:** top-down map → tilts to low oblique 3D flyover for drama (ridges, trench) → back up. Smooth, eased, continuous; fast fly-to between regions (motion blur), globe spin as a transition (Land-above video).
- **Overlays:** place labels pop in, a 2-line headline ("WALK TO SRI LANKA", "160 KM OUT AT SEA", "UP TO 4 KM TALL"), pink route/measure lines drawn on (path Thailand→Bali, distances), small icons (oil rig, people walking, red plug + whirlpool for the opening).
- **Captions:** small, centred, 1-4 words, in sync with voice. Headline + counter carry the meaning.
- **Opening (0-2 s):** a playful action (pulling a plug in the sea / "Imagine every country could only keep…") plus the counter at 0: the premise is clear instantly.
- **Character beats (Land-above video):** countryball-style flags react ("We live here now", "Eighty meters?!"), cartoon interludes (people "Where did my coast go?"), punch-zooms on a flag. Comedy every ~10 s.
- **Facts are concrete and checkable:** cities lost (Denver becomes capital, "exactly one mile up"), % kept (Brazil <2%, Bhutan ~88%, Lesotho 100% "lowest point 1,400 m").

## What we'd need to build this style
- Free elevation data: GEBCO 2024 grid (land + sea floor, ~450 m), or ETOPO 2022; Natural Earth for borders/labels.
- A renderer: shaded relief + water mask at a threshold, animated threshold, 2D map with tilt or true 3D terrain (CPU: e.g. Python + matplotlib/datashader for 2D, or Blender/pyvista for 3D) at 1080x1920, 60 fps.
- Overlay layer in our existing pieces (counter, headline, labels, lines, icons, captions).
