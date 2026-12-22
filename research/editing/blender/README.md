# Blender feasibility test (owner via lead, Dec 22): Zack D. Films style

Scene: "Roman concrete heals itself", 12.3 s, 9 shots (one per 3-4 words), every camera moving, "2,000 YEARS"
inside the scene, Zack-style captions (1-3 words, small, white, centred low). Free CC0 assets only (Poly Haven:
kloofendal_43d_clear_puresky HDRI, chipped_concrete textures). No character: Mixamo needs an Adobe login (the
owner's, on the Mac) and Quaternius (CC0) packs are not direct downloads. Facts: Jackson et al. 2017 (Am. Mineral.),
Seymour/Masic et al. 2023 (Science Advances).

- `roman_concrete.py`: builds and renders the scene (shot times from the narration timeline, cameras on markers).
- `finish.py`: captions, narration + music, 1080x1920.
- `blender-vs-zack.jpg`: side-by-side frames.

## Measured (cloud container, 4 CPU cores, Cycles; EEVEE on software OpenGL was slower: 40 s for an empty frame)
- 370 frames at 540x960, 30 fps, 10 samples + denoise: 2,593 s = **7.0 s per frame, 3.5 min per second of video**.
- Extrapolated to the pipeline's 1080x1920 at 60 fps: about 28 min per second of video, about **21 h for a 45 s reel**
  on 4 cores (the GitHub runner is the same class and stops jobs at 2 h).
- M1 Mac (8 GB, EEVEE on Metal): not measured (no access from this session). Typical for scenes this simple: 1-3 s per
  1080p frame, so roughly 0.75-2.25 h for a 45 s reel at 60 fps; 8 GB limits how heavy a set can be.

## Effort
- This scene: about 1.5 h of iteration (3 passes to get from "grey programmer art" to readable), no character.
- Reusable per reel: the plumbing (timeline to cameras, asset fetch, render, captions, audio): nearly all of it.
  Reusable visuals: almost none. Each Zack-style reel needs its own 10-15 sets, props and acting characters.
- New reel at this quality: 3-6 h of scripting per reel. At Zack's quality (rigged realistic characters that act):
  days of a 3D artist per reel; not something we can script reliably.

## Quality vs Zack
Clearly below: no characters, plain sets, generic light; the story beats read (crack, seawater, lime, crystals,
seal) and the motion is smooth, but it looks like an educational animation, not Zack.
