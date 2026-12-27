# Breakout study: what a Short needs to break out (Dec 11 2026, breakout chat)

Owner's ask (Dec 11): "Many Shorts channels suddenly boom overnight… Study them… Identify the things that should be present in a Short… cover every aspect possible."

This builds on docs/15 (growth chat: how the feeds rank, our niche numbers) and doesn't repeat it. Labels as in our research method: **official** (YouTube/Meta on record), **measured** (data, with the sample), **lore** (creator folklore), **contested** (sources disagree). Sources [n] at the end; reading notes in `research/breakout/sources.md`; raw data and scripts in `research/breakout/`.

## The answer in one screen
- **Breakouts are a format change, not a slow climb.** Every channel I traced sat flat, changed one thing, and jumped 10–350× (§3). New Shorts channels' median views don't rise over their first 10 uploads (367K channels [9]); views are extremely concentrated (top 0.1% of short videos = 59% of views [8]). So: more good *shots at a format*, not more of the same reel.
- **The winning reel answers a question people already have, with something concrete you can see.** "Is this the world's first Shiva temple?" (an emerald idol seen once a year), "1856 vs 2026: spot what's missing", "Why was Konark's door sealed for 123 years?" Vague mystery bait used to work and now doesn't (§3).
- **The follow-up decides whether it lasts.** Winners posted 2–5 follow-ups within 1–4 days that kept the *specific* element (same place or person, same format). Channels that kept only the template, or stopped, fell back.
- **Our reels haven't broken out yet** (753–1,728 views; none ≥ 5× our median). The 7 zero-view reels are a distribution problem, not content: the checklist doesn't predict them (§5).
- **Biggest gaps vs the breakouts:** we start from a place, not a question; most reels are 20–30 s with one fact and no twist; frame 0 was black and nothing loops; endings ask generic questions (0–1 comments per reel); no double-down when something works; English only.
- **Top 3 changes:** question-first topics (§6 #1), a 48-hour double-down rule (#2), a then-vs-now "spot what's missing" format (#3).
## 1. What the platforms themselves say (new since docs/15)
docs/15 §1–2 already covers how the Shorts feed and Reels rank. New or sharpened here:

| Point | What is known | Label |
|---|---|---|
| Views count from frame 1 | From Aug 24 2026 every view on YouTube counts "from the first frame"; a Short is a view "the moment it starts to play". Engaged views (past "the initial seconds") still drive analytics and money. "No change to recommendations." | official [1] |
| How a new Short is tested | Recommendations are "pulled for each viewer"; early tests reach "diverse audiences… people who've never watched the channel before" within the first hour; "We're not basing decisions just on those initial moments"; "No metric on its own is a good indicator of value"; some videos get most views "a month or more after publication". | official [2] |
| "Explore/exploit waves" | **Not official wording.** YouTube describes testing on varied audiences and widening if they respond, which behaves like waves, but it publishes no wave sizes or thresholds. The "200 → 1K → 10K" waves on creator blogs are lore. | lore |
| Originality, Oct 1 2026 | "We're updating our recommendation systems to further prioritize original content" (TeamYouTube). Minor edits and template swaps don't count as original; own commentary, edits and storytelling do. The only confirmed Shorts ranking change of 2026. | official, via a changelog [3] |
| Other 2026 Shorts changes | Dislike removed from the Shorts player (Jun); custom Shorts thumbnails (Jul); **Shorts series** (Sep 23); posting-bonus pilot (Oct). | official, via changelog [3] |
| Who grew fastest in 2026 | Most of each market's top-100 fastest-growing channels were new; newcomers "focused on Shorts for the majority of their uploads"; top creators "predominantly speak in local languages and dialects". No percentages published. | official [4] |
| Instagram | Reels predict reshare, full watch, like, audio-page tap; less reach for watermarked, low-res, "majority text" and reposted reels [5]. Trial reels go to non-followers first, metrics ~24 h, auto-shared to followers if they do well in 72 h [6]. Mosseri's 2026 series (secondary reports): originality is one of four principles; judge engagement *rate*, not totals; scheduling doesn't cost reach; use Trial reels to test [7]. | official [5][6]; secondary [7] |

**What this means for us:** frame 0 is now the moment of truth (it is both the view and the first impression). Originality is now a ranking input, not only a money rule, which favours us as long as each reel is a new story, not the same template with new nouns. And YouTube itself says not to judge a Short only by hour one.

## 2. What research says (with how much to trust it)

| Finding | Source and sample | Trust | Meaning for us |
|---|---|---|---|
| **Hits are extremely concentrated.** Top 0.1% of short videos took 58.8% of all views; 36% got ≤ 10 views; Gini 0.977. Low-median creators still produce hits more often on short-form than long-form. | Chen et al. 2024, 248M Kuaishou videos, 7-day totals [8] | high (huge sample), one platform | One breakout is worth more than all the rest. Volume buys tickets; quality decides which ticket wins. |
| **Breakout is best-of-N.** New Shorts channels' median views stay flat from upload 1 to 10 (1,362 → 1,344), but 48% of channels have one of their first 10 Shorts over 10K. | vidIQ, 367,243 new Shorts channels [9] | high sample, descriptive | Our 1–1.7K per reel is normal. Expect a hit from a format, not from slow climbing. |
| **Arousal drives sharing.** Awe, anger and anxiety raise sharing; sadness lowers it; holds after controlling for surprise and usefulness. | Berger & Milkman 2012, ~7,000 NYT articles + lab experiments [10] | high (peer-reviewed, causal tests), news not video | Aim for awe or a sense of a wrong put right, not mild interest. |
| **Curiosity gaps need a concrete anchor.** Inverted U: vague teasers lose when others are specific; more concreteness helps only up to a point. Small effects. | Le Quéré & Matias 2025, 17,867 Upworthy A/B tests [11]; Loewenstein 1994 [12] | high | "Why was this temple door sealed for 123 years?" (concrete + gap), not "You won't believe this temple". |
| **Most viewers decide early.** 24% of TikTok views skipped before 20% played; 45% watched to the end; non-followed videos watched to the end slightly more often. | Zannettou et al. CHI 2024, 347 users, 9.2M views [13] | medium (small, skewed sample) | The first 20% (5–10 s) decides a quarter of the audience. |
| **Watch time is judged against same-length videos.** Production rankers remove duration bias, so a 60 s Short isn't rewarded for raw seconds, and a 15 s one isn't punished. | Kuaishou D2Q 2022 and follow-ups [14] | high (deployed systems), not YouTube | Length should fit the story; padding loses, a short puzzle that is rewatched wins. |
| **Recommenders learn from fresh signals within hours.** | ByteDance Monolith 2022 [15]; YouTube multi-task ranking with satisfaction surveys, Zhao et al. 2019 [16] | high, platform papers | The first audience's response matters, and so does "was it worth it" (likes, no "not interested"). |
| **Shorts hooks in 1M+ videos:** median 11 words; 23% questions; 37% say "you"; 13% open "This/These"; 99% unique wording. | OverseerOS 2026, 1,178 Shorts hooks, winners only [17] | medium (no losers to compare) | Short, specific, often "you"/"this"; never a stock phrase. |
| **Titles:** "caught on camera", "inside X", "nobody knows", tenure/age, "turning X into Y" score 1.5–4×; question-ending titles 0.82×. | vidIQ 2026, 4M+ videos, mostly long-form [18] | medium, descriptive; Shorts not split | **Contested for us**: our niche's winners use questions. Test it (§6). |
| **Pace:** per-Short views best at 2–4 a week, no ceiling on the monthly total; >61% of organic views come from the Shorts feed; Shorts AVD ~16 s in 2026. | Metricool 2026, 799,718 videos [19] | medium, correlation | More reels don't hurt each other; average attention is ~16 s, so the payoff can't wait until 50 s. |
| Emotional/curiosity TikTok hooks beat instructions and direct address. | Mishra 2025 preprint, 46,605 hooks [20] | low (abstract only, unreviewed) | Consistent with the above. |

Not used, and why: Retention Rabbit (long-form, only seen second-hand), vidIQ's "73.6% Shorts APV" (vidIQ's own channel, not a benchmark), the "70% viewed-vs-swiped" bar (lore), and "hook in 2 s = +30% AVD" (no source).
## 3. Case studies: 16 channels that broke out

**Method.** A scan of 53 niche searches (1,131 Shorts with view counts; `research/breakout/search-scan-2026-12-11.jsonl`) found the biggest recent Shorts; I then pulled the full or half upload history of 16 channels (689 Shorts: date, views, likes, and length where available; `research/breakout/case-channels-2026-12-11.csv`). "× median" = views ÷ that channel's median in the sample. **Limits:** YouTube blocks transcripts and downloads from the cloud, and after ~250 calls also yt-dlp metadata, so I studied titles, descriptions (hook lines), lengths, timing and numbers here; the frame study below was done on the owner's Mac.

### In or near our niche (India, history, religion, travel)
| Channel (subs) | The breakout | What changed just before | The follow-up |
|---|---|---|---|
| **Stories Unarchived** (5.9K; our style reference) | "8 Shiva Temples. One Straight Line?" 132K (Nov 10) → "Was Krishna Right to Break the Rules of War?" 192K (Nov 11) → **"Is This the World's First Shiva Temple?" 2.67M** (Nov 14, 57 s, 64K likes, 316 comments) | Days 1–4: 6 Shorts with statement titles ("Jatayu vs Ravana", "5 Deadliest Astras"): 3K–13K. Then **question titles** about a claim people dispute. Hook line of the hit: "What if a Shiva idol was carved from a single emerald, and you could only see it once a year?" | Slowed to one every 2–4 days; kept questions and "isn't/why": 218K (sunlight temple), 157K (Jagannath only 11 years old), 53K (Angkor). Statement titles in the same week: 3K–12K. |
| **pv_explores** (227) | **"Hampi's Stone Chariot in 1856 vs. 2026: Spot What's Missing"** 354K (Nov 29, 10 s) | 4 months of mood travel clips ("Just sit in places like this"): ~1K each. Nov 27 first history framing (11K). Then a real 1856 photo vs today + a puzzle | Same format within 4 days, same place: 1528 vs today 27K, golden era 66K, "Have you noticed this detail…" 55K and 55K. New baseline ~30–60× the old one. |
| **basicgurumpsc** (Marathi) | "म्हातारीची चूळ 😲" (a Konkan natural wonder) **580K** (Nov 29) | 4 months of generic GK lists ("GANGA NADI", "SINDHUDURG"): ~1K. Switched to one specific local wonder per reel, told as a story in Marathi | Kept it daily: 64K, 72K, 89K, 45K… median moved from ~1.6K to ~25K. A level change, not a one-off. |
| **ItihasaSoul** (723; new Nov 29) | **"Why Konark's Temple Door Was Sealed for 123 Years"** 101K (Dec 7, 49 s); earlier "The 16-Year-Old Who Never Left This Sacred Mountain for 54 Years" 63K (Dec 1) | Posting 2–3 a day from day one; the hits are a live news peg (engineers drilling into the sealed chamber) and a human story; the misses are general explainers | Next day: "The Truth Behind Konark's 52-Ton Floating Magnet Myth" 3K. Same place, but a myth-bust nobody asked about. |
| **YugTalesX** (73) | **"How Did News Travel So Fast in Medieval India?"** 36K (Nov 22) | Before: hero biographies ("Rani Chennamma: The Queen Who…"): 150–2K; "How did… in Shivaji Maharaj's time" 4–13K | Turned it into a template ("How did people make salt / cross rivers / send messages before…"): **100–1.5K**. The generic version of a winning format died. |
| **letslivehistory** (179K) | "135 Years Ago… This Is How Tirupati Looked" **19M** (2025); "146 Years Ago, India's Postman RAN Through the Jungle" 613K (Nov 29 2026) | Real old footage of a named Indian place, "N years ago" in the title | Daily "N years ago" for a year; hits keep coming when a named place or a striking job is in the title, misses when it's generic ("Imagine this train journey" 4K). |
| **UGPOCKET** (444K, Hindi) | "Fact and detail of RAMAYANA" **8.6M** (Nov 2) and 7.9M (Nov 12) | A film-peg format ("Fact and detail of <movie>") already at ~2M median; the Ramayana film season lifted it | Ran the Ramayana peg 5 times in a month (8.6M, 7.9M, 0.8M, 3.1M, 0.5M): the peg fades after ~3 weeks. |
| **BuiltIn3D** (6.9K) | "Mysteries of Jagannath Puri that science can't explain" **7.2M** (May 23, its 2nd upload) | — | One more (Konark, 30K) and stopped. A breakout with no follow-up: wasted. |
| **mystictemple9** (243K, Hindi) | "Kedareshwar Cave Temple" 6.8M | Median ~60K | One-off; channel went back to ~60K. |
| **DivinelyAncient77** (1.2K) | "Meenakshi Temple's… Ancient Sound Engineering" 221K (docs/15) | A year dormant, then carved-detail montages (22–36K) | Still finding its format. |

### Outside the niche (for mechanics)
| Channel | The breakout | What changed | Follow-up |
|---|---|---|---|
| **HeyHistorically** (86 Shorts) | "What if Germany won WW2" **28.7M**, "60s before NUKE… (Japan)" 28.4M | Was ~1–2M per animated history Short; switched to a counterfactual / countdown framing ("What if…", "60s before…") | Held it: 17–18M, 8.7M, 10.8M, 9.9M. The new framing set a new level. |
| **thewarwolf** (4 Shorts) | First upload "He Put Snow in His Mouth Before Every Shot" **8.8M** (Simo Häyhä) | A specific, physical, odd detail about one person | Next three went general ("Why you shoot the cook first" 451K, "This bomb was still ticking" 209K, "Why lying down gets you killed" 56K): decay. |
| **mastermind__** (Hindi 3D) | "How Bulletproof Jacket Works" **89.6M**; "Slicing A Bullet In Half?" 63.6M; hand pump 21M | Everyday object + danger, explained visually in Hindi | Hits came every 3–5 uploads for a year; now dormant. |
| **thelostblog** | "A dream with a prediction from the past" 33.6M; "A grand discovery has shocked the world" 14.7M (2024) | Vague "discovery" mystery bait | The **same vague format now gets 10–50K** (2025–26). Vague bait stopped working; YouTube's satisfaction and originality signals are the likely reason (contested: it could also be fatigue). |
| **ARS_21** (1M) | Re-posted viral clips with credits (2024): 20–124M | — | 2026: re-posts get 30K–1M; narrated "The UNTOLD Story Of…" 16.9M once. Re-posting is what the Oct 2026 originality update targets. |
| **ghosttown2** | "Digging in 150 Yr Old Dump For Valuable Bottles" 24.7M | First-person, a real place, a physical find | Hits for 2 years while the finds were concrete; dropped as titles got vaguer. |

### What the 16 have in common
1. **A breakout follows a format change, not slow improvement.** pv_explores, basicgurumpsc, HeyHistorically and Stories Unarchived sat flat for weeks or months, changed one thing (then-vs-now puzzle; one specific local wonder; a counterfactual frame; question titles), and jumped 10–350×. This matches vidIQ's finding that median views don't climb over a channel's first 10 Shorts [9].
2. **The winning reel is concrete and checkable on screen.** An emerald idol seen once a year; a stone chariot in 1856 vs 2026; a door sealed 123 years; snow in a sniper's mouth; a bullet sliced in half. Vague versions fail (thelostblog now, YugTalesX's templates). Same as the Upworthy result [11].
3. **It answers a question people already have or argue about**: was Krishna right; is this the first Shiva temple; why is Jagannath 11 years old; what was the Ramayana film based on. Pegs (the Ramayana film, the Konark drilling, Sabarimala season) supply the question for free.
4. **The follow-up keeps the specific element, not just the template**, and comes within 1–4 days. pv_explores kept *Hampi + then-vs-now* (27–66K); basicgurumpsc kept *one local wonder in Marathi* (25–90K). YugTalesX and thewarwolf kept only the template and fell back. BuiltIn3D stopped and wasted 7.2M.
5. **Local language is a multiplier in India.** basicgurumpsc (Marathi), mastermind__, mystictemple9, UGPOCKET (Hindi). YouTube's 2026 report says the same about the fastest-growing creators [4].
6. **Length follows the payload.** Visual puzzles 8–10 s (pv_explores); stories 49–63 s (Stories Unarchived, ItihasaSoul). Nothing in between that's one plain fact.
7. **Pace around the breakout:** 1–3 a day (pv_explores, ItihasaSoul, basicgurumpsc, letslivehistory). Stories Unarchived slowed to one every 2–4 days after its hit and still grew.

### Frame study (Dec 11, 6 hits watched frame by frame)
Stories Unarchived (emerald Shiva, 2.68M), pv_explores (Hampi 1856 vs 2026, 355K), ItihasaSoul (Konark, 103K), basicgurumpsc (Konkan blowhole, 582K), BuiltIn3D (Jagannath, 7.24M), HeyHistorically (Germany won WW2, 28.7M); full notes with timestamps in `research/breakout/frames.md`. **Edit pace doesn't separate them**: 0–2.6 cuts per 10 s, 0–93 % still frames (Konark is nearly a slideshow; the blowhole is one phone shot). What they share: **frame 0 shows the claim** (the emerald idol, the two photos, a bird over the dome) and the voice starts by 0.2 s; the story hits **re-hook half way** ("But here's what makes this temple truly fascinating" at 33 of 57 s) and **pay the opening promise at 65–95 %** of the length; 3 of 6 loop to frame 0. Stories Unarchived's hit opens with a 22-word line, but a 4-word headline ("CARVED FROM ONE EMERALD") is on screen at frame 0, and it gets a new visual every ~2.9 s, each tied to a sentence (map, real photo, counter, name card, legend illustration). Captions vary from word-pop to none, so they aren't a lever. **Checklist changes:** C2 now caps the on-screen headline (≤ 4 words, the key noun at frame 0) rather than the spoken line; D1 adds a written re-hook line at 40–60 % and puts the payoff after the middle; G1 stays a target, not a gate (half the hits don't loop).
## 4. The checklist (score every reel before it's ready)

Score each item 0 / 1 / 2. **Gate items (G)** must score 2 or the reel isn't ready. Labels on the "why": **official**, **measured** (sample), **lore**. "Now" is our state on Dec 11; "gap" is what's missing.

### A. Topic and angle
| # | Item | 2 = | Why | Now | Gap |
|---|---|---|---|---|---|
| A1 | **Audience-native subject** | An Indian sacred place, tradition, epic or Indian anchor | measured: niche hits are almost all Indian (docs/15 §3); every Indian breakout in §3 here; C&T 2026: top new creators speak local languages (official) | Batches 6+ are Indian-first | Keep, in English (owner: ~50% US audience); check which topics US viewers watch |
| A2 | **A question people already have** (G) | The reel answers something viewers half-wonder about or are arguing about now (a film, a court case, a festival, a famous myth) | measured: Stories Unarchived's hits are moral/myth questions ("Was Krishna Right…?" 192K); ItihasaSoul's hit is a live news peg (Konark door, 101K); Ramayana film-season Shorts at 3–9M in our scan | Trend chat finds pegs; batch topics are mostly "interesting fact about a place" | Pick the question first, the place second |
| A3 | **High-arousal feeling** | Awe, outrage at a wrong, or real mystery; not mild interest | measured: Berger & Milkman 2012 (7,000 NYT articles + experiments): awe and anger raise sharing, sadness lowers it | Mostly mild "interesting" | Name the feeling in the brief |
| A4 | **Uncrowded or a new angle** | Few recent Shorts on it, or a specific angle nobody took | measured: crowded topics median 66–1,178 views (docs/15 §3) | Checked by hand | Trends chat: a crowding check per topic |
| A5 | **Original work** (G) | Our research, our edit, our narration; nothing re-used | official: Oct 1 2026 Shorts originality update; YPP "inauthentic content" | We are original | Vary structure across a batch (template rule) |

### B. Title and the question
| # | Item | 2 = | Why | Now | Gap |
|---|---|---|---|---|---|
| B1 | **Concrete curiosity gap** (G) | Names one specific thing (place, number, person) and withholds the answer | measured: Le Quéré & Matias 2025 (17,867 Upworthy tests): gaps need a concrete anchor, inverted U; Loewenstein 1994 | Questions since batch 6 | — |
| B2 | **Question vs statement: test, don't assume** | Alternate and log | contested: Stories Unarchived's hits are questions; vidIQ (4M videos, mostly long-form) finds question-ending titles at 0.82x; OverseerOS: 23% of 1M+ Shorts hooks are questions | All questions now | Run the A/B under §6 |
| B3 | **Short and clean** | ≤ 60 characters, no emoji bait, #Shorts + ≤ 3 tags | official: >60 hashtags ignored; measured: Metricool, hashtags −10% views | OK | — |

### C. First frame and the first 1.5 s
| # | Item | 2 = | Why | Now | Gap |
|---|---|---|---|---|---|
| C1 | **Frame 0 is a poster** (G) | The most striking real image + the question on screen at frame 0; never black | official: views count from frame 1 (Aug 24 2026), so the feed judges from frame 0; measured: every top-64 niche Short and every Stories Unarchived first frame is a designed frame (docs/18) | **Black starfield frame 0 on all masters so far**; fixed in code Dec 11 for new renders | Re-render queued masters? (NEEDS OWNER, §6 #6) |
| C2 | **Key noun on screen at frame 0; first line opens a loop** | A ≤ 4-word headline with the name or number ("CARVED FROM ONE EMERALD") at frame 0; the spoken first sentence names it within ~3 s and opens a loop (aim ≤ 12 words; up to ~20 is fine if the headline carries it) | measured: OverseerOS median 11 words (1,178 Shorts hooks); TikTok attention: 24% of views skipped before 20% played (Zannettou, 9.2M views); frame study: the two English story hits open with 22-word lines under a 4-word headline (frames.md) | Mostly 6–19 words; several long (0016: 19) | Lint: headline ≤ 4 words at frame 0; warn above 20 spoken words |
| C3 | **Movement or change before 1.5 s** | Something moves on purpose (settle, reveal, wipe) | lore + editing chat study (docs/19) | Slow push only | Editing chat |
| C4 | **"You" or "this" in the first line** | Second person or a pointing "this" | measured: OverseerOS: 37% of 1M+ Shorts hooks use "you", 13% open "This/These" | Often "This…", rarely "you" | Script habit |

### D. Script: structure, pacing, length
| # | Item | 2 = | Why | Now | Gap |
|---|---|---|---|---|---|
| D1 | **Hook → evidence → re-hook → payoff** (G) | A second beat that changes what the viewer thought ("here's the twist"); a re-hook line at 40–60 % ("But here's what makes it strange…"); the opening promise paid after the middle, not in the first two sentences | measured: every breakout in §3 has a turn (then vs now "what's missing", "it's only 11 years old", "the Lakshmana Rekha isn't in Valmiki"); frame study: all 3 story hits re-hook at 31–44 s and pay off at 65–95 % (frames.md) | Many 5-shot reels are one fact + a question | Require a written twist line and re-hook line |
| D2 | **Length fits the payload** | 35–60 s for a story with a twist; 8–15 s for a single visual puzzle (spot-the-difference); never 20–30 s of one fact | measured: Stories Unarchived hits 34–63 s; pv_explores puzzles 8–10 s; Kuaishou: duration-debiased ranking (papers) compares a video only with videos of its length | **Most reels 21–29 s, one fact** | Batch 6 test is running (0050–0055) |
| D3 | **Every sentence earns its place** | No sentence repeats the title; payoff before the last 3 s | measured: Metricool: AVD ~16 s per Short in 2026; lore | OK | — |
| D4 | **Truth labels on screen** | FACT / TRADITION / CONTESTED stamped when said | our edge; docs/15 §7 | Not built | Editing chat |
| D5 | **Narrator with a point of view** | A relaxed, amused voice that reacts ("which is a strange thing to carve on a temple") | measured: top 2026 creators are personalities in local language (C&T); lore | Kokoro am_michael at 1.16x, neutral | Voice tests (CosyVoice2/Orpheus) still pending |

### E. Visuals and editing
| # | Item | 2 = | Why | Now | Gap |
|---|---|---|---|---|---|
| E1 | **A visual for every sentence** (G) | New visual every 2–3 s, each caused by a word | owner rule Dec 11; LENSGRAPHER study (docs/19) | Rule set Dec 11; older masters 4–7 s per photo | — |
| E2 | **Evidence on screen** | The real object, circled; old photo vs now | measured: pv_explores "spot what's missing" 354K; docs/15: then-vs-now ×15–200 | Callouts built (docs/19) | Then-vs-now set-piece (§6 #3) |
| E3 | **Safe zones, never majority text** | Text clear of bottom 20% / right 15%; < ⅓ of frame | official: Instagram shows "majority text" reels less (Mosseri 2023) | Mostly OK | Text-coverage check in sheet |

### F. Sound
| # | Item | 2 = | Why | Now | Gap |
|---|---|---|---|---|---|
| F1 | **Voice from 0.0 s, clean and loud** | No lead-in, −14 LUFS-ish | lore | OK | — |
| F2 | **Music with a pulse, drop before the payoff** | A beat that stops a moment before the twist | docs/19 #9; lore | Pulse now default (Dec 11) | — |
| F3 | **Trending audio** | Not for narrated explainers; a quiet trending track under the voice only on Instagram if licensed | official: Reels ranking predicts "go to the audio page" (Mosseri 2023) | None | Instagram chat: low priority |

### G. Ending, loop, comments, shares
| # | Item | 2 = | Why | Now | Gap |
|---|---|---|---|---|---|
| G1 | **Seamless loop** | Last frame flows into frame 0; no end card or fade | official: a replay is a view (2025) and counts from frame 1; measured: LENSGRAPHER loops all 4 (docs/19) | Loop fade built (docs/19 #5); old masters end on a question card | — |
| G2 | **A comment prompt people can answer from their own life** | "Which temple near you has a door nobody opens?" not "What else is older than you'd think?" | measured: our comments are 0–1 on every reel; Stories Unarchived's hit 316 comments; lore on comment weight | Generic "what else…" questions | Script rule (§6 #7) |
| G3 | **A send trigger** | A reason to send it to one person ("send this to someone from Odisha") | official: Reels ranks on reshares; Mosseri: sends matter for non-followers | IG caption only | Put it in the narration for Indian-place reels |
| G4 | **Pinned comment with the sources** | Pinned first comment: the key source + a question | lore; builds trust for a truth-labelled channel | None | Growth chat (posting code) |

### H. Cover, series, posting
| # | Item | 2 = | Why | Now | Gap |
|---|---|---|---|---|---|
| H1 | **Custom cover** | Set on YouTube and Instagram | official: covers only show on shelves/search/profile (docs/18) | Live on all 52 YouTube uploads (Dec 11, thumbnails chat; `covers-set.yml` every 2 h); Instagram `cover_url` from the next post | Series cover style once series exist |
| H2 | **Series** | Each reel belongs to a named series ("Then vs Now", "Why…?", "Ramayana in stone") with a playlist | official: Shorts series feature (Sep 23 2026); measured: pv_explores and HeyHistorically both repeat one format after the hit | Ramayana series only | Growth chat: playlists |
| H3 | **Double down within 48 h** | When a reel beats 5× the channel median, the next 3–5 reels use the same format/topic family | measured: the breakouts that lasted in §3 followed up within 1–4 days; those that didn't (BuiltIn3D) or went generic (YugTalesX) fell back | Pipeline queues 4–9 days ahead | §6 #2 |
| H4 | **Pace** | 1–3 a day, ≥ 4 h apart, no bursts | official: no penalty for frequency (Sherman); measured: Metricool per-Short best at 2–4/week; vidIQ: best-of-N | 3 a day + specials | Keep |

### I. After posting: signals to watch and when to act
| Hour | Look at | Act |
|---|---|---|
| 1 h | Views (public count) | < 50: check it's actually in the feed (Shown in feed in Studio) |
| 24 h | Views ÷ channel median at 24 h; likes/views; comments | ≥ 5×: a winner, double down (H3). ≤ 0.2×: note the topic family |
| 48–72 h | Studio: viewed vs swiped, avg % viewed, shares, subs gained | Retention dip at 0–3 s → hook; dip mid-way → cut a sentence |
| 7 / 30 d | Late growth | YouTube says many videos get most views a month later (Beaupré) |
## 5. Audit: our reels against the checklist

**Method.** All 22 public reels, public view counts fetched Dec 11 07:28Z (most ~24–48 h old; 0026 and 0038 are hours old and left out). I scored the 7 items that vary between our reels (A1 audience-native, A3 arousal, B1 title gap, C2 hook line, D1/D2 depth and length, G2 ending prompt, trend peg), 0–2 each, by reading each episode's YAML and title. One scorer, so treat it as rough. The items every reel shares are listed separately below.

**Items every reel fails today** (so they can't explain differences between our reels, but they do separate us from the breakouts in §3):
- C1: frame 0 is a near-black starfield on every master (docs/18). Fixed in code Dec 11 for new renders.
- G1: no loop; every reel ends on a question card.
- G2/G4: 0–1 comments on every reel; no pinned comment; no replies.
- H1: no custom cover at the time these reels went out (covers were back-filled on all uploads Dec 11).
- D5: same neutral TTS voice at 1.16×.
- H2: only one series (Ramayana in stone).

| Reel | Views (Dec 11) | Score /14 | Audience | Arousal | Title gap | Hook | Depth | Ending | Peg |
|---|---|---|---|---|---|---|---|---|---|
| 0041 Hampi thousand Ramas | 1,728 | 9 | 2 | 1 | 1 | 1 | 1 | 1 | 2 |
| 0004 Rani ki Vav upside down | 1,583 | 10 | 2 | 2 | 1 | 2 | 2 | 1 | 0 |
| 0008 Hotel since 705 | 1,414 | 4 | 0 | 1 | 0 | 2 | 0 | 1 | 0 |
| 0002 Kailasa never built | 1,393 | 10 | 2 | 2 | 1 | 2 | 2 | 1 | 0 |
| 0017 Abu Simbel moved | 1,311 | 6 | 0 | 2 | 1 | 1 | 0 | 2 | 0 |
| 0005 Mammoths / pyramid | 1,204 | 6 | 0 | 2 | 0 | 2 | 1 | 1 | 0 |
| 0012 Ajanta graffiti | 1,030 | 7 | 2 | 2 | 1 | 1 | 0 | 1 | 0 |
| 0023 Borobudur lost | 1,007 | 6 | 0 | 2 | 1 | 2 | 0 | 1 | 0 |
| 0010 Dodo / Taj | 994 | 4 | 1 | 1 | 0 | 2 | 0 | 0 | 0 |
| 0040 Rama X | 955 | 10 | 1 | 1 | 2 | 2 | 1 | 1 | 2 |
| 0014 Sanchi / Colosseum | 951 | 5 | 2 | 1 | 1 | 1 | 0 | 0 | 0 |
| 0016 Nalanda / Oxford | 941 | 5 | 2 | 1 | 1 | 1 | 0 | 0 | 0 |
| 0015 Brihadeeswarar / Hastings | 908 | 5 | 2 | 1 | 1 | 1 | 0 | 0 | 0 |
| 0024 Khajuraho 85 → 22 | 753 | 7 | 2 | 1 | 1 | 2 | 0 | 1 | 0 |
| 0003 Iron pillar | 320 | 8 | 2 | 1 | 1 | 1 | 2 | 1 | 0 |
| 0022 Konark chariot | **0** | 7 | 2 | 1 | 1 | 2 | 0 | 1 | 0 |
| 0020 Ise rebuilt | **0** | 6 | 0 | 2 | 1 | 2 | 0 | 1 | 0 |
| 0021 Lalibela | **0** | 6 | 0 | 2 | 1 | 2 | 0 | 1 | 0 |
| 0018 Göbekli Tepe | **0** | 5 | 0 | 2 | 1 | 2 | 0 | 0 | 0 |
| 0019 Hagia Sophia | **0** | 3 | 0 | 1 | 1 | 1 | 0 | 0 | 0 |
| 0009 Guillotine / Star Wars | **2** | 3 | 0 | 1 | 0 | 2 | 0 | 0 | 0 |
| 0011 Samurai / telephone | **0** | 3 | 0 | 1 | 0 | 2 | 0 | 0 | 0 |

**Does the checklist predict the results?**
1. **Not the zero-view reels.** Their scores (3–7, mean 4.7) overlap the reels that got ~900–1,000 views (0014/0015/0016 score 5; 0022 scores 7). Rank correlation over all 22: 0.38, and that comes mostly from the zero group being non-Indian trivia. The zeros all went public on Dec 9 between 14:23 and 20:54 UTC during the 16-upload day, five of them through scheduled `publishAt`. That points to distribution (docs/15 §0), not content. The checklist is not the tool for that; Studio's "Shown in feed" is.
2. **Not the spread between the others either, because there is almost no spread.** Distributed reels got 753–1,728 views (2.3×; rank correlation with score 0.19, n = 15). The two 40–46 s story reels (0002, 0004) and the trend-pegged Hampi reel (0041) lead, the 45 s iron pillar is last. That is noise inside YouTube's first test pool.
3. **The real comparison is with the breakouts.** None of our reels has done ≥ 5× our median; every channel in §3 got its first hit at 10–400× its own median. On the items where the breakouts are uniform and we are uniformly zero (frame 0, a twist, a question people already have, a follow-up format), the checklist does separate us from them. That is the evidence it's built on, and why the top changes in §6 target those items.

**Re-test:** score batches 6–7 (0050–0055 and after) before they post and compare at 48 h; by Christmas we'll have ~40 scored reels, enough to see whether the score tracks views.
## 6. Top 10 changes, ranked by expected impact ÷ effort

| # | Change | Impact | Effort | Owner | Evidence |
|---|---|---|---|---|---|
| 1 | **Question-first topics.** Every reel starts from a question Indian viewers already ask or argue about ("Was Krishna right…?", "Is this the first…?", "Why is Jagannath only 11?"), with a concrete anchor (a number, an object, a date). Write the question and the one-line twist *before* picking photos. Title = that question. | high | low | **script/research (ticks)** | §3 patterns 2–3; Stories Unarchived questions 132K–2.67M vs statements 3–12K; Upworthy [11] |
| 2 | **48-hour double-down.** When a reel reaches ≥ 5× the channel's 24-h median, put 2–3 follow-ups that keep the *same specific element* (same place/person/myth + same format) into the next 48 h, using special slots so the queue isn't reshuffled. Research keeps one follow-up idea per reel ready. | high | medium | **timing (growth)** detects and slots; **ticks** write the follow-ups | §3 pattern 4 (pv_explores, basicgurumpsc vs YugTalesX, thewarwolf, BuiltIn3D) |
| 3 | **"Then vs now: spot what's missing" format.** A real dated old photo vs a photo from the same spot today, a 2–3 s pause, then a ring on what changed; 10–20 s, loops. A series with its own playlist. | high | medium | **editing** (set-piece, docs/15 §7 #1) + **ticks** (photo pairs) | pv_explores 354K + 4 follow-ups; letslivehistory 19M; docs/15 ×15–200 |
| 4 | **Length follows the payload.** Stop 20–30 s single-fact reels. Story reels 40–60 s with a written twist line ("Here's the twist…"); puzzles 10–20 s. Judge batch 6's length test (0050–0055) at 48 h before locking it. | high | low | **ticks** | §3 pattern 6; our 40–46 s reels (0002, 0004) lead our table; Kuaishou duration-debiasing [14] |
| 5 | **Peg calendar for Indian questions.** The Ramayana film season (3–9M-view Shorts in the scan), festivals and pilgrimages, temple news (Konark drilling): publish within 24–48 h of the peg, question titles. | high | medium | **trends** | UGPOCKET, ItihasaSoul, search scan |
| 6 | **Frame 0 = poster, and a loop, on every reel that still has to post.** The fix is in code for new renders (docs/18 §7); ~30 queued masters (0025–0055) still open on a black frame and end on a card. | medium-high | low (Mac time) | **editing** + **covers (thumbnails)** | Views count from frame 1 [1]; every breakout's first frame is a designed frame (docs/18) |
| 7 | **Endings that earn comments and sends.** A question viewers answer from their own life or region ("Which temple near you has a door nobody opens?"), a send line for Indian places ("Send this to someone from Odisha"), and a pinned first comment with the source. Reply to the first comments within 2 h. | medium | low | **ticks** (script); **growth** (pin + replies) | Our comments 0–1/reel vs 316 on the reference's hit; Reels rank on reshares [5] |
| 8 | ~~**Hindi test.**~~ Dropped by the owner (half our audience is US). Keep English; local language stays a lever only for a separate channel later. | — | — | — | basicgurumpsc, mastermind__, mystictemple9, UGPOCKET; YouTube 2026 report [4] |
| 9 | **A narrator with a point of view + truth stamps.** One amused aside per reel; FACT / TRADITION / CONTESTED stamped as said. Our signature against mystery bait. | medium | medium | **editing** (stamps, voice tests) | C&T 2026 [4]; thelostblog's vague bait now fails |
| 10 | **Named series + covers.** Every reel in a series ("Then vs Now", "Is It True?", "Ramayana in Stone") with a playlist and YouTube's Shorts series feature; series cover style in `cover.py` (custom covers are already live on every upload). | low-medium | low | **covers (thumbnails)** + **growth** | Shorts series (Sep 2026) [3]; docs/18 |

One experiment alongside: **question vs statement titles** (B2), alternating on similar topics for two weeks (growth chat). Our niche says questions; vidIQ's 4M-video study says question endings are 0.82× [18].

## 7. Decisions for the owner (answered Dec 11)
1. **Hindi test: dropped.** Owner: about half our audience is in the US, and US viewers are worth more later. Hindi reels would go to Hindi viewers and wouldn't directly hurt English reels, but a mixed-language channel confuses subscribers and the profile. The main channel stays English; a separate Hindi channel is a later option. Indian topics stay, told for a global English audience.
2. **Queued masters: not re-rendered.** Owner: leave scheduled reels as they are; the poster frame (already in code) applies to new renders only.
3. **Double-down slots: yes.** The pipeline may add up to 3 follow-up reels in extra slots within 48 h of a hit (growth + ticks).
4. **Frame study: done Dec 11** (downloaded on the owner's Mac; videos stay there; `research/breakout/frames.md`, §3). Owner had asked what this is: six other channels' viral Shorts whose frames I'd like to study; the cloud can't download from YouTube. If the owner wants it: download them with any free downloader into a Google Drive folder and share the link. https://youtube.com/shorts/n6xgfOx2sJY , https://youtube.com/shorts/x_fJg6Yhm98 , https://youtube.com/shorts/SL7D45j8jOQ , https://youtube.com/shorts/XcFsdwOsHTA , https://youtube.com/shorts/pfTveJNs-5Q , https://youtube.com/shorts/WpiDMC9HGB8

## Sources
1. YouTube Official Blog, "Engaged views explained" (Aug 19 2026): https://blog.youtube/inside-youtube/engaged-views-youtube-explained/
2. Todd Beaupré, Creator Insider (Sep 1 2026), reported by PPC Land: https://ppc.land/subscribers-skip-90-of-uploads-in-their-feed-youtube-director-says/ ; Todd Sherman, Shorts Q&A (docs/15 [13])
3. OutlierKit, YouTube algorithm updates 2026 (changelog citing the TeamYouTube post of Oct 1 2026; third-party): https://outlierkit.com/resources/youtube-algorithm-updates/
4. YouTube Culture & Trends 2026 (Dec 1): https://blog.youtube/culture-and-trends/youtube-2026-top-creators-songs-podcasts-trends/ ; new-creator study via Net Influencer: https://www.netinfluencer.com/youtubes-2026-culture-report-the-world-cup-gta-vi-and-a-wave-of-new-creators/
5. Instagram, "Instagram Ranking Explained" (Mosseri, May 2023): https://about.instagram.com/blog/announcements/instagram-ranking-explained
6. Instagram for Creators, Trial reels (Dec 2024): https://creators.instagram.com/blog/instagram-trial-reels
7. Social Media Today on Mosseri's 2026 ranking videos (Sep 24 2026): https://www.socialmediatoday.com/news/instagram-chief-shares-algorithm-insights-and-posting-tips/831326/ ; Pepper Agency summary (Oct 2026, secondary): https://www.pepperagency.com/blog/every-instagram-update-adam-mosseri-has-shared-in-2026---updated-october-2026
8. Chen et al., "Shorter Is Different: Characterizing the Dynamics of Short-Form Video Platforms" (2024): https://arxiv.org/abs/2410.16058
9. vidIQ Research, First 10 videos study (Jul 2026): https://vidiq.com/research/youtube-first-10-videos-study/
10. Berger & Milkman, "What Makes Online Content Viral?", Journal of Marketing Research 49 (2012): https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf
11. Le Quéré & Matias, "When curiosity gaps backfire" (Sci Rep 2025): https://pmc.ncbi.nlm.nih.gov/articles/PMC11704130/
12. Loewenstein, "The psychology of curiosity" (Psychological Bulletin 1994); Golman et al. on information demand: https://www.cmu.edu/dietrich/sds/docs/loewenstein/demandavoidance.pdf
13. Zannettou et al., TikTok data donations (CHI 2024): https://arxiv.org/abs/2301.04945
14. Kuaishou, "Deconfounding Duration Bias in Watch-time Prediction" (D2Q): https://arxiv.org/abs/2206.06003 ; follow-ups https://arxiv.org/abs/2306.17426 , https://arxiv.org/abs/2406.07932
15. ByteDance, "Monolith: Real Time Recommendation System" (2022): https://arxiv.org/abs/2209.07663
16. Zhao et al., "Recommending What Video to Watch Next" (YouTube, RecSys 2019): https://dl.acm.org/doi/10.1145/3298689.3346997
17. OverseerOS, YouTube Shorts hooks study (Aug 2026): https://www.overseeros.com/blog/youtube-shorts-hooks-study
18. vidIQ Research, title formulas study (Jul 2026): https://vidiq.com/research/youtube-title-formulas-study/
19. Metricool, YouTube Trends 2026 (799,718 videos): https://metricool.com/youtube-trends/
20. Mishra, "The Science of the First Three Seconds" (OSF preprint 2025, abstract only): https://sciety.org/articles/activity/10.31235/osf.io/rj2mz_v1
21. Our data: public YouTube Shorts pages and yt-dlp metadata, fetched Dec 11 2026: `research/breakout/case-channels-2026-12-11.csv`, `research/breakout/search-scan-2026-12-11.jsonl`; our reels' views: public pages Dec 11 07:28Z and `private/status/stats.json`.
