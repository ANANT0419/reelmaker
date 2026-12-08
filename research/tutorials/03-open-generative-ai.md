# 03: "Claude ne Higgsfield khatam kar diya?" (Open-Generative-AI), @techh.doom

- **File:** `Video-37344.mp4`, 48 s. Hindi voice-over with a cartoon-avatar presenter and animated cards. Studied from frames, key frames and a transcript. Whisper's Hindi was poor, so captions were used.
- **Claim:** Higgsfield (an "AI video company, $5.4B valuation") charges ₹4,300–10,000+/month for Kling, Veo, Seedance and Nano Banana on credits. "A developer made an open-source version", **Open Higgsfield → renamed Open Generative AI**, with 5,000 → 26,000+ stars, "200+ models in one studio" (image, video, lip sync). With **"Generative Media Skills"**, "Claude Code or Codex writes the prompt, generates, edits and joins clips". "If you have a gaming PC, models like **Flux and LTX** run on your own GPU, **zero credits**." The link is in the caption.

## On screen
- 0:18–0:22: GitHub `github.com/Anil-matcha/Open-Generative-AI`, highlighted, "4 Branches, 13 Tags".
- 0:44: card "free + open source · Link in caption · **Open-Generative-AI**, **Generative-Media-Skills**".
- 0:28–0:31: a Codex terminal typing "make a 3-shot desi hero promo" → three generated frames → a stitched clip.
- 0:34–0:37: "Gaming PC hai toh? Flux, LTX, credits used: 0".

## Verification
- **`Anil-matcha/Open-Generative-AI`**: real, about 38k ★ (more than the video says), **MIT**, very active (pushed Dec 2026).
  - **"Free" is misleading.** The 600–800 hosted models (Kling, Veo, Sora, Midjourney…) all run through **MuAPI.ai**, the author's paid API: "Powered by Muapi.ai", a hosted version with sign-up, and a $49/mo white-label upsell. The app is free; the generations are not.
  - **Local mode exists but needs hardware:** images through a bundled `sd.cpp` (Metal/CUDA/Vulkan), video only through a self-installed **Wan2GP**, which needs an NVIDIA/AMD GPU. No GPU here, so it cannot be tested in this container.
  - It markets itself as "Uncensored… no content filters". That is irrelevant for us, and a brand-safety flag.
- **"Generative-Media-Skills"**: `Anil-matcha/Generative-Media-Skills` is not reachable now. Copies (`SamurAIGPT/Generative-Media-Skills`, same author's org, MIT, 69 ★) describe themselves as "powered by **muapi.ai**". **API-key-based and paid.**
- **Hype check:** "Claude replaced a $5.4B company" is clickbait. It is a front-end for a paid model reseller, plus local inference you could already run with ComfyUI.

## Decision
**Skip for now.** It breaks "free and offline" and adds nothing the GPU route in `docs/03` doesn't already cover (FLUX.1-schnell, Wan 2.2, LTX).
- **Owner question:** if you have, or plan, a gaming PC with an NVIDIA GPU, a local image and video front-end becomes worth testing. Then I'd compare this app against plain ComfyUI.

## Follow-up (owner asked): "people have made it free, even if not officially"?
Checked Dec 2026: the original code, two popular forks, GitHub search and a 15-project roundup.
- **Original (`Anil-matcha/Open-Generative-AI`):** `src/lib/muapi.js` sends every cloud job to `api.muapi.ai` with your key. With no key it errors "API Key missing"; with no balance, HTTP 402 "Insufficient credits". There is no free path in the code apart from the local engines.
- **Forks:**
  - `omidvarnia/Open-Higgsfield-AI`: a copy, still needs a MuAPI key.
  - `wide-trace/open-higgsfield` (openhiggsfield.ai): needs your own `id:secret` provider key. "The studio itself is free… expect to pay per generation once [free credits] run out."
  - Others need Freepik, Gemini, kie.ai, OpenRouter or BeatAPI keys.
  - Most "open-higgsfield-ai" repos are licence-less copies with 0–1 stars.
- **Genuinely free = your own GPU**, no key, just electricity and time:
  - `D3voz/openjutsu` (MIT, ComfyUI; about 6–13 min per 6 s 480p clip on a 16 GB RTX 4060 Ti)
  - `lucataco/open-source-higgsfield` (Apache-2.0, ComfyUI)
  - Kawarimi (MIT, Wan 2.2 Animate, NVIDIA)
  - Lightricks LTX Desktop (Apache-2.0)
  - plain ComfyUI
- **Free sign-up credits** on the paid services run out fast; they're good for a test, not for 7–15 reels a day.
- **What "free" usually means in reels:** a free *app* in front of a paid API. Any version that is free for *cloud* models only gets there with shared or leaked keys or farmed trial accounts. That is someone else's bill, gets banned, and risks your accounts. Not something we'd use.
- **Verdict:** no legitimate free cloud route exists. Revisit the local GPU tools when a GPU PC is on the table.

Sources: [jutsustudio.com roundup](https://jutsustudio.com/blog/higgsfield-open-source-alternatives/) (vendor-written, not neutral), [eugenetang.com on OpenHiggsfield](https://eugenetang.com/blog/open-higgsfield-free-ai-studio), [omidvarnia fork](https://github.com/omidvarnia/Open-Higgsfield-AI), [wide-trace fork](https://github.com/wide-trace/open-higgsfield), plus the repo code read directly.
