# What we adopt from the tutorial videos

A running summary of `research/tutorials/*.md`. Each tutorial was watched frame by frame (every 0.5 s plus full-res key frames) with a transcript, and every repo was checked on GitHub.

## Batch 1 (videos 01–05, Dec 2026)

### Adopt
| What | From | Why | Status |
|---|---|---|---|
| **HyperFrames** (`heygen-com/hyperframes`, Apache-2.0, 97k ★) as the motion-graphics renderer | 04 | HTML + GSAP → deterministic MP4. CPU only. Built for Claude Code, with skills. Fully open licence, unlike Remotion's tiered licence. | **Tested here:** 5 s 1080×1920 card rendered in 18.6 s on CPU (`experiments/hyperframes-test/`). **Owner decision:** replace "Remotion" in the plan with HyperFrames? |
| **faster-whisper** for word-level timings and transcripts | 04 (Whisper) | Free, MIT, CPU. Lets captions sync to the real TTS audio and lets us transcribe study videos. | Installed and used for these transcripts |
| **yt-dlp** for downloading reference and study videos | 04 | Free, very active. Study only, never re-upload. | Next time it's needed (`pip install yt-dlp`) |
| **A style sheet** (`style/stylesheet.yaml`) built from the reference study | 04 | One source of truth for fonts, palette, caption mode, cut rhythm, easing and music dB, read by every render. | To do next: derive it from `01-reference-study.md` |
| **Storyboard-before-render gate** | 04 | Claude produces a scene list with thumbnails; the owner approves, then the render runs. | Add to the Phase 1 workflow |
| **Hook scorer + slop detector** (`ig-reel/hookscore.py`, `ig-human/detect.py`) | 02 | Free, MIT, stdlib Python. Catches "In this video we'll learn…" openers and AI clichés ("a testament to", "tapestry"), em dashes and invisible characters in scripts and descriptions. | Installed in `.claude/skills/` with four skills: `ig-reel`, `ig-human`, `ig-caption`, `ig-viral`. Use as a lint, not a gate: it rewards "you"-address, which doesn't fit our narrator. |
| **Outlier-multiple trend research** (views ÷ the channel's own median, >3× = signal) | 01, 02 | A better topic signal than raw views. Monthly, by hand or semi-manual, no scraping. | Use when building the topic backlog |
| **Per-account posting rules** (Manual/Auto, daily cap, time window, gap), **tokens in the OS keychain**, a **small per-channel watermark** | 01 | The right shape for the Phase 2 scheduler and template | Noted for Phase 2 |

### Skip
| What | From | Why |
|---|---|---|
| Clipper v2 (stream-clipping auto-poster) | 01 | Not public (comment-gated), "open source" unverified, and it reposts other people's streams, which is the opposite of our original-content model and a demonetisation risk. |
| Open-Generative-AI / "Open Higgsfield" | 03, 05 | MIT app, but the hosted models are paid MuAPI credits ("free/unlimited" is false). Local video needs an NVIDIA/AMD GPU through Wan2GP. Markets itself as "uncensored". |
| Generative-Media-Skills | 03 | Wrapper for the paid muapi.ai API. The original repo is no longer reachable. |
| Engagement skills (`ig-comment`, `ig-reply`, `ig-dm`, …) | 02 | For personal-brand accounts. Automating comments and DMs breaks Instagram's terms. |

### Patterns to watch for in future tutorials
- **"Free" in a reel usually means free app, paid API.** Check the README for API keys, "powered by", credits or a hosted sign-up.
- **Comment-for-link gating** hides the repo. Search GitHub by on-screen strings; if nothing turns up, ask the owner to DM for the link.
- **Name-squatting:** several repos copy a popular name (e.g. `Open-Higgsfield-AI`). Only use the original author's repo.

## Questions for the owner
1. **HyperFrames instead of Remotion** for the motion templates? (Recommended. Remotion stays an option.)
2. **Do you have, or plan, an NVIDIA GPU PC?** It decides whether local image and video generation is worth setting up.
3. Should the `ig-*` skills stay in the repo (project-local), or do you prefer them in your personal `~/.claude/skills/`?
