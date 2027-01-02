# 3D reels from code

Vertical 1080x1920, 60 fps films made with three.js in headless Chromium. CPU only: no Mac, no Blender. The upload
pipeline builds one with `reelmaker/render3d.py` when an episode YAML says `format: 3d` and `reel3d: reels3d/<folder>`
(example: `episodes/0093-you-are-the-sea.yaml`). It needs `voice.flac`, `timeline.json` and `sound.py` in that folder.
The owner watches every film before its episode becomes `ready`.

- `lib/`: shared parts. `stage.js` (camera, captions, labels, cues from the voice, water and rock looks), `kit.js` (boxes, textures, stains, arm reach), `body.js` (people), `voice_orpheus.py` (voice takes, about 15 s of work per second of speech), `join.py` (trim, join, speed), `pace.py` (re-spaces a joined track, with its own pause after each sentence, from `gap` and `gaps` in script.json), `words.py` (checks the words, writes `timeline.json`), `render.cjs`, `smooth.py` (finds jumps, frozen moments and dead cuts in a finished film).
- `sea/`: "You Are The Sea".  `ship/`: "Why Is This Ship Falling Over?". `building/`: the first test.

**New reels start from the kit** in the private repo: `reelmaker-private/reels3d/kit/README.md` (ready people, sets, labels, sounds, and one
command per step). The steps below are what it does underneath.

## On the Mac at night
`python reels3d/lib/night.py queue <reel>` (reel committed and pushed in `reelmaker-private`) puts it in the night queue; "Start night render" on the
dashboard draws everything queued, one after another, with the Mac's graphics chip (`REEL_GPU=metal`, `.github/workflows/mac3d.yml`, `lib/night.sh`).
In the morning the film is in `~/Movies/Reels` on the Mac, and a chat fetches it with `night.py get <reel>`. The Mac must be awake and plugged in.
A render that was cut off carries on from the frames it has. Logs of this public repo show times only.

## Make one
1. `script.json`: `takes` for the voice, `sentences` in order.
2. Voice ("dan"), then `python lib/join.py voice.wav 1.12 .3 .34 a.wav b.wav ...` and `python lib/words.py voice.wav sea/timeline.json sea/script.json`. Cuts and captions follow the timeline.
3. In a scratch folder `npm i three@0.188`, then run four copies with start frames 0 to 3:
   `REEL=reels3d/sea NODE_PATH=$(npm root -g) node reels3d/lib/render.cjs <scratch>/node_modules/three <out> 1 60 <0-3> <frames> 4`.
   For stills, add a list of times as the last argument and use a small scale such as `.35`.
4. `python sea/sound.py mix.wav voice.wav sea/timeline.json <out>/cuts.json`, then ffmpeg at 60 fps.

5. `python lib/smooth.py film.mp4 <out>/cuts.json`: look at every JUMP and FROZEN line and fix the ones nobody planned (a hand that restarts its loop, a prop that appears from nothing).

## Smoothness (owner, Dec 28 2026: like Explorix, Zack D. Films, Knox Clips and the ram pump Short)
A soft blend at each cut was tried first and turned down ("not much of a difference"). What those channels do, seen frame by frame:
- **The camera travels between ideas; it doesn't jump.** The ram pump Short goes tap, bill, switch, buckets in one pan. Zack's lock Short stays in one workshop for its first 14 s: things slide in as others leave.
- **Neighbouring lines share one place.** A new place only when the story really moves there.
- **Every shot makes one big move** (ground to sky, side to top) that speeds up and settles. Ours had crept forward by a hand's width.
- **When Explorix does cut, the lens rushes in for about 0.15 s, blurred, and the next shot is still arriving.**
- **People and things keep moving through it**, so no pose starts from nothing.

How to build it: write the shots of a place as one `shot()` with one `fly([[t,[camera],[looked at],fov],...],{follow})`, keys on the words that need them. Keep the subject in the frame while the camera swings: aim at the subject, not past it. Hold still about 0.3 s on anything that must be read. To change scale, dive into something and come out in the next place in the same colour (`melt:1`).
`run()` in `stage.js` does the rest without asking; `window.SMOOTH={sweep,join,blur,drift,shade}` changes a number, `window.SMOOTH=false` is the old look:
- the rush in and out of each cut (`sweep`). A shot that opens on a white flash, or has `hard:1`, cuts dead: keep that for impacts;
- motion blur on fast camera moves (for fast things under a still camera return `blur:4` from the shot);
- a resting camera wanders by 3 pixels, so nothing freezes;
- shadows start at the lit side, which closes the bright cracks between a thing and its shadow;
- captions fade next to a silence. `nocap:1` hides them for one shot.

Never run the voice and the render together; each slows the other several times over.

## Upload (after the owner's yes for that reel)
The approved file itself goes up; GitHub does not draw it again (`reelmaker/handover.py`).
1. On the chat's own branch, commit and push `episodes/NNNN-slug.yaml` with `status: draft` (copy the newest 3D one) and its `cover.jpg`.
2. `python3 -m reelmaker.handover send episodes/NNNN-slug.yaml <video.mp4>`. Send the full-quality file (`upload.mp4` from the render), never a smaller copy made for watching. It passes through the private repo and starts `masters.yml`, which keeps it as release `master-NNNN` in a minute or two. That release is public.
3. When that run is green, open the PR with `status: ready`. Merging it uploads the reel.

After step 2, change only text, status, times or cover in the YAML. Anything else no longer matches the video, and posting would draw it again.
If the handover fails, the old way still works: run `render-check` with `where: github` (45 to 90 minutes) in place of step 2.
