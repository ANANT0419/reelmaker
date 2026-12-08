# 02: "Claude just replaced Instagram" (Instagram Agent Skill), @souravvv.ai

- **File:** `Video-30514.mp4`, 73 s. Hindi voice-over over animated UI mock-ups (no real screen recording). Studied from frames, key frames and a transcript.
- **Claim:** "Claude can now plan and create all the content for your Instagram account, completely free." CTA: comment "SKILL" for the install guide by DM.

## What is shown
| Time | On screen |
|---|---|
| 0:00 | "Claude just replaced Instagram" (Claude logo → Instagram logo) |
| 0:03 | "Plans & Creates All Content": a grid of generated posts |
| 0:06 | "$0 · 13 Skills + MIT License + Zero Monthly Fee" |
| 0:08 | "The Instagram Agent Skill" |
| 0:12 | **13 Skills Collection, "CLAUDE · INSTAGRAM SUITE"**: `/ig-reel` Script + 26 Hooks · `/ig-viral` Outlier Finder · `/ig-caption` Hook Captions · `/ig-carousel` Slide Decks · `/ig-story` Daily Stories · `/ig-profile` Bio Scorer · `/ig-plan` Weekly Plan · `/ig-human` Voice Tone · `/ig-comment` Creator Engage · `/ig-reply` DM & Replies · `/ig-dm` Auto Funnels · `/ig-repurpose` Cross-Post · `/ig-audit` Account Audit |
| 0:14 | "A Full Team Inside Claude" (hub diagram) |
| 0:18–0:24 | `/ig-reel`: "REEL SCRIPT DRAFT" (Hook / Script / On-screen / Beat sheet), "26 HOOK FORMULAS", "PRE-RECORDING HOOK SCORE 85/100 STRONG HOOK" |
| 0:25–0:34 | Comments on creators' posts, replies to your comments, "Scores & Rewrites Your Profile" 36 → 88, "Your Full Weekly Content Plan" |
| 0:41–0:52 | "The Crazy Part: Virality Skill" `/ig-viral`: "Pick 6–12 Niche Accounts", **"Views ÷ Account Median" outlier multiplier**, "Identifies Every Hook Used" |
| 0:56–1:00 | "Rewrites In Your Voice", "Zero Endless Scrolling (2h 32m)" |
| 1:04–1:09 | Easy setup: 1. Open Claude, 2. paste the link `github.com/…/instagram-agent-skill`, 3. "Install this Instagram skill & verify /ig-reel" |

## Verification
- **Repo:** [`Jakeschincariol/instagram-agent-skill`](https://github.com/Jakeschincariol/instagram-agent-skill), about 12.6k ★, **MIT**, last push Sep 2026, active. The skill list matches the video exactly. (`postzen-dev/instagram-agent-skill` is a later fork that adds posting through a paid service; not the one shown.)
- **Free:** yes. No API key, no signup. Five small Python tools (stdlib only), no GPU.
- **The video oversells it.** The README itself says the skills **do not post, comment or DM**: "These skills write. You post." Automated commenting and DMs break Instagram's terms. So "comments on creators' posts" and "Auto Funnels" in the video are drafts for you to send by hand. The README is more honest than the reel. `/ig-viral` "reads, it does not scrape": you browse and paste the numbers.
- **Tested here** (commit `d03c56b`):
  - `ig-reel/hookscore.py` scored our reference-style hook *"Is this the world's first Shiva temple?"* 56/100 OK. It flagged *"In this video we will learn about…"* 9.6 with "Video preamble. Delete it and open on the payoff."
  - `ig-human/detect.py` flagged *"Nestled in… a testament to the rich tapestry…"* as SLOP 0/100, HUMAN SCORE 18 FLAGGED.
- **Caveat for our niche:** the scorer rewards "you"-address (ADDRESS) and is tuned for face-to-camera creator reels. A calm, amused documentary narrator will score lower on ADDRESS without being worse. Use it as a lint, not a gate.

## Applied
- Copied four relevant skills into `.claude/skills/` (MIT, licence file included): `ig-reel` (hooks + scorer + beat sheet), `ig-human` (slop and "AI fingerprint" detector: em dashes, stock phrases, invisible characters), `ig-caption`, `ig-viral` (the outlier-multiple method).
- Skipped `ig-comment`, `ig-reply`, `ig-dm`, `ig-story`, `ig-profile`, `ig-plan`, `ig-carousel`, `ig-repurpose` and `ig-audit`. They are for personal-brand accounts, and engagement automation is a terms-of-service risk.
