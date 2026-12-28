# Shorts and Reels covers (thumbnails chat, 11 Dec 2026)

Owner's question: "How do we make Shorts thumbnails that are catchy, and what should they show? In Studio we have 0% click-through rate."

## 1. What "0% CTR" means for our Shorts

**Short answer: 0% CTR does not mean people see our covers and ignore them. Almost nobody sees the covers at all.**

- Impressions CTR counts only **thumbnail impressions**: a thumbnail on screen for more than 1 s and at least 50% visible, on Home, Search, feeds (Subscriptions, History, Watch Later), Up Next and playlists. CTR = "views that come from counted impressions" divided by those impressions. [YT Help 9314486, 7628154]
- The **Shorts feed** autoplays the video itself. There is no thumbnail and no click there, so the views that matter for us (the Shorts feed) never enter CTR. For the feed, Studio shows **"Shown in feed"** and **"Viewed (vs. swiped away)"**, "the percentage of times viewers viewed your Shorts versus swiped away", now also labelled "Stayed to watch". [YT Help 12220281]
- YouTube itself says CTR for videos under ~100 views or under a week old swings widely, and not to read it right after upload. [7628154]
- **What our own token shows** (Analytics API probe, 11 Dec): views by `insightTrafficSourceType` work. The API **refuses** thumbnail impressions/CTR (`videoThumbnailImpressions`, `videoThumbnailImpressionsClickRate`: "query not supported"). Analytics lags about 2 days, so the Dec 9-11 views (≈12k in the Data API) are not in it yet. Through ~Dec 8 there were only 48 views, almost all from older videos. Re-run on ~Dec 13 to get the Shorts split (SHORTS feed vs YT_SEARCH vs YT_CHANNEL vs SUBSCRIBER). The growth chat owns `stats.py`; this is a suggestion for it: add a `traffic` block (views by `insightTrafficSourceType` × `creatorContentType`).
- **Only in YouTube Studio, not in the API:** impressions, impressions CTR, Shown in feed, Viewed vs swiped away / Stayed to watch.

**What to watch instead of CTR:** Viewed vs swiped away (the feed's "click"), average % viewed, and, once covers are set, the CTR on the Shorts tab, search and Home shelf, which will be small in absolute numbers.

## 2. Where a Short's cover is actually seen

| Surface | Sees the cover? | Lever |
|---|---|---|
| Shorts feed (most views) | No: the video plays. **The first frame** shows while it loads. | First frame, first second |
| Home "Shorts" shelf, Search, Subscriptions, channel Shorts tab, related | Yes, small (~200 px wide on a phone) | Custom thumbnail |
| Instagram Reels tab and feed | The cover (9:16; feed crops the centre 1:1) | `cover_url` at posting |
| Instagram profile grid | Centre 3:4 crop (1080×1440) of the cover | Keep text in the centre band |

## 3. How we found our covers today (the real files)

Our live covers (`i.ytimg.com/vi/<id>/oar2.jpg`, the 1080×1920 cover YouTube auto-picked) are **random mid-video frames**. Most show half a caption: "PLUS OVER A", "IT'S BEEN A", "TWELVE FIFTY.", "RISING SEAS CUT". 0017 and 0021 have **no cover at all** (grey placeholder). And our **first frame is near-black** (a dark starfield) on every Short checked (0002, 0004, 0017, 0023, 0040, 0041). The hook photo fades in from opacity 0 (`compose.py`, ~line 141), and the headline pops in 0.5-1 s later.

Instagram uses `thumb_offset` 0 (the first frame) by default when no `cover_url` is sent, and `instagram.py` sends neither. **So our Instagram covers are probably that black first frame too.** Owner or Instagram chat: please check the @aporia3.14 grid.

## 4. What works (studied from real files, not titles)

Method: YouTube Data API `search.list` (order=viewCount, short, since 1 Sep 2026) for 6 niche queries → 239 Shorts with views. For the top 64 (1.2M-21M views) I pulled the real cover (`oar2.jpg`) and the first frame (`frame0.jpg`) and laid them out on contact sheets. Our reference channel Stories Unarchived was studied the same way (8 Shorts, 9k-2.66M).

What the top 64 covers have in common:
1. **One big subject, close.** A face (a presenter, a deity's face, a devotee, a child), an idol, or one structure that fills the frame. Never a wide scene with small detail.
2. **Little or no text on most covers.** Where there is text, it is 2-5 huge words in the upper-middle, often a question.
3. **Warm, saturated, high contrast.** Gold, saffron, red; dark backgrounds behind bright subjects.
4. **The first frame is designed** on many of them: a title card with a bold 2-5 word question over the subject ("पहाड़ काटकर बना मंदिर!", "NOT RAVAN'S LANKA", "CARVED IN 2015"). The first frame is never black.
5. Most of the top channels lean on AI images and talking heads. That's outside our truth code, and we don't copy it.

Stories Unarchived (2.66M on "Is This the World's First Shiva Temple?"): the covers are auto mid-video frames with caption fragments, just like ours, yet the reel did 2.66M. This confirms that the cover barely moves Shorts-feed views. But **every one of their first frames is a full, bright, designed frame** with the headline already on screen ("CARVED FROM ONE EMERALD", "8 SHIVA TEMPLES / ONE STRAIGHT LINE?"). That is the lever we are missing.

## 5. How a custom cover can be set (verified)

- **YouTube, API:** `thumbnails.set` works for Shorts. Call it "only after the video finishes processing (processingDetails.processingStatus is succeeded)", or the thumbnail "might not be applied to the Short". JPEG/PNG, ≤50 MB, recommended 9:16 (2160×3840; min height 640). [developers.google.com/youtube/v3/docs/thumbnails/set, YT Help 72431]
- **YouTube, by hand:** desktop Studio → Content → Shorts → the Short → Thumbnail → Upload file; or the **Studio app** → Edit thumbnail → Upload. It can be changed after upload. The main YouTube app has no frame picker for Shorts. [72431]
- **Needs a verified channel** (phone verification) for custom thumbnails. **NEEDS OWNER**: confirm at youtube.com/verify. There is also a daily limit on custom thumbnail uploads.
- **Instagram API:** `cover_url` (public JPEG, ≤8 MB, 9:16; "If you specify both cover_url and thumb_offset, we use cover_url") or `thumb_offset` (ms; default 0 = first frame). The feed uses the centre 1:1 of the cover. [Meta: ig-user/media reference]

## 6. Our cover system

**Rules (lint in `reelmaker/cover.py`):**
- One **real photo** of the place, the subject large. A legend gets flat art with a **LEGEND** label; anything unphotographable gets **AI RECONSTRUCTION** (the visual truth code).
- One line of **3-6 words**, a question or a plain surprising fact that **a claim in the episode supports**. Tradition claims go in question form ("Bricks that *float*?"). No emoji, no "😱", no shouting, nothing the video doesn't pay off.
- One accent word in the episode's colour (subject mint / sacred gold), the rest white, with a black stroke and shadow.
- A small kicker with the place name ("HAMPI", "RAMAPPA · 1213 CE").
- Text sits in y 430-900 of 1920: inside the IG feed 1:1 crop, the IG grid 3:4 crop, and clear of the Shorts title and buttons. The words must be readable at Home-shelf size (checked in the review sheet).

**Episode field (optional; without it, defaults come from the hook shot):**
```yaml
cover: {text: "Bricks that *float*?", image: wide, kicker: "RAMAPPA · 1213 CE", color: subject, focus: [0.5, 0.5], kind: photo}
```

**Built (new file, nothing else touched):** `reelmaker/cover.py`. `python -m reelmaker.cover episodes/0052-*.yaml --sheet` writes `out/covers/0052.jpg` plus a review sheet (9:16, IG grid 3:4, IG feed 1:1, Shorts UI overlay, shelf size). Samples for 0002, 0004, 0041, 0050-0055 are on branch **`render/thumbs-covers`** in `review/covers/` (rendered by `covers.yml` on GitHub: Wikimedia rate-limits cloud sessions).

## 7. Changes (owner said yes to all three, Dec 11)

1. **First frame = poster** (`compose.py`): on the opening shot, the photo and the kicker + headline are on screen at frame 0 and only settle (scale, transforms only). No white "boom" flash on frame 0. Every other shot is unchanged. Review builds now save `review/<id>/frame0.jpg` (`review.py`) so the first frame is checked like the rest. Masters already rendered keep their old opening; new renders get it (owner, Dec 11: no re-render of earlier ones).
2. **YouTube thumbnail** (`python -m reelmaker.cover set-youtube`, workflow `covers-set.yml`, every 2 h + on demand): for every uploaded Short without a cover whose processing has `succeeded`, renders the cover, calls `thumbnails.set`, and records it in `status/covers.json`. A 403 (channel not phone-verified, or the daily thumbnail limit) is recorded and retried next run. The first runs back-fill all past uploads.
3. **Instagram cover** (`instagram.py` → `upload.ig_upload(..., cover_url=)`): sends `https://raw.githubusercontent.com/ANANT0419/reelmaker/main/status/covers/<id>.jpg` when that file exists (`covers-set.yml` commits it). If Meta rejects the container with the cover, it retries once without it, so a post is never lost over a cover.
4. **Research step:** write `cover:` (text + image) with the script. Without it, the default is the upload title (6 words or fewer) or the hook's kicker + headline. The lint flags lines over 7 words.

## 8. Poster covers for 3D reels (Dec 28 2026; turned down, see section 9)
Owner: covers must be "very catchy, very precise". Section 6's look (thin type, grey band, small subject, five words) read as weak. Explorix's designed covers use 1 to 4 huge words, white and yellow, one giant subject and strong colour.
- **Pose a picture for the cover, never cut a frame.** Put `reels3d/<reel>/poster.js` next to the reel (examples: cloud, fault, slide): the danger is in view, the subject fills half the width, and the camera is close.
- **2 to 4 words**, Anton, one line white and the key line yellow. Use a number or a short question that the film really answers. One red arrow at most, only to show a distance.
- Words sit between y 265 and 830; nothing that matters in the bottom 22%.
- Judge at 180 px wide, next to the old cover.

```
REEL=reels3d/cloud NODE_PATH=$(npm root -g) node reels3d/lib/poster.cjs <three dir> <pictures> 1 b
python3 reels3d/lib/poster.py <pictures> <out> cloud
```
The output becomes `reels3d/<reel>/cover.jpg`. A cover that is already live changes only when `covers-set.yml` is run with its id.

## 9. Painted covers (Dec 28 2026; approved by the owner; replaces section 8's look)
The owner turned down the plain 3D covers: they should feel real, like the most realistic scenes in modern anime films. First one: the cloud walk.
1. Pose the scene with `poster.cjs` (section 8) and shrink it to 432x768: it fixes the camera and pose.
2. `python3 reels3d/lib/paint.py out.png 5 prompt.txt 576 1024 ref.png` paints over it with FLUX.2 klein 4B (Apache-2.0, free, no account; about 2.5 minutes on 4 CPUs). Try a few seeds and pick one.
3. Paint the pick again at 864x1536 with itself as the reference (about 6 minutes).
4. Check hands, face and feet up close, then add the words: Anton, white and yellow, soft shadow, no thick outline.

**Owner's correction, Dec 28:** scene approved, but the person must look like a real human, not an anime character. For that, skip the 3D reference (it brings the doll's big head back) and paint from words alone: "Live-action blockbuster film still, real photograph, 24mm lens, high camera angle", an adult with natural proportions and an ordinary face, invented, never a real person. Make 5 seeds, pick one, stretch its sky so the head starts near y 600, then repaint at 864x1536. `poster_words.py <design> <picture> <out>` does colour and words; add a design for each reel. Save the finished picture as `covers/<id>.jpg` (the first five are `reels3d/<reel>/cover-final.jpg`): `reelmaker/cover.py` then uses it exactly as it is, on YouTube and Instagram. Run `covers-set.yml` with the id to put it live. Prompts: project files `thumbnails/painted-method/p3.txt` and `h1.txt`.

Since Dec 28 the owner leaves thumbnails to us (no yes needed per cover) and wants different people from reel to reel, so the channel page doesn't look all the same. Painting once at 720x1280 (about 2.5 minutes) and enlarging is sharp enough; the 864x1536 repaint is optional.

Prompt lessons: "photoreal background detail", "realistic lighting" and "real person" give the look; "drawn anime face" turns the whole picture flat, and "wide-eyed, mouth open" at full size gives an ugly photo face. Never name a studio, film or artist.

## Sources
- YouTube Help: Check thumbnail impressions and watch time, https://support.google.com/youtube/answer/9314486
- YouTube Help: Impressions & CTR FAQs, https://support.google.com/youtube/answer/7628154
- YouTube Help: Understand your content performance (Viewed vs swiped away), https://support.google.com/youtube/answer/12220281
- YouTube Help: Add custom thumbnails (Shorts steps, sizes, verification), https://support.google.com/youtube/answer/72431
- YouTube Data API: thumbnails.set, https://developers.google.com/youtube/v3/docs/thumbnails/set
- Meta: IG user media (cover_url, thumb_offset), https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media
- Our probes: branch `probe/thumbs-traffic` (Actions logs; throwaway), contact sheets kept out of the repo (third-party images).
- Not verified: Instagram's own announcement of the 3:4 grid (help pages render client-side). The crop sizes used here are the commonly reported ones; the sheet shows both crops anyway.

### Lessons from the 15 scheduled reels (Dec 28)
- Text-only prompts gave the best people. Name the job, the clothes, the feeling and one odd thing happening.
- When the model keeps getting a shape wrong (it always drew the towing jet nose-on), roughly draw the right shape over its own picture and let it repaint that. One pass fixed it.
- Check wrists for watches in period scenes, ropes for a second strand, and hulls and panels for fake writing.
- Vary the person from cover to cover. Finished covers live in `covers/<id>.jpg`.
