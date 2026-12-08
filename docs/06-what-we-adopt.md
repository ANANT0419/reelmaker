# What we adopt from the tutorial videos

A running summary of `research/tutorials/*.md`. Each tutorial was watched frame by frame (every 0.5 s plus full-res key frames) with a transcript, and every repo was checked on GitHub.

## Batch 1 (videos 01–05, Dec 2026)

### Adopt
| What | From | Why | Status |
|---|---|---|---|
| **HyperFrames** (`heygen-com/hyperframes`, Apache-2.0, 97k ★) as the motion-graphics renderer | 04 | HTML + GSAP → deterministic MP4. CPU only. Built for Claude Code, with skills. Fully open licence, unlike Remotion's tiered licence. | **Tested here:** 5 s 1080×1920 card rendered in 18.6 s on CPU (`experiments/hyperframes-test/`). **Decided (owner): HyperFrames replaces Remotion.** |
| **faster-whisper** for word-level timings and transcripts | 04 (Whisper) | Free, MIT, CPU. Lets captions sync to the real TTS audio and lets us transcribe study videos. | Installed and used for these transcripts |
| **yt-dlp** for downloading reference and study videos | 04 | Free, very active. Study only, never re-upload. | Next time it's needed (`pip install yt-dlp`) |
| **A style sheet** (`style/stylesheet.yaml`) built from the reference study | 04 | One source of truth for fonts, palette, caption mode, cut rhythm, easing and music dB, read by every render. | **Done:** `style/stylesheet.yaml` v1 (colours are estimates; sample frames to refine) |
| **Storyboard-before-render gate** | 04 | Claude produces a scene list with thumbnails; the owner approves, then the render runs. | Add to the Phase 1 workflow |
| **All 13 Instagram skills** (`.claude/skills/ig-*`, MIT) for the owner's upload account | 02 | Hooks and scripts with a scorer, captions, a slop check, niche research (outlier method), weekly plans, profile score, analytics audit, repurposing, and drafts for replies and DMs. They only write; the owner posts. | Installed. Fill `templates/instagram/voice.md` once. The hook scorer is a lint, not a gate: it rewards "you"-address, which doesn't fit our narrator. |
| **Outlier-multiple trend research** (views ÷ the channel's own median, >3× = signal) | 01, 02 | A better topic signal than raw views. Monthly, by hand or semi-manual, no scraping. | Use when building the topic backlog |
| **Per-account posting rules** (Manual/Auto, daily cap, time window, gap), **tokens in the OS keychain**, a **small per-channel watermark** | 01 | The right shape for the Phase 2 scheduler and template | Noted for Phase 2 |

### Skip
| What | From | Why |
|---|---|---|
| Clipper v2 (stream-clipping auto-poster) | 01 | Not public (comment-gated), "open source" unverified, and it reposts other people's streams, which is the opposite of our original-content model and a demonetisation risk. |
| Open-Generative-AI / "Open Higgsfield" | 03, 05 | MIT app, but the hosted models are paid MuAPI credits ("free/unlimited" is false). Local video needs an NVIDIA/AMD GPU through Wan2GP. Markets itself as "uncensored". |
| Generative-Media-Skills | 03 | Wrapper for the paid muapi.ai API. The original repo is no longer reachable. |

### Patterns to watch for in future tutorials
- **"Free" in a reel usually means free app, paid API.** Check the README for API keys, "powered by", credits or a hosted sign-up.
- **Comment-for-link gating** hides the repo. Search GitHub by on-screen strings; if nothing turns up, ask the owner to DM for the link.
- **Name-squatting:** several repos copy a popular name (e.g. `Open-Higgsfield-AI`). Only use the original author's repo.

### Follow-ups
- **Higgsfield alternatives, "free unofficially"?** No legitimate free cloud route. Every fork needs a paid key, and "free" cloud versions rely on other people's keys or farmed trials. Truly free means your own GPU (OpenJutsu, ComfyUI, LTX Desktop). Details in `research/tutorials/03-open-generative-ai.md`.
- **Installed (owner OK): `JimmySadek/video-fetcher-to-markdown`** (MIT, 552 ★, commit `b21f705`) as `.claude/skills/video-fetcher`. It turns a video URL (Instagram, YouTube, TikTok…) or a local file into a transcript plus frames, no API key. I reviewed the code: it only calls yt-dlp, ffmpeg and YouTube, and uploads nothing. **Local patch:** added a `ct2` engine (`whisper-ctranslate2`, faster-whisper, CPU) because the OpenAI whisper CLI needs PyTorch, which clashes with Python 3.13 here. Setup: `pip install yt-dlp whisper-ctranslate2`. **Tested:** clean timestamped transcripts of tutorial 04 (English) and 02 (Hindi with `--lang hi`, nearly word-perfect, far better than the `small` model used in batch 1). CPU, a few minutes per reel.
- **Skipped: `ScrapeCreators/social-media-research-skills`** (MIT, 9k ★). Strong research skills, but every call needs a paid ScrapeCreators API key.
