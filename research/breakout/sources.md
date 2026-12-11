# Breakout study: source notes (Dec 11 2026, breakout chat)
Condensed reading notes behind docs/20-breakout.md. Labels: official / measured (n, method) / lore.

## YouTube (official)
- **Views from frame 1** (blog.youtube "engaged views explained", Aug 19 2026): from Aug 24 2026 views across YouTube count "from the first frame"; a Short is a view "the moment it starts to play". Engaged view = "watching past the initial seconds". Analytics (AVD, retention) stay on engaged views. "there's no change to recommendations".
- **Beaupré, Creator Insider, Sep 1 2026** (via ppc.land, Sep 2): "Most of the recommendations are more pulled for each viewer"; early tests reach "diverse audiences", "people who've never watched the channel before" in the first hour; "We're not basing decisions just on those initial moments"; some videos get most views "a month or more after publication"; "No metric on its own is a good indicator of value"; weights vary by person/device/time; subscribers skip ~90% of uploads. No "explore/exploit" wording in the interview: that term is not official.
- **Sherman, Shorts Q&A (Aug 2023)**: a Short is shown to "a set of people that may enjoy your video", then "may get a lot more traffic or it may kind of taper off"; no posting-count threshold; time of day not optimised.
- **Oct 1 2026 Shorts originality change** (TeamYouTube help-community post, via OutlierKit changelog): "updating our recommendation systems to further prioritize original content"; recommendations only. Minor technical edits and template swaps do not make a clip original; own commentary, edits and storytelling do. The only confirmed Shorts ranking change of 2026 (per that changelog).
- Other 2026 Shorts changes (changelog): dislike removed from Shorts player (Jun 25), custom Shorts thumbnails (Jul), Shorts series (Sep 23), posting-bonus pilot (Oct 16). YPP from Feb 1 2027: 20M Shorts views / 90 days for new applicants (unconfirmed second source).
- **Culture & Trends 2026** (Dec 1): most of 2026's top-100 fastest-growing channels per market (11 markets) were new; newcomers "focused on Shorts for the majority of their uploads"; top creators "predominantly speak in local languages and dialects". No percentages published.
- Monetisation policy "inauthentic content" (mass-produced, template-looking): see docs/15 [2][4][9].

## Instagram (official)
- Mosseri, "Instagram Ranking Explained" (May 2023): Reels predict likelihood to "reshare", "watch all the way through", like, go to audio page; mostly non-followers; less visible: watermarked, low-res, "majority text", reposted.
- Trial reels (Dec 2024): non-followers first; metrics ~24 h; may go to followers if it performs "within the first 72 hours".
- Mosseri 2026 video series (Sep, via Social Media Today Sep 24 2026; secondary): four principles incl. originality; tests public posts with non-followers; judge engagement *rate*, not totals; Trial reels for experiments; scheduling doesn't hurt reach (Pepper Agency summary, paraphrase). Originality for photos/carousels from Apr 30 2026. Hashtag cap 5 (Dec 2025).

## Papers
- **Berger & Milkman 2012**, JMR 49: ~7,000 NYT articles, most-emailed list + lab experiments. Positive > negative, but *arousal* drives sharing: awe, anger, anxiety up; sadness down. Holds after controlling for surprise, interest, usefulness. Reliable (peer-reviewed, field + experiment); news, not video.
- **Chen et al. 2024, "Shorter Is Different"** (arXiv 2410.16058): 248M Kuaishou videos, 7-day totals. Median length 18 s. Gini of views 0.977; top 0.1% of videos = 58.8% of views; 36% get ≤10 views. Like rate 9.3% at 10 s → 3.3% at ~1000 s; share rate 0.67% → 0.39%. Hit chance is higher for low-median creators than on long-form (breakouts are possible from nowhere). Descriptive; one platform.
- **Zannettou et al., CHI 2024** (arXiv 2301.04945): 347 TikTok users' data donations, 9.2M views. 45% of views watched to the end; 24% skipped before 20% played; 40% before 50%. Non-followed videos watched to end 44–46% vs 38–42% for followed. Small, skewed sample.
- **Le Quéré & Matias 2025, Sci Rep** ("When curiosity gaps backfire"): 17,867 Upworthy A/B tests. Inverted U: concrete headlines win only when the alternatives are vague; in specific tests, more concreteness lost (~10% relative CTR). Effects small. Meaning: a curiosity gap needs a concrete anchor, not maximal detail, not vagueness.
- **Loewenstein 1994** information-gap theory: curiosity peaks at moderate uncertainty about a specific, salient question.
- **Kuaishou watch-time papers** (D2Q, arXiv 2206.06003; CIKM'23 2306.17426; 2406.07932): ranking models predict watch time with *duration bias* removed, i.e. judged against videos of the same length. Meaning: a longer Short isn't rewarded for raw seconds; it must hold a higher share than its peers of that length.
- **Covington et al. 2016 (YouTube DNN)**; **Zhao et al. 2019 "Recommending what video to watch next"** (YouTube, multi-task: engagement + satisfaction, survey signals); **Monolith (ByteDance 2022, arXiv 2209.07663)**: real-time online training, so the model learns from fresh interactions within minutes/hours. Meaning: early viewer response feeds back fast.
- **Mishra 2025, OSF preprint** (46,605 TikTok hooks, abstract only): curiosity gaps and urgency beat direct address and instructions; emotional hooks (3.2% of posts) get more comments/shares. Unreviewed.

## Industry datasets (correlation; winner samples flagged)
- **vidIQ first-10-videos** (Jul 2026): 367,243 new Shorts channels (created H1 2025). Median views of Short #1/#5/#10 = 1,362/1,275/1,344 (no learning curve on the median). Median best-of-10 = 8,832. 48% of channels have one of first 10 Shorts ≥10K; 20.9% of all Shorts ≥10K. Breakout = best-of-N.
- **vidIQ title study** (Jul 2026): 4M+ 2026 videos (format mixed). "caught on camera" >4x, "turning X into Y" >3x, "nobody knows" >2.5x, "inside X" 2.5x, age/tenure >2x, "banned/forbidden" >2x, "how X did a surprising thing" ~2x, specific superlative >1.5x; **question-ending titles 0.82x**. Descriptive.
- **Metricool 2026**: 799,718 videos / 71,177 accounts. Shorts views +127% YoY, AVD ~16 s (−67%). Per-Short performance best at 2–4/week, no ceiling on monthly total. 2K–10K-sub accounts climb tiers fastest (16%). >61% of organic views from the Shorts feed. Hashtags: −10% views, +9% engagement.
- **OverseerOS** (Aug 2026): 1,178 hooks from 1M+ view Shorts (winner-only). Median hook 11 words; 23% questions; 37% second person; 13% open with "this/these"; 99% unique wording.
- **Riffkit** (Aug 2026): 1,111 winning TikToks (commerce skew), median length 9 s, median hook 4.1 s. Not our genre.
- **vidIQ retention guide**: Shorts APV 73.6% is vidIQ's own channel, not a benchmark. Retention Rabbit figures are long-form and secondary: not used.
- Not found / not trustworthy: the "70% viewed vs swiped" bar (lore), "hook in 2 s = +30% AVD" (unsourced), Tubular Shorts study (paywalled, not read).
