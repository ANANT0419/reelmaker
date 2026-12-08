# How we produce many videos for free (research, Dec 2026)

Short answer: **Claude researches and writes; free open-source tools do everything else, offline.** Claude does not generate video or voice itself, and it doesn't need to: the reference short is narrated stills with slow camera moves and captions, which a script plus ffmpeg reproduces exactly.

## Pipeline and the tool at each stage

| Stage | Pick (free) | Runs | Notes |
|---|---|---|---|
| Topic research and fact-checking | **Claude** (this project, scheduled) | cloud | The one place an LLM adds real value. One session can research a whole week of episodes in one batch, which keeps token use low. A fully offline alternative is a local LLM via Ollama, but research quality drops a lot, and research is our differentiator. |
| Script and claim ledger | Claude → `episodes/*.yaml` | cloud | Checked by `build.py` (no unsourced lines) |
| Voice | **Kokoro-82M** (Apache-2.0) via `kokoro-onnx` | **offline, CPU** | Already working in this repo, about 40 s of CPU per 10 s of speech on 4 cores. It has Hindi voices too. Alternative: CosyVoice2 (Apache-2.0, multilingual, can clone a voice). Avoid models with "open code, non-commercial weights". |
| Real photos | **Wikimedia Commons** (CC-BY / CC-BY-SA / PD) | online | `reelmaker/commons.py`. Credits are written into the description automatically. |
| Image/video "studios" (Open-Generative-AI and its Higgsfield clones) | Not used. The apps are free, but cloud generation is paid (MuAPI or other keys). The only truly free route is local models on your own GPU. See `research/tutorials/03-open-generative-ai.md`. | GPU or paid | Revisit if a GPU PC arrives |
| AI illustrations | **FLUX.1-schnell** (Apache-2.0) or SDXL locally | GPU (≥12 GB VRAM) | Without a GPU, use your connected **Canva** account's image generation (in your plan's limits). |
| AI motion (optional) | **Wan 2.2 TI2V-5B** (Apache-2.0, 24 GB GPU) · **LTX-2.3** (runs on consumer GPUs) · HunyuanVideo 1.5 (~14 GB, restrictive licence) | GPU | Only for 2–3 s "hero" moments. Stills with camera moves are fine for this genre. |
| Edit, captions, render | **ffmpeg** + ASS subtitles (this repo) | offline, CPU | about 1.5 min of render per short on 4 CPU cores |
| Motion graphics (templates) | **HyperFrames** (`heygen-com/hyperframes`, Apache-2.0): HTML + GSAP → MP4, with Claude Code skills. *Chosen over Remotion (owner, Dec 2026).* | offline, CPU | Tested Dec 2026: 5 s 1080×1920 card in 18.6 s. Needs Node ≥22.19 and FFmpeg. Disable telemetry (`npx hyperframes telemetry disable`). See `docs/06-what-we-adopt.md`. |
| Transcripts and word timings | **faster-whisper** (MIT) | offline, CPU | For caption sync and for studying reference videos |
| Download references to study | **yt-dlp** (Unlicense) | online | Study only, never re-upload |
| Script lint | `.claude/skills/ig-reel/hookscore.py`, `ig-human/detect.py` (MIT) | offline | Hook strength and AI-slop check. Advisory only. |
| Music | YouTube Audio Library or Pixabay Music, downloaded once into `assets/music/` | offline | Ducked under the voice automatically (`--music`) |
| Upload to YouTube | YouTube Data API v3 `videos.insert` | online | Free. **Catch:** uploads from an *unverified* API project are locked to **private** until Google audits the project, so apply for the audit early. The daily quota limits uploads per day; check the current per-upload cost in Google's quota calculator. |
| Upload to Instagram | Instagram Graph API (Reels: container → publish) | online | Needs an **Instagram Business or Creator account** linked to a Facebook Page, and a Meta app. Limit is about 50 API posts per 24 h. There is an API flag to disclose AI-generated content. |
| Scheduling | **GitHub Actions** cron (free on public repos; 2,000 min/month private) **or** your PC's Task Scheduler/cron **or** a Claude Code scheduled task | either | Rendering fits easily in Actions' free CPU runners |

## Do we need a GPU?
**No, not for v1.** Real photos + Kokoro + ffmpeg run on any laptop or a free CI runner. A GPU (yours, or a rented one for a few dollars per batch) only matters once we add AI illustrations or motion at volume.

## Volume: a frank warning
7–15 shorts per day per platform is possible technically, but:
- **YouTube's "inauthentic content" monetisation policy** (formerly "repetitious content") targets mass-produced, templated videos. Volume with a samey look is the fastest way to get demonetised.
- Research quality is the moat. Fifteen videos a day at the bar in `02-content-bible.md` is not realistic. **2–3 excellent videos a day** will out-grow 15 mediocre ones.
- Plan: start at **1/day manual upload** (your review step), move to 2–3/day automated once 20+ episodes pass review without edits.

Sources: [LTX-2 (Wikipedia)](https://en.wikipedia.org/wiki/LTX-2), [Thunder Compute – open video models](https://www.thundercompute.com/blog/best-open-source-ai-video-generation-models), [reapi – local GPU video models 2026](https://reapi.ai/blog/best-open-source-ai-video-models-local-gpu-2026), [AssemblyAI – open-source TTS](https://www.assemblyai.com/blog/free-open-source-text-to-speech), [Meta – IG content publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing/), [Meta – publishing limit](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit), [Postproxy – Reels/Shorts publishing APIs](https://postproxy.dev/blog/instagram-reels-vs-tiktok-vs-youtube-shorts-publishing-via-api/)
