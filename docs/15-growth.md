# Growth study: winning the Shorts and Reels algorithms (Dec 10, 2026)

Written by the growth chat for the owner ("we have to win the algorithm"). It decides **what the next batch should be**. Nothing here changes the pipeline by itself: the owner decides, and render-code changes go to a module chat (list in §7).

Every claim carries a label:
- **official**: YouTube or Meta's own help pages, blog posts, or staff on record.
- **measured**: published data, or our own numbers.
- **lore**: creator folklore; treat it as a guess.

Sources are numbered [n] and listed at the end. The raw numbers are in `research/growth/*.csv`, and the scripts that collected them are in `research/growth/tools/`.

---

## Strategy: what to do now (read this first)

**The owner's theory:** "Because we upload so often (every 45–75 min), the feed only gets the most recent Short, so our Shorts compete with each other."

**Answer: no, not in the Shorts feed.** Here is the evidence:
- **official:** each Short is tested on its own, on "a set of people that may enjoy your video", mostly people who have never watched the channel [12][13]. There is "nothing in our systems" that triggers at 5 or 10 Shorts a day [13], and each video is judged on its own, not averaged with the channel [11]. Nothing official says one of a channel's Shorts pushes out another.
- **measured, our own:**
  - 0008 and 0017 went public in the same hour. Both reached ~1.2K (1,257 and 1,219).
  - 0003 and 0004 went public in the same hour and got 320 and 1,369. That is a content difference, not crowding.
  - 0015 and 0016 went public 35 min apart. Both picked up views within the hour (159 and 195).
- **Subscribers' feeds:** with 116 subscribers, this is a tiny share of views either way. YouTube says even subscribers skip about 90% of a channel's uploads [12].

**So what did go wrong with the 8 zero-view reels (0007, 0009, 0011, 0018–0022)?** Spacing doesn't explain it. 0007, 0009 and 0011 went public near 0005, 0008 and 0010, and those got views. Something per video kept them out of the feed: a restriction, a check, or how the scheduled publish happened. Only YouTube Studio can show which (§0). The new stats workflow will help once the token has full scope.

**Spacing is still worth keeping, for three reasons:**
- **Instagram:** a reel's first push goes to followers, so two reels at once split the same small audience (lore, but cheap to avoid).
- **Clean data:** one reel per slot makes each 48-hour number readable.
- **Bursts:** the zero-view reels came after the 16-upload day.

**Do now:**
1. **Leave today's schedule alone.** 0023 (09:30 IST) and 0024 (10:45 IST) are already going public, and 0026 at 18:00 IST is fine.
2. **Check 0018 in YouTube Studio** (restrictions, Shown in feed) before deciding anything about the 8 zero-view reels. **Don't re-upload them:** a duplicate upload looks like reused content (lore, but avoid the risk).
3. **Pace (owner, Dec 10): 3 a day, at 08:00, 13:00 and 19:00 IST**, set in `config/pipeline.json`. They are at least 5 h apart, all in Indian waking hours, with 19:00 at the evening peak. Batch 5 still has ~11 reels, about 4 days at this pace.
4. **Order for the rest of batches 3–5.** Indian sites first, in the 19:00 IST slot (Indian evening). World sites in the 08:00 and 13:00 slots.
   - **19:00 slots:** 0025 Hampi, 0027 Ashoka lions, 0029 langar, 0033 Juggernaut, 0034 Ellora, 0030 Ranakpur, 0028 Mahabalipuram.
   - **08:00/13:00 slots:** 0031 Tōdai-ji, 0032 Shwedagon, 0035 Bagan, 0036 Meteora, 0037 Petra.
5. **Make next (batch 6, when the owner turns research back on):**
   - mostly Indian temples, 35–50 s;
   - formats: "Why…?" behind a living tradition, then-vs-now with a real old photo, a hidden detail circled;
   - question titles;
   - one test: ~25 s vs ~45 s, judged on views at 48 h ÷ the channel median.

---

## 0. First: eight of our reels got zero views

**Update, Dec 10 04:21 UTC:** the 8 are still at 0–1 views. The owner sees no restriction notice. 0023 went public at 09:30 IST and got 166 views in 21 min, so new uploads do reach the feed. Next step: the stats workflow, once the token has full scope.

**measured** (public watch pages, Dec 10 03:57 UTC):

| Reel | Public for | Views | Likes |
|---|---|---|---|
| 0004 Upside down (Kailasa) | 17 h | **1,369** | 31 |
| 0002 Never built (Kailasa) | 19 h | **1,335** | 39 |
| 0008 Hotel since 705 | 11 h | **1,257** | 13 |
| 0017 Abu Simbel moved | 11 h | **1,219** | 33 |
| 0006 Fax older than phone | 14 h | 854 | 17 |
| 0010 Dodos / Taj | 14 h | 484 | 8 |
| 0005 Mammoths / pyramid | 12 h | 348 | 13 |
| 0003 Iron pillar | 17 h | 320 | 5 |
| 0016 Nalanda / Oxford | 1 h | 195 | 2 |
| 0015 Brihadeeswarar / Hastings | 26 min | 159 | 4 |
| **0007 Civil War pension** | 12 h | **0** | – |
| **0009 Guillotine / Star Wars** | 13 h | **1** | 2 |
| **0011 Samurai / telephone** | 10 h | **1** | – |
| **0018 Göbekli Tepe** | 10 h | **0** | – |
| **0019 Hagia Sophia** | 9 h | **1** | – |
| **0020 Ise shrine** | 8 h | **0** | – |
| **0021 Lalibela** | 7 h | **0** | – |
| **0022 Konark chariot** | 7 h | **1** | 2 |
| 0012–0014 | – | still private | |
| 0023/0024/0026 | – | scheduled, not yet public | |

The "Public for" column is the time shown on the page; for 0015 and 0016 it is clearly the time they went public.

How to read this:
- **The healthy reels are on par for a new channel.** vidIQ's study of 367,243 new Shorts channels found that a channel's first Short has a median of **1,362 views after 30 days** [16, measured]. Ours reached 1.2–1.4K in 11–19 hours.
- **Eight public reels got no feed traffic at all.** That is not "a weak hook": a weak Short still gets shown and swiped. Since March 2025 every start counts as a view [3, official], so even a Short that everyone swiped away would show views. Something is holding these back.
- All five from batch 2 (0018–0022) are among the eight. They went public 45 minutes apart in one evening, at the end of a day with 16 uploads. 0015 and 0016 went public by a different route hours later and picked up views straight away.
- What I cannot see without Studio access: whether the eight carry a restriction, are still in "checks", or were never actually published to the feed. **The owner should open one (e.g. 0018) in YouTube Studio**: look for a restriction or copyright notice, check *Analytics → Shown in feed* (0 means the feed never tested it), and compare it with 0017.
- **Lore** (not confirmed by YouTube): new channels that upload in bulk can have some Shorts held back. YouTube says it judges each video on its own [12, official], so I lean towards a per-video cause (a hold, a claim, or a publishing glitch with the API's scheduled `publishAt`) over a channel penalty.

Until this is understood, more reels just means more reels that may not be shown. **This is the first decision (§9).**

---

## 1. How the YouTube Shorts feed works now

| Topic | What is known | Label |
|---|---|---|
| How a Short is tested | The system finds "a set of people that may enjoy your video", then it "may get a lot more traffic or it may kind of taper off" (Todd Sherman, Shorts product lead). | official [13] |
| Who the first viewers are | Early tests reach "diverse audiences… people who've never watched the channel before"; YouTube is "not basing decisions just on those initial moments" (Todd Beaupré, Sept 2026). | official [12] |
| A weak video doesn't hurt the next | "If your last video wasn't so great and your next video is great, we want to realize the potential of each video." Each video is judged on its own; there is no channel penalty box. | official [11] |
| The key Shorts metric | Studio's **"Viewed vs swiped away"**: the share of feed impressions where the viewer chose to watch. Long-form uses click-through rate; Shorts use this. | official (metric) [13] |
| Target for viewed vs swiped | Creators cite "70%+" as the line for expansion. YouTube publishes no threshold. | lore [17] |
| Watch time | YouTube's recommendation system has long weighed clicks, watch time, survey answers, shares, likes and dislikes. Studio shows average watch time "among those who stayed to watch". | official [1][7] |
| Loops | A replay counts as a new view (since March 31, 2025). Whether replays help ranking: conflicting creator claims; YouTube says nothing official. | official (counting) [3]; lore (ranking) |
| Shares, comments, subscribes | Named only as general recommendation signals (sharing, likes) [7]. No official weights. | official (weak) |
| Posting time | "It's not something that we think about optimizing for" (Sherman). | official [13] |
| Posting frequency | "There is nothing in our systems that's like when you hit the five video or 10 short threshold per day…" (Sherman). Metricool's data on 800K videos: views *per Short* are best at 2–4 uploads a week, "no real ceiling" on the monthly total. | official [13]; measured [15] |
| Length | Shorts can run up to 3 minutes (uploads from Oct 15, 2024). Shorts over 1 minute with any copyright claim are blocked worldwide. No official sweet spot. Measured studies cluster top Shorts at 20–40 s, but say length alone explains little. | official [8]; measured [18] |
| Originality and AI | Content that is "mass-produced, generic, repetitive" or "looks like it's made with a template" cannot earn money (renamed "inauthentic content" in July 2025, clarified July 2026). The spam policy covers "using automated tools or AI to churn out high volumes of similar content with minimal changes". | official [2][4][9] |
| AI disclosure | Disclose realistic AI-made or altered content (Studio → AI use). "Disclosing AI content alone won't limit a video's audience." Clearly unreal content (e.g. flat illustration) needs no label. | official [5] |
| Hashtags | More than 60 hashtags and YouTube ignores them all; over-tagging can get a video removed from search. Metricool: hashtags on Shorts went with ~10% fewer views but ~9% more engagement (correlation only). | official [6]; measured [15] |
| Link from a Short to long-form | "Related video" link under the channel name; needs advanced features. Metricool: channels posting ~5 Shorts a month average 2× the views per long video (correlation). | official [10]; measured [15] |
| Views later | Many videos get most of their views a month or more after upload (Beaupré). | official (reported) [11] |

**Meaning for us:** the template rule [2] matters most. Our reels share one template by design. That is fine as long as each reel brings **new research and a new story**. It becomes risky if they start to look like the same video with the nouns swapped (the "connection" formula repeated 4× a day). Varied set-pieces, original research, and on-screen evidence are also our protection under the policy.

## 2. How Instagram Reels distribution works

| Topic | What is known | Label |
|---|---|---|
| Reels ranking | The most important predictions are how likely you are to "reshare a reel, watch a reel all the way through, like it, and go to the audio page." Reels are mostly shown to non-followers. | official [19] |
| What Instagram shows less | "Low-resolution or watermarked reels", "reels that are muted or contain borders", **"reels that are majority text"**, and reposts. | official [19] |
| Three numbers to track | Watch time, likes per reach, sends per reach. Sends matter "slightly more" for reaching non-followers. The "a send is worth 3–5 likes" figure is unsourced. | official as reported [21]; the multiplier is lore |
| Originality | Since 2024, when Instagram finds two identical reels it recommends the original. Accounts posting unoriginal content "10 or more times over the previous 30 days" lose recommendations. In April 2026 this was extended to photos and carousels. | official as reported [22][23] |
| Trial reels | Toggle "Trial" and the reel goes to **non-followers first**. Metrics come after about 24 h. Instagram can share it to followers automatically if it does well within 72 h. Scheduling trial reels: unconfirmed. | official [20] |
| Length | Reels up to 3 min can be recommended to non-followers (Jan 2025; previously up to 90 s). | official [24] |
| Hashtags | **Maximum 5** per post since Dec 2025. Mosseri: hashtags don't increase reach, but they tell people what a post is about. | official as reported [25] |
| The 3-second hold | Feed ranking predicts whether you "spend a few seconds on a post". No official 3-second figure exists for Reels. | official (Feed only) [19]; lore for Reels |
| Time and frequency | No official guidance. Buffer (9.6M posts, all formats): Wed and Thu at 9:00, 12:00 and 18:00 local. Other studies disagree. | measured, weak [26] |

**Meaning for us:** our reels are original, so originality ranking helps us. Three things to watch:
- **Text.** Our kicker and headline plus word captions must never make a frame "majority text".
- **Clean uploads.** Post the clean master, never a file downloaded from YouTube.
- **Sends.** Sends are the non-follower signal, so endings should give people a reason to send it to someone ("show this to someone from Odisha").

## 3. Our niche, in numbers

**measured**: public Shorts pages fetched Dec 10. Up to 24 recent Shorts per channel; "× median" is each Short's views divided by its own channel's median. Duration is not available from this route, because YouTube blocks yt-dlp from cloud IPs. It would work from the Mac (see §8).

| Channel | Subs | Median views | Best Short (× its median) | What it is |
|---|---|---|---|---|
| **Stories Unarchived** (our style reference) | 5.9K | **132,069** (n=13) | "Is This the World's First Shiva Temple?" 2.6M (×20) | 4 weeks old, ~3 Shorts a week, Hindu sacred places and epics, question titles |
| HistoricalHidden | 302K | 38,280 | "Dodda Ganapathi Temple of Karnataka" 923K (×24) | Indian temples, rituals, customs |
| ProjectShivoham | 475K | 23,686 | "Thirupparankundram Deepam Row: How Ancient Is This Tradition?" 247K (×10) | Hindu iconography, myth-busting |
| AncientArchitects | 642K | 17,222 | Great Pyramid shafts 95K (×5.5) | archaeology news |
| letslivehistory | 178K | 14,336 | "146 Years Ago… India's Postman RAN Through the Jungle" 580K (×40) | "N years ago" old-India scenes |
| DivinelyAncient77 | 1.2K | 4,010 | "Meenakshi Temple's… Ancient Sound Engineering" 221K (×55) | temple carvings and "mysteries" |
| rebuiltin60 (closest to us) | 1K | 2,243 | "Hampi Rebuilt: The City Compared to Rome" 20K (×8.8) | same sites as ours: Hampi, Kailasa, Rani ki Vav, Thanjavur |
| pv_explores | 215 | 1,771 | **"Hampi's Stone Chariot in 1856 vs. 2026: Spot What's Missing"** 353K (×200) | then-vs-now photos |
| YugTalesX | 73 | 1,325 | "How Did News Travel So Fast in Medieval India?" 36K (×27) | "How did people…" everyday history |
| ItihasaSoul | 586 | 861 | **"Why Konark's Temple Door Was Sealed for 123 Years"** 77K in 2 days (×89) | temples and saints, "why" titles |
| UnchartedX | 758K | 131,658 | Sphinx-temple granite block 3.1M (×23) | alt-history megaliths (avoid this genre) |
| basicgurumpsc | 2K | 6,126 | Marathi temple/nature wonder 558K (×91) | regional-language mysteries |

A search sweep shows how crowded each topic is: 252 Shorts from 14 temple/history searches; 149 were under a month old, from 147 different channels.

| Topic (recent Shorts) | Count | Median views |
|---|---|---|
| All recent | 149 | 868 (74% under 2K, 8% over 50K) |
| Kailasa / "carved from one rock" | 21 | 1,178 |
| Angkor | 10 | 289 |
| Abu Simbel cut into pieces | 6 | 706 |
| Göbekli Tepe | 3 | 66 |

What beats a channel's own median, and by how much:
1. **A living tradition or a secret, asked as "Why…?" (×10–90).** Konark door sealed 123 years (×89), Kukke Subramanya legend (×59), why men wear sarees in a temple (×2.4), why Jagannath is only 11 years old (Stories Unarchived, ×1.2 on a 132K median).
2. **Then vs now with a real old photograph (×15–200).** Hampi 1856 vs 2026 (×200), Hampi golden era (×36), "146 years ago" India (×40). We already own the material: Commons and Getty CC0 photos from the 1850s–1900s (0024 used an 1882 photo).
3. **Question titles that hold back the answer.** Stories Unarchived's top five are all questions ("Is This…?", "Why…?", "Was Krishna Right…?"). Their statement title "Ravana's Worst Mistake" is ×0.06.
4. **News pegs.** A court case or row about a temple tradition (ProjectShivoham ×10).
5. **India first.** The big wins are almost all Indian sacred places with Indian viewers. Western "older than" anchors (Hastings, Oxford, Colosseum) show no hits in the niche sample, and Angkor/Göbekli/Abu Simbel are crowded or dead.
6. **It is a power law.** Even good channels have 1–2 Shorts per 24 carrying most of the views. Stories Unarchived gets ×20 on one video from 13 uploads. This argues for fewer, better reels with more shots at the top, not for volume.

**Lore check:** "1,000 carvings / How is it possible? 🤯" mystery bait also scores (13M–39M on older uploads), but it is exactly the cringe we exclude. The format is fine; the false claims are not.

## 4. Our own reels: what the numbers say so far
**measured** (n=10 reels with views, all under a day old, so weak evidence):
- **The ~40-second Indian temple reels did best.** 0002 Kailasa never built (1,335) and 0004 upside down (1,369) are ~40 s; most later reels are 19–27 s.
- **Short "connection" trivia was mixed.** Hotel since 705: 1,257. Fax: 854. Mammoths: 348. Iron pillar: 320. Three trivia reels (0007/0009/0011) are in the zero group, so that comparison can't be read yet.
- **Likes per view.** Abu Simbel 2.7% and Kailasa 2.9% lead. Hotel 705 is 1.0%: viewed but not loved.
- **The channel itself.** It is named "ANANT GARG" with 116 subscribers, and still lists unrelated old uploads (a caterpillar video, "CONQUER YOURSELF", a trigonometry formula compilation). Viewers who tap the profile don't see a clear show. Changing that is the owner's call.

**What full-scope access would add:** the current token is upload-only. Adding the `yt-analytics.readonly` and `youtube.readonly` scopes (one re-consent by the owner) would give per reel:
- viewed vs swiped away and the "Shown in feed" count (which explains §0);
- average percentage viewed and the retention curve (where people leave);
- traffic sources, shares, and subscribers gained per Short.

Instagram's API gives reach, plays, saves and shares once `IG_TOKEN` exists. These per-reel numbers would replace public view counts as the score.

## 5. Recommendations for the next batch (batch 6)

### Topics, ranked
1. **"Why…?" behind a living Indian temple tradition, with the answer labelled fact or tradition on screen.** This is our edge over the mystery-bait channels: we show the evidence and stamp "TRADITION" or "FACT", like the reference's "WORLD'S FIRST?". Leads are in `research/leads-temples.md` (Growth leads, Dec 10).
2. **Then vs now: one real old photograph against today, same place.** We have the photo sources and the research method. Pick sites others haven't done (Hampi is taken this month).
3. **Hidden-in-plain-sight details at famous Indian temples.** One carving, one inscription, one engineering trick, shown and circled, with "evidence shot" set-pieces.
4. **Temple news explained**, only when there is a fresh, checkable peg (court case, restoration, discovery). Fast turnaround, two sources, neutral tone. Faith-sensitive: facts only.
5. **"Older than" connections**: keep as a second beat inside a reel, not as the hook.

### Titles
- Question or curiosity gap, answer withheld, under 60 characters, one number or name. For example "Why Was This Temple Door Sealed for 123 Years?", "This Temple Is Rebuilt Every 12 Years. Why?", "1868 vs Today: What Happened to This Gopuram?"
- Keep "#Shorts". Use up to 3 topical hashtags (place, deity, #IndianTemples).
- Drop emoji-bait like 🤯 unless it is our house style. The reference uses none in its title.

### Length
Aim for **35–50 s** for story reels: hook, evidence, legend, pivot, payoff, as in the reference (57 s). Keep 20–25 s only for a single-beat fact. Test it (§5 experiment).

### The first 1–2 seconds
- **Frame 1** is the most striking real image of the subject (or the then-vs-now split), already moving.
- The headline asks the question, and the voice starts at 0.0 s with ≤ 8 words that hold a specific number or name ("This door was sealed for a hundred and twenty three years").
- No logo, title card, black or fade-in.

### Ending and loop
- End on the open question in the reference's style ("FACT OR LEGEND?" plus a comment prompt).
- Make the last frame or line lead back into the first, so a replay feels natural.
- No outro card and no fade to black.
- For Instagram, a send line: "Send this to someone who's been to Puri."

### Captions and on-screen text
- Keep word captions plus the kicker/headline (silent viewers).
- Never let text cover most of the frame (Instagram downranks "majority text").
- Keep captions out of the bottom ~20% and right edge, where the Shorts and Reels buttons sit.

### Instagram-specific
1. Post the clean master, not a YouTube download (no watermark, no borders).
2. Caption: the first line restates the question with the place name, for search. Then 2–3 lines of context, then **≤ 5 hashtags**.
3. Use **trial reels** for hook tests: the same reel with two different first lines, shown to non-followers, judged at 24–72 h.
4. Track sends per reach and watch time, not likes.

### What to stop doing
- **Bursts.** Never several reels public within an hour or two, and not 16 uploads in a day: it's within YouTube's rules, but it is the pattern around our zero-view reels.
- Crowded topics: Kailasa "one rock", Abu Simbel cut up, Göbekli Tepe, Angkor "biggest temple". We already have ours; no more.
- Western-only religious sites as the main topic (Hagia Sophia, Meteora, Petra) until the numbers say otherwise. The audience in this niche is Indian.
- Title-states-the-answer phrasing ("The Fax Machine Is Older Than the Telephone"). Use a question with the gap instead.
- Nouns swapped into one identical formula reel after reel (YouTube's "template" rule). Vary the set-pieces and structure across a batch.

### Posting time and pace
- **Time of day hardly matters on YouTube** [13, official]. For Instagram, the first hour reaches followers first, so prefer Indian waking hours: 06:00 IST is fine, 00:00 IST is the weakest (lore).
- Slots: **3 a day at 08:00, 13:00 and 19:00 IST** (owner, Dec 10). If we go back to 4 a day, use 07:00, 12:00, 15:00 and 18:00 IST rather than 00:00 (Indian waking hours, for Instagram's follower-first push; lore).
- **Pace.** Every 6 h (4 a day) is allowed and isn't penalised [13]. The evidence points to **fewer, deeper reels**:
  - per-post views peak at 2–4 a week [15];
  - our style reference wins at ~3 a week;
  - hits follow a power law, so one 100K reel beats twenty 1K reels.
- **Decided:** 3 a day (owner, Dec 10), at least 5 h apart. Make batch 6 with more research and shots per reel, and judge it after a week.

### One experiment per batch
- **Batch 6: length.** Make half the reels ~25 s and half ~45 s, on similar topics, posted alternately.
- **The single number to watch: views at 48 h ÷ the channel's median views at 48 h.** With full Analytics, use "viewed vs swiped away" instead.
- Later batches, one at a time: title as a question vs a statement; then-vs-now vs a plain photo opener; Instagram trial-reel hook A vs B.

## 6. Topic leads
Added to `research/leads-temples.md` under "Growth leads (Dec 10)". Leads only: each still needs two sources and the method in `docs/09-research-method.md`.

## 7. Changes that need render code (for a module chat, not done here)
1. **Then-vs-now set-piece:** an old photo and a new photo of the same view, with a wipe or slider and a year label on each side.
2. **"FACT / TRADITION / CONTESTED" stamp** driven by the claim's `status`, so the label is on screen when a claim is spoken (the reference's "WORLD'S FIRST?" device).
3. **Cold open:** no lead-in. Voice and motion start at frame 0, and the headline is visible in the first frame.
4. **Loop ending:** drop any fade or outro, and make the end frame match the first shot.
5. **Platform safe zones:** captions and stamps stay clear of the bottom ~20% and the right ~15%.
6. **Text-coverage check** in the review sheet: flag any frame where text covers more than about a third of the image (Instagram's "majority text" rule).
7. **Instagram caption builder:** keep at most 5 hashtags (posting code; a pipeline chat, not render).

## 8. Data tools and access
- The lead chat built `reelmaker/stats.py` and `stats.yml` (`private/status/stats.json`; % viewed, shares, subscribers per reel). This chat will run them once the owner has re-authorised the token with the `youtube` and `yt-analytics.readonly` scopes (`docs/07-pipeline.md`, YouTube steps 1 and 4), and fold the numbers in here.
- `research/growth/tools/` holds small scripts that read public Shorts pages (views, likes, age, title) for any channel or search. YouTube blocks yt-dlp from cloud IPs, so durations and full channel histories need a run from the Mac. One more permission was blocked: YouTube's internal "load more" API, so channel lists stop at the first page (~24–48 Shorts).
- Re-run weekly and compare our reels' 48-h views with the batch median.

## 9. Decisions for the owner
1. **The zero-view reels (§0).** Check 0018 in YouTube Studio (restrictions, Shown in feed). Hold new uploads until we know why, or keep posting?
2. ~~Pace~~ **Decided (owner, Dec 10): 3 a day**, at 08:00, 13:00 and 19:00 IST.
3. **Direction for batch 6. Decided (owner, Dec 10): "whatever is trending and will do well"**, which the data says is Indian sacred places.
   - **Main lane (~70%):** "Why…?" behind a living tradition, then-vs-now old photos, hidden details.
   - **Trend lane (~30%):** reels pegged to what is happening that week: the festival or pilgrimage season (e.g. Sabarimala; a Sabarimala Short got 1M views in 3 weeks in the sample), temple news, a restoration or discovery. Check dates and two sources, as always.
   - Re-check with the stats workflow after a week; drop whatever loses. **Channel (owner, Dec 10):** keep the name, and set the 8 old unrelated videos to Private.

## 10. YouTube and Instagram are separate games (owner, Dec 10)

The owner's point, and the study agrees: the two platforms reward different things, so they should be timed and dressed separately, not posted at the same moment.

| | YouTube Shorts | Instagram Reels |
|---|---|---|
| Who sees it first | Non-subscribers in the Shorts feed, tested video by video [12][13] | Followers and non-followers. Followers react first, so early reactions come from your own audience (lore for a small account) |
| What decides spread | Viewed vs swiped away, then watch time [13] | Watch time, sends per reach, likes per reach; reshares and full watches [19][21] |
| Does time of day matter | Hardly: "not something that we think about optimizing for" [13] | More: followers have to be awake. Best evidence: midweek mornings, noon and 18:00 local (Buffer, all formats) [26] |
| Text and caption | Title = the hook question; ≤ 3 hashtags; #Shorts | First caption line = keyword question; ≤ 5 hashtags (we use 3); a "send this to…" line |
| Frames | Captions clear of the right-side buttons | No "majority text" frames, no borders, no watermarks [19] |
| Testing | None built in: judge views at 48 h | Trial reels: shown to non-followers first, results in 24 h [20] |

**Instagram plan, approved by the owner and built Dec 10** (`reelmaker/instagram.py`; settings `instagram_slots_ist` and `instagram_delay_hours` in `config/pipeline.json`; `stats.yml` refreshes YouTube views before each Instagram slot):
1. **08:00, 18:00 and 20:00 IST on both** (owner, Dec 29; replaces the US times of Dec 28, which the owner judged not fruitful). 08:00 and 18:00 are the owner's fixed times. 20:00 comes from YouTube Studio's "When your viewers are on YouTube" chart (last 28 days, read Dec 29): 20:00-22:00 IST is "Most" all seven days, 18:00-20:00 on most weekdays, 08:00 "Many" every day, 01:00-06:00 "Few". Instagram gives no such data below 100 followers (we have 4), so it uses the YouTube slots; Buffer's study [26] also favours evenings, 18:00-23:00 local. Trend specials: 10:30, 13:00, 16:00 IST. Only the owner changes times.
2. **Newest, strongest reels first** (owner, Dec 28; before that: most YouTube views per hour). Each reel goes to YouTube first. After ~24 h it is ready, and each Instagram slot takes the newest ready reel; `instagram_order` in the config sets the order of the reels it lists. Date-tied specials go first.
3. **Trial reels for hook tests**, once a week (one reel, two openings). This needs the app, or API support if Meta offers it; the Instagram chat checks.
4. **Instagram-only dressing:** keep the 3-hashtag caption; add a send line ("Send this to someone who's been to Hampi"); pick a cover frame for the grid (a render module's job, later).

What stays the same on both: the reel itself (the same master), the research, and the truth labels.

## 11. Strong vs weak reels: rules for batch 8 (Dec 12)

**measured**, from `private/status/stats.json` at 02:24 UTC Dec 12. Live views; Analytics (retention and traffic source) covers the reels public up to Dec 10.
- "Rate" = views per hour since the reel went public, which compares reels of different ages.
- "Feed" = Shorts-feed views (traffic source SHORTS).
- "Viewed" = average percentage viewed.

| | Reel | Views (age) | Rate | First line | Feed / viewed |
|---|---|---|---|---|---|
| strong | 0034 Three religions, one cliff | 1,206 (19 h) | 63/h | "Three religions, carved side by side, into one cliff." | n/a |
| strong | 0041 Temple of a Thousand Ramas, Hampi | 2,120 (40 h) | 53/h | "This temple's name is often read as, a thousand Ramas." | n/a |
| strong | 0027 India's emblem is a real sculpture | 617 (13 h) | 47/h | "India's national emblem is a real sculpture." | n/a |
| strong | 0040 Thailand's king is Rama the Tenth | 1,178 (30 h) | 39/h | "Thailand's king is called Rama the Tenth. And that's not a coincidence." | n/a |
| strong | 0004 Built upside down | 1,610 (64 h) | 25/h | "This temple was built upside down." | 1,334 / 54% |
| strong | 0017 Cut into blocks, moved up a hill | 1,342 (58 h) | 23/h | "In the nineteen sixties, engineers sawed this entire temple into blocks…" | 1,244 / 71% |
| strong | 0002 Never built | 1,412 (65 h) | 22/h | "This temple was never built." | 1,295 / 63% |
| weak | 0026 Took 2,000 years to build | 542 (24 h) | 22/h | "This temple took almost two thousand years to build." | n/a |
| weak | 0025 As large as Rome, then vanished | 261 (13 h) | 20/h | "In fifteen twenty, a visitor said this city looked as large as Rome." | n/a |
| weak | 0039 Java tells the Ramayana in stone | 261 (16 h) | 16/h | "More than eleven hundred years ago, Java finished a temple for Shiva, and wrapped it in…" | n/a |
| weak | 0038 Ramayana battle carved on Angkor | 316 (21 h) | 15/h | "The biggest religious monument on Earth has the Ramayana's final battle carved into its walls." | n/a |
| weak | 0003 Iron pillar, barely rusted | 320 (64 h) | 5/h | "This iron pillar has stood out in the rain for sixteen hundred years." | 314 / 67% |
| stuck | 0009, 0011, 0018–0022 | 0–2 (53–60 h) | 0 | (normal hooks) | **0–1 / –** |

What separates them:
1. **The opening line.** Strong reels open with a short, flat statement of something that sounds impossible about a thing on screen: never built, upside down, three religions in one cliff, a king numbered like a sequel. Most are ≤ 9 words. Weak reels open on a date or background clause ("In fifteen twenty…", "More than eleven hundred years ago…") or a long sentence (14+ words) before the surprise.
2. **Concrete physical surprise beats a "this connects to that story" link.** In the Ramayana series, Hampi (2,120) and Rama the Tenth (1,178) are one hard fact each. "The Ramayana is carved on Angkor/Java" (261–316) is a cultural link that needs explaining first.
3. **Titles follow the same split.** Strong titles: a plain physical claim with an active verb ("Built Upside Down", "Cut Into Blocks and Moved", "Carved Side by Side"). Weak ones: "Tells the Ramayana in Stone", "Is Carved on", "Then It Vanished", "Took Nearly 2,000 Years". None of our titles has been a question yet, so question titles are still untested here.
4. **The audience is mostly US.** Channel views by country: **US 5,814, India 2,505**, then Philippines, UK, Canada. The owner was right. Strong reels work for someone who has never heard of Hampi; weak ones assume you know the Ramayana or Java.
5. **What did not separate them:** length (20–46 s on both sides), posting time (strong reels went out at 01:30, 13:00, 16:00 and 22:00 IST), and retention. The iron pillar held 67% of each view but the feed stopped at ~300. Retention matters only once the feed has already chosen a reel.
6. **The 7 stuck reels are a feed problem, not a content problem.** Feed views 0–1, and their hooks look like the strong ones. No content rule comes from them.

**Rules for batch 8: approved by the owner Dec 12, with length kept at 35–50 s** (sent to the research and scripts chat by the lead):
1. **First line ≤ 9 words: the impossible-sounding fact, said flat, about what is on screen.** No date, "In 18xx", "More than N years ago" or "The biggest X on Earth has…" in the opening; the date goes in line 2.
2. **Title = that same fact in ≤ 8 words with an active physical verb** (built, carved, cut, moved, sealed, buried, flooded, survived). Avoid "tells the story", "is carved on", "vanished", "connection".
3. **One hard fact per reel, visible in frame 1.** The first image shows the thing the line claims (the cliff with three shrines, the pit dug downward). Story links ("X appears in Y") go in the second half, not the hook.
4. **Write for a US viewer who has never heard the name.** Gloss every Indian name in ≤ 3 words the first time ("Hampi, a ruined capital"). One familiar Western comparison per reel is welcome, not required.
5. **Topic test before scripting:** could the hook land as a single sentence to someone who knows nothing about India? If it needs the Ramayana explained first, it is a second-half beat, not a reel.
6. **Length (owner): 35–50 s; 40–60 s for story reels.** Keep the regular slots.
7. **Test in batch 8 (owner yes):** make half the titles questions built on the same fact ("Why Was This Temple Built Upside Down?") and half plain statements. Alternate them in posting order, so neither kind gets the better slots.
   **How it is measured:** `stats.py` keeps a history of every run (`private/status/stats-history.jsonl`). `python -m reelmaker.titletest` takes each batch 8 reel's views at 24 h after going public (interpolated between runs), groups them as question (title ends in "?") or statement, and compares the medians. The growth chat reports once every batch 8 reel is 24 h old. With ~6 reels a side this is a direction, not proof: a gap under 1.5× counts as no difference.

---

## Sources
1. YouTube Help, Metrics to know / engagement: https://support.google.com/youtube/answer/9313698
2. YouTube Help, Channel monetization policies (generic/repetitive, reused, inauthentic content): https://support.google.com/youtube/answer/1311392
3. YouTube Help, Get started creating YouTube Shorts (view counting from 3/31/2025, engaged views, up to 3 min): https://support.google.com/youtube/answer/10059070 ; TechCrunch, Mar 26 2025: https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted
4. YouTube Help, Spam, deceptive practices and scams policy (automated or synthetic mass-production): https://support.google.com/youtube/answer/2801973
5. YouTube Help, Disclosing use of altered or synthetic content: https://support.google.com/youtube/answer/14328491
6. YouTube Help, Hashtags (60-hashtag limit): https://support.google.com/youtube/answer/6390658
7. YouTube Official Blog, On YouTube's recommendation system (Sept 2021): https://blog.youtube/inside-youtube/on-youtubes-recommendation-system/
8. YouTube Help, Understand three-minute YouTube Shorts: https://support.google.com/youtube/answer/15424877
9. TechCrunch, YouTube clarifies policies around AI slop (July 20, 2026): https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/ ; Tubefilter, July 13, 2026: https://www.tubefilter.com/2026-07-13/youtube-inauthentic-content-monetization-policy-update/
10. YouTube Help, Add a related video to your Shorts: https://support.google.com/youtube/answer/14075157
11. Search Engine Journal, YouTube algorithm myths debunked (Todd Beaupré, Creator Insider): https://www.searchenginejournal.com/youtube-algorithm-myths-debunked-insights-from-the-growth-team/510091/
12. PPC Land on Creator Insider "YouTube Algorithm 2026" (Beaupré, Sept 1 2026): https://ppc.land/subscribers-skip-90-of-uploads-in-their-feed-youtube-director-says/ (video: https://www.youtube.com/watch?v=rHLjxrbXmmY)
13. OutlierKit, quoting Todd Sherman, Creator Insider Shorts Q&A (Aug 2023): https://outlierkit.com/resources/youtube-shorts-algorithm/ (video: https://www.youtube.com/watch?v=n3jsYK_-aRU). The quotes are YouTube's; the page is a vendor's.
14. YouTube Help, Shorts analytics (viewed vs swiped away): https://support.google.com/youtube/answer/12942217 (named in [13], not fetched)
15. Metricool, YouTube Trends 2026 (799,718 videos): https://metricool.com/youtube-trends/
16. vidIQ Research, First 10 videos study (July 2026): https://vidiq.com/research/youtube-first-10-videos-study/
17. ContentMatch, viewed-vs-swiped ratio (creator lore): https://contentmatch.io/youtube-shorts-algorithm-viewed-vs-swiped-ratio-2026/
18. Piktochart, How long should YouTube Shorts be (2026): https://piktochart.com/blog/how-long-youtube-shorts/ ; Toptal: https://www.toptal.com/creator/post/youtube-shorts-length
19. Instagram, Instagram Ranking Explained (Mosseri, May 2023): https://about.instagram.com/blog/announcements/instagram-ranking-explained
20. Instagram for Creators, Trial reels (Dec 2024): https://creators.instagram.com/blog/instagram-trial-reels ; Meta newsroom: https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers-first-see-what-perfo/
21. Kompozy summary of Mosseri's ranking signals (secondary, unsourced in places): https://kompozy.io/news/instagram-mosseri-ranking-signals-guidance ; Buffer guide: https://buffer.com/resources/instagram-algorithms/
22. Engadget, Instagram rewards original content (Apr 30 2024): https://www.engadget.com/instagrams-algorithm-overhaul-will-reward-original-content-and-penalize-aggregators-130018977.html
23. Tubefilter, Instagram removes recommendations for aggregators (Apr 30 2026): https://tubefilter.com/2026/04/30/instagram-removes-algorithm-recommendations-repost-content-aggregator
24. Instagram for Creators, Finding success on reels in 2025 (3-minute reels recommended): https://creators.instagram.com/blog/the-latest-with-instagram
25. Social Media Today, Instagram limits hashtags (Dec 2025): https://www.socialmediatoday.com/news/instagram-implements-new-limits-on-hashtag-use/808309/ ; Business Today: https://www.businesstoday.in/technology/news/story/no-more-hashtag-stuffing-instagram-limits-hashtag-usage-to-just-5-per-reel-and-post-507444-2025-12-19
26. Buffer, Best time to post on Instagram (9.6M posts): https://buffer.com/resources/when-is-the-best-time-to-post-on-instagram
27. Our data and the niche data: public YouTube Shorts pages and returnyoutubedislikeapi.com (lagging view counts), fetched Dec 10 2026; `research/growth/*.csv`.
