# 01: "Clipper v2" (stream-clipping bot), @operatorlogs

- **File:** `Video-18546.mp4`, 66 s, 720×1280. Hindi/Hinglish talking head with screen inserts. Studied from frames every 0.5 s, full-res key frames and a Whisper transcript. Whisper's Hindi output was poor, so the burned-in captions were used as the transcript.
- **What it is:** a creator demos v2 of his own tool, which cuts clips from live streams and auto-posts them to YouTube Shorts and Instagram. The link is only sent by DM to people who comment "CLIPPER" (0:28–0:31). There is no public repo URL on screen.

## What is shown, in order
| Time | On screen | Said |
|---|---|---|
| 0:00 | "made 1877+ clips automatically, ready to post 🔥", "Clipper v2" | "jo kaha wo karke dikhaya bhai" (I did what I said) |
| 0:03 | Clip library UI, counter "1,877 clips cut so far", "LIVE" badge | |
| 0:05–0:11 | **01 accounts** tab, `settings › accounts`: "YouTube and Instagram connections: 1 YouTube, 1 Instagram, 1 on Auto". "Tokens are kept in your Mac's Keychain." Each account has a **Manual / Auto** switch, a "today 6/10" daily count, "next post about 01:29 AM", and Test / Reconnect / Settings / Remove buttons. | Connect multiple YouTube accounts and Instagram pages |
| 0:11–0:24 | **02 watermark**: a custom watermark per page, applied automatically to every posted clip. Demo: a phone mock-up of a GTA 6 clip with a watermark, captioned "crop karo, phir bhi dikhega" (crop it, it still shows) | "so that no one can steal your clips" |
| 0:25–0:41 | **03 trends** ("trend radar"): runs "every day 8:00 AM" (has a Run now button). For a chosen niche ("GTA 6") it writes a **"What changed"** playbook, e.g. "Vague hype titles score x1 or less", with outlier examples like "(5.46M)" and a "Revert to previous playbook" button. A **"Winning right now"** table has columns Views / **Outlier** / Views/h / Length / Age / Channel, e.g. "Suspension Test: GTA 6 VS GTA 5, 5.5M, **x65.2**, 106.7K/h". | It researches every morning which Shorts and Reels are working in your niche, and makes your clips to match |
| 0:41–0:49 | **04 posting**: Manual / Auto, a reels-per-day number ("10"), a time window ("03:00–09:00") and a gap ("5") | Full control over how many reels go out and when |
| 0:50–0:55 | "100% FREE ✓ open source"; comment "CLIPPER" and the link comes by DM | |
| 0:56–0:59 | `setup guide · step by step`, 13 steps (What you need, Install it, Start it, Connect the AI, Connect YouTube, Connect Instagram, Add your streams, Review and post your first clips, Make it yours, Turn on the daily research, My daily routine, When something breaks, Rules I follow). Terminal: `./install.sh` → `python 3.13 + ffmpeg`, `AI models downloaded`, `setup check: 0 FAIL`. "1 to 2 ghante" (1–2 hours) | Setup takes 1–2 hours |
| 0:59 | The guide's rule: *"only clip creators who allow it or who run clipping campaigns… no promo links in descriptions, a check-before-posting flag on risky clips"* | |

## Verification
- **Repo:** not findable. GitHub searches for "operatorlogs", "clipper" and the UI strings found nothing matching. It is gated behind a comment-for-DM. "Open source" is **unverified**.
- **Fit for us: no.** It re-cuts *other people's streams*. We make original researched explainers. Reposting third-party clips is the "reused content" pattern that YouTube's monetisation policy targets.
- **Hype check:** "1,877 clips" counts output, not results. No views or revenue are shown for the posted clips.

## Ideas worth taking (not the tool)
1. **A daily trend radar with an outlier multiple.** Rank videos by views ÷ the channel's own median, not by raw views, and keep a "What changed" playbook with a revert button. Video 2's `/ig-viral` uses the same method, documented and MIT. See `docs/06-what-we-adopt.md`.
2. **Per-account posting rules:** Manual/Auto, a daily cap, a posting window and a minimum gap. That is the shape our Phase 2 scheduler needs.
3. **Tokens in the OS keychain**, not in files.
4. **A per-channel watermark.** Cheap theft protection for original work. Add as a small corner mark in the render template.
5. **A "check before posting" flag** for risky items. This maps to our `contested` claims, which should always get a human look.
