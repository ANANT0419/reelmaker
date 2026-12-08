# 04: "All the top creators are editing with Claude" (4-step pipeline)

- **File:** `Video-67546.mp4`, 65 s. English voice-over, presenter plus animated UI mock-ups. Studied from frames, key frames and a clean Whisper transcript. Creator handle not shown. CTA at 1:02: comment "Edit" for the full prompts.
- **Most useful video of this batch.** Its tool picks are real and free, and the workflow matches ours.

## Steps, exactly as shown
1. **Setup (0:07–0:16).** Download the Claude desktop app. Make a folder `AI Video Editor` with three folders inside: `Raw Footage`, `Reference`, `Export`. Open it in a local chat ("Claude · Local").
2. **Tools (0:17–0:34).** Four GitHub cards:
   - **HyperFrames**, "for motion graphics": `github.com/heygen-com/hyperframes`, "HTML in, motion graphics out · open source · free", shown at 75.7k ★
   - **FFmpeg**, "for cuts & editing": `ffmpeg -i raw.mov -c:v libx264 edit.mp4`
   - **Whisper**, "for captions": "Speech to word-level captions"
   - **yt-dlp**, "to download & study": `instagram.com/reel/…` → Download
   - The prompt is shown verbatim, with the four links attached: **"Install these 4 tools and set them up in my AI Video Editor folder"**. The links are `heygen-com/hyperframes`, `ffmpeg.org`, `openai/whisper` and `yt-dlp/yt-dlp`.
3. **Style (0:34–0:48).** "Give Claude 3–5 reels from a creator you like". It breaks down the editing style "from fonts to sound design" (Fonts, Colors, Captions, Transitions, Sound design). Prompt: **"Turn these reels into a style sheet"**. The output card, *"Your style sheet, v1, built from 5 reels"*:
   - FONTS: serif / italic serif / sans
   - COLOURS: `#0A0807 #B39B66 #E8E3D8 #FF7A1F` ("gold + your orange")
   - CAPTIONS: word by word, blur-in · 0.2 s each
   - CUTS: every 1.5–2 s
   - MOTION: ease-out · 0.3 s
   - MUSIC: under voice · −12 dB
   - Buttons: Approve / Request changes
4. **Edit (0:48–1:01).** Drop in `raw_footage.mp4` and prompt **"Edit this video using my style sheet"**. Claude returns a **Storyboard, 6 scenes** (01 Hook, desk + corkboard · 02 Answer, pipeline reveal · 03 Setup, app + folders · 04 Tools, GitHub + live demos · 05 Style, style breakdown · 06 CTA, comment for prompts) *before* generating. Give changes ("make the font bigger" → "Done, fonts are 34% bigger"), then "Claude is editing… Cuts / Captions / Music / Motion" → final video.

## Verification
| Tool | Repo | Stars / licence / activity | GPU? | Fit |
|---|---|---|---|---|
| HyperFrames | `heygen-com/hyperframes` | **97k ★** (video said 75.7k; it has grown), **Apache-2.0**, pushed today | No: CPU render, Chromium + FFmpeg | **Strong.** "Write HTML, render MP4, built for agents." Covers our motion-graphics plan. |
| FFmpeg | ffmpeg.org | LGPL/GPL, standard | No | Already in use |
| Whisper | `openai/whisper` | 114k ★, MIT | Optional (slow on CPU) | Use **faster-whisper** (`SYSTRAN/faster-whisper`, 27k ★, MIT) on CPU. Already installed here and used for these transcripts. |
| yt-dlp | `yt-dlp/yt-dlp` | 214k ★, Unlicense, very active | No | Use for *studying* references only. Never re-upload downloaded footage. |

**HyperFrames hands-on test (this container, CPU only):**
- `npx hyperframes@0.10.22 init test-video --resolution portrait --non-interactive --skip-skills` scaffolds `index.html` (GSAP timeline, `data-start`/`data-duration` clips).
- I wrote a 5 s fact-card (label stamp → title blur-in → big number pop → source line) and ran `npx hyperframes render`. Result: **1080×1920, 30 fps MP4, 178 KB, rendered in 18.6 s.** It used "screenshot capture · software gpu", the slower path; `chrome-headless-shell` speeds it up.
- Saved in `experiments/hyperframes-test/` (no node_modules).
- **Telemetry is on by default** (PostHog). Turn it off with `npx hyperframes telemetry disable` or `DO_NOT_TRACK=1`.
- **Free vs paid:** the framework and CLI are Apache-2.0 and free. The "Studio" desktop app has a free plan; Pro ($25/mo) adds hosted AI models. We only need the CLI.

**HyperFrames vs Remotion** (our earlier plan):
- Remotion's own licence is free only for individuals, companies of ≤3 people and non-profits; larger for-profit companies need a paid company licence.
- HyperFrames is plain Apache-2.0, needs no React, and ships Claude Code skills. It even has a `/remotion-to-hyperframes` skill.
- For a template library that Claude writes and edits, **HyperFrames is the better fit**. *This is a proposal, not decided; see 06.*

## Hype check
- The "top creators edit with Claude" framing is marketing. The tool choices are real and sensible.
- The style-sheet and storyboard screens are polished mock-ups of what you'd ask Claude for, not a product.
- The full prompts are gated behind a comment. The steps on screen are enough to reproduce it.

## What we take
- **A style-sheet step.** Turn `docs/01-reference-study.md` into a machine-readable `style/stylesheet.yaml`: fonts, palette, caption mode, cut rhythm, easing and music level. Every render then reads it.
- **A storyboard-before-render gate.** Claude outputs scene thumbnails and labels; the owner approves, then the render runs. This is cheap and catches problems before a slow render.
- **The folder convention** `raw / reference / export`, mapped onto our repo layout.
