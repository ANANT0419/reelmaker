# YouTube and YouTube Shorts trend sources for an automated reader

Scope: free, legal ways for a small faceless Shorts channel (temples, religion, history, archaeology; India plus global English audience) to learn what is trending on YouTube and Shorts, with endpoints, limits and quota math for an hourly or daily radar. Researched 2026-12-10. Items marked UNVERIFIED were not confirmed against a primary source in this session.

## 1. YouTube Data API v3: videos.list chart=mostPopular

### Takeaway
The call still exists and costs 1 unit, but since 21 July 2025 the `mostPopular` chart is fed only by YouTube's Trending **Music, Movies and Gaming** charts, not the old general Trending list. For a temples/history niche it is close to useless as a topic source; at most it is a cheap "mainstream pulse" signal.

### Cited Findings
- Revision history, 10 July 2025: "the `mostPopular` chart will feature videos from the Trending Music, Movies, and Gaming charts", effective 21 July 2025, "in tandem with the deprecation of YouTube's Trending page." — [YouTube Data API revision history](https://developers.google.com/youtube/v3/revision_history)
- Endpoint: `GET https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&chart=mostPopular&regionCode=IN&videoCategoryId=0&maxResults=50&key=KEY`. `chart` has one valid value, `mostPopular`; `regionCode` is ISO 3166-1 alpha-2 (default US); `videoCategoryId` default "0" (no restriction); `maxResults` 1 to 50, default 5; public chart queries work with an API key. — [videos.list reference](https://developers.google.com/youtube/v3/docs/videos/list)
- Quota: videos.list costs 1 unit. Default allocation: "100 search.list calls, 100 videos.insert calls, and 10,000 units per day combined for all other endpoints"; quotas reset at midnight Pacific Time; all requests, including invalid ones, cost at least 1 point. — [Quota cost page](https://developers.google.com/youtube/v3/determine_quota_cost)
- Valid category IDs must come from `videoCategories.list`; an unknown one returns `videoCategoryNotFound`. — [videoCategories.list](https://developers.google.com/youtube/v3/docs/videoCategories/list)
- Developer Policies (storage): "an API Client must not store statistics retrieved as Non-Authorized Data for more than 30 days" (example: subscriber counts); other Non-Authorized Data may be stored temporarily "not longer than 30 calendar days", after which it must be deleted or refreshed. — [YouTube API Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- Developer Policies (derived metrics): API clients "must not (i) replace API Data with similar, independently calculated data, or (ii) access or use API Data to create new or derived data or metrics"; and "Do not aggregate API Data or otherwise use API Data or YouTube API Services to gain insights into YouTube's usage, revenue, or any other aspects of YouTube's business." — [YouTube API Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- A quota extension requires completing an API Compliance Audit. — [YouTube API Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- Third-party claim (not YouTube): trendreport.com says the all-categories trending list has carried no Shorts since mid-October 2026. — [trendreport.com](https://trendreport.com/charts/) (UNVERIFIED, third party)

### Inferences
- With the chart now drawn from Music/Movies/Gaming, asking for `videoCategoryId=27` (Education), `19` (Travel & Events), `22` (People & Blogs) or `24` (Entertainment) will probably return little, nothing, or music/gaming items. Inference only; needs a live test (see Gaps).
- Cost is trivial: e.g. IN + US + GB, category 0, hourly = 3 x 24 = 72 units/day (0.7% of the 10,000 pool). Keep it only as a "what mainstream India is watching" context feed, or drop it.
- Storage rule for the radar: keep raw API statistics no longer than 30 days (rolling window, purge older rows). Our own "views per hour" velocity number is technically "derived data" under the policy. For a private, internal research tool that never displays it publicly, the practical risk is low, but it is a grey area; flag to the owner.

### Gaps
- No live test was possible (no API key in this environment). Before relying on it, run one call per category (0, 1, 10, 19, 20, 22, 24, 27) for IN and US and record what comes back.
- Whether Shorts appear in the post-July-2025 `mostPopular` chart is not documented anywhere I found.

## 2. search.list (order=viewCount, publishedAfter, videoDuration=short) and velocity detection

### Takeaway
search.list is the main lever for niche discovery, and its cost changed in 2026: it now has its **own bucket of 100 calls/day at 1 unit per call** (not 100 units out of 10,000). That is about 4 searches per hour. Pair it with the separate, cheap `videos.batchGetStats` bucket (10,000 calls/day, 50 IDs per call) to re-measure views and compute velocity.

### Cited Findings
- Revision history, 1 June 2026: "API calls to the `videos.insert` and `search.list` methods will be charged to their own respective quota buckets"; all other methods stay in the existing bucket; more quota via the Quota Extension Form. — [Revision history](https://developers.google.com/youtube/v3/revision_history)
- Quota page (current text): "The search.list and videos.insert methods have their own quota buckets. Each of these methods has a default daily limit of 100 per day. The quota cost is 1 per call." Each extra results page (pageToken) is another call. — [Quota cost page](https://developers.google.com/youtube/v3/determine_quota_cost)
- search.list parameters: `order` = date, rating, relevance, title, videoCount, viewCount; `publishedAfter` RFC 3339 (e.g. `2026-12-09T00:00:00Z`); `videoDuration` = any, short, medium, long; also `regionCode`, `relevanceLanguage`, `safeSearch`, `videoCategoryId`, `type`, `pageToken`. The current page does not state the minute thresholds for `short` or the maxResults ceiling. — [search.list reference](https://developers.google.com/youtube/v3/docs/search/list)
- New method, 3 June 2026: `GET https://youtube.googleapis.com/youtube/v3/videos:batchGetStats?id=ID1,ID2,...&part=statistics,snippet,contentDetails&key=KEY`. Up to 50 IDs per call; returns viewCount, likeCount, commentCount, publishTime, duration; invalid IDs are dropped rather than failing the batch; "1 unit per call, with default limits of 10,000 calls per day and 600 calls per minute per project" in its own bucket; public videos work with an API key. — [videos.batchGetStats reference](https://developers.google.com/youtube/v3/docs/videos/batchGetStats); [Revision history](https://developers.google.com/youtube/v3/revision_history)
- View-count semantics changed twice: from 31 March 2025 Shorts views count every start or replay with no minimum watch time; from 27 August 2026 public views for all formats count from the first frame (engaged views still drive monetization/analytics); from 16 November 2026 viewCount also includes TV co-views. — [Revision history](https://developers.google.com/youtube/v3/revision_history); [batchGetStats field docs](https://developers.google.com/youtube/v3/docs/videos/batchGetStats)

### Inferences
Suggested hourly radar quota plan (default quotas, no extension):
- **Discovery (search bucket, 100/day):** ~4 calls per hour. Example rotation over 24 h: 96 calls = 24 query slots x 4/hour, e.g. queries like "temple history", "ancient temple", "archaeology india", "mandir rahasya", "shiva temple", "kailasa temple", "harappa", "ramayana", each with `type=video&order=viewCount&publishedAfter=<now-48h>&videoDuration=short&maxResults=50` and alternately `regionCode=IN&relevanceLanguage=en` / `hi` / `regionCode=US`. One page per query; never paginate (each page burns a call).
- **Velocity (batchGetStats bucket, 10,000/day):** track up to 500 candidate video IDs hourly = 10 calls/hour = 240/day (2.4% of the bucket). Velocity = delta views / delta hours between snapshots. Comfortable even at 2,000 IDs hourly (960/day).
- **Watched channels (main bucket, 10,000/day):** `playlistItems.list?playlistId=UU<channelId-suffix>&part=contentDetails&maxResults=10` costs 1 unit; 150 niche channels hourly = 3,600 units/day, leaving room for `channels.list`, `videos.list` (1 unit, 50 IDs) and the mostPopular pulse.
- Because view counts now include replays, first-frame views and TV co-views, Shorts view numbers are inflated relative to long-form. Compare velocity only within Shorts, and prefer likes/comments-per-view as a second signal.
- `videoDuration=short` historically meant under 4 minutes (not confirmed in current docs), which still catches some non-Shorts; filter by `contentDetails.duration` <= 180 s afterwards (Shorts can be up to 3 minutes since Oct 2024; UNVERIFIED in this session).

### Gaps
- Exact `short` threshold and maxResults ceiling are not stated on the current search.list page.
- Whether the old 100-unit search cost still applies anywhere (e.g. to projects created before June 2026) is not stated; the current quota page says 1 per call in its own bucket.
- No official signal that tells you a video is a Short (no `isShort` flag found); duration plus vertical thumbnail is the practical heuristic.

## 3. YouTube Trending page and YouTube Charts (charts.youtube.com)

### Takeaway
The Trending page and "Trending Now" list were retired in July 2025. Their replacement, YouTube Charts, is almost entirely music, podcasts and trailers; the only Shorts chart is **Top Songs on Shorts** (daily and weekly), useful for trending audio but not for topics. No public API; scraping is against the ToS.

### Cited Findings
- YouTube announced on 10 July 2025 it was retiring the Trending page and Trending Now list, citing visits that had "decrease[d] significantly"; replaced by category charts (music videos, weekly podcasts, movie trailers); trending gaming moved to the Gaming Explore page. — [TechCrunch](https://techcrunch.com/2025/07/10/youtube-is-getting-rid-of-its-trending-page-and-trending-now-list); [Tubefilter](https://www.tubefilter.com/2025/07/10/youtube-replacing-trending-tab-ranking-charts-popular-content/)
- Removal date 21 July 2025 per YouTube's support page as reported by Android Authority. — [Android Authority](https://www.androidauthority.com/youtube-trending-removed-3576664)
- Chart list as of Sept 2026: Trending (new songs), Daily Top Music Videos, Daily Top Songs on Shorts, Trending Movie Trailers (daily); Top Songs, Top Artists, Top Music Videos, Top Songs on Shorts (50 songs, ranked by Shorts created, no view counts), Top Podcast Shows (weekly). Shorts charts launched Nov 2023; podcasts May 2025. No export or API is mentioned. — [PPC Land, "Explaining YouTube Charts"](https://ppc.land/youtube-charts/) (secondary source)
- YouTube's robots.txt disallows `/youtubei/` (the internal API that the Charts site and youtube.com front end call), `/results` (search results pages) and `/feeds/videos.xml` (channel RSS) for all user agents. — [youtube.com/robots.txt](https://www.youtube.com/robots.txt) (fetched 2026-12-10)
- YouTube ToS (effective 5 Jan 2022, still current): users may not "access the Service using any automated means (such as robots, botnets or scrapers) except (a) in the case of public search engines, in accordance with YouTube's robots.txt file; or (b) with YouTube's prior written permission." — [YouTube Terms of Service](https://www.youtube.com/static?template=terms)
- Developer Policies also forbid API clients to "directly or indirectly, scrape YouTube Applications or Google Applications, or obtain scraped YouTube data or content." — [Developer Policies](https://developers.google.com/youtube/terms/developer-policies)

### Inferences
- An automated reader should not hit charts.youtube.com; a human glance at "Top Songs on Shorts, India, weekly" once a week is the clean route.
- Paid or free third-party mirrors of the Charts (e.g. Apify actors, chartslist.com, soundcharts) exist but are scraped data; using them moves the ToS issue to the vendor but does not remove it for the Developer Policies ("obtain scraped YouTube data").

### Gaps
- No official JSON/CSV download of YouTube Charts was found.
- I did not confirm whether a general-video or Shorts-video chart (not songs) was added in late 2026.

## 4. Official trend reports and creator tools (Culture & Trends, Think with Google, Studio Research/Inspiration)

### Takeaway
YouTube's official trend writing is periodic and editorial (monthly "Trending Now" blog posts, yearly Culture & Trends reports, Think with Google). Good weekly reading for a human or an LLM summariser, not an hourly signal. The in-Studio tools are creator-only and have no API.

### Cited Findings
- YouTube Culture & Trends publishes on blog.youtube, including a monthly "Trending Now" round-up (e.g. September 2025) and the 2025 end-of-year summary. — [Trending Now, Sept 2025](https://blog.youtube/culture-and-trends/trending-now-september-2025/); [End of year 2025](https://blog.youtube/culture-and-trends/end-of-year-summary-2025/)
- Think with Google / Google Business publishes country editions of "2025 YouTube trends", including an India edition. — [Google Business, India](https://business.google.com/in/think/search-and-video/2025-youtube-trends/)
- Shorts averaged 200 billion daily views in 2025 (eMarketer figure). — [Search summary citing eMarketer](https://www.emarketer.com/topics/category/shorts) (secondary, not checked at source)
- Studio "Trends"/Research: the help page describes cards with Shorts search terms related to topics your audience watched in the last 28 days and "content gaps". — [Explore trends on YouTube (Help)](https://support.google.com/youtube/answer/11962757)
- Inspiration tab: "Starting August 2026, we are gradually deprecating the Inspiration tab"; use Ask Studio instead. Desktop only, English ideas only. — [Explore Inspiration tab (Help)](https://support.google.com/youtube/answer/15575509?hl=en)
- A new Studio "Research" experiment (Aug 2026) shows other creators' videos with an "outlier multiplier" vs the creator's norm (4x to 132x in screenshots) and a "Watched by my viewers" filter; testing with "a small number of users", no rollout info. — [Tubefilter, 5 Aug 2026](https://www.tubefilter.com/2026/08/05/youtube-research-tab-outlier-multipliers-viewer-comparison-data/)

### Inferences
- The radar can fetch blog.youtube Culture & Trends posts weekly (plain web pages; fine to read like any visitor at low frequency) and hand them to Claude for a summary. Low priority for this niche.
- Studio Research/Trends is the best "official" niche signal, but only the owner can see it inside Studio (manual weekly check). It needs a channel with some history to be useful.

### Gaps
- youtube.com/trends hub itself was not fetched; I could not confirm its current contents or whether a 2026 Culture & Trends report is out.
- Which features the owner's account actually has (Research, Inspiration, Ask Studio) can only be checked in their Studio.

## 5. Google Trends with the YouTube Search filter (gprop=youtube)

### Takeaway
"YouTube Search" interest is available only in the Google Trends web UI (`https://trends.google.com/trends/explore?geo=IN&gprop=youtube&q=...`) with manual CSV download. The official Google Trends API is an invite-only alpha and does not document a YouTube property. The public daily-trends RSS is free and works, but is web search, not YouTube.

### Cited Findings
- Google Trends API alpha: announced 24 July 2025, application-gated; offers "a rolling window of the last 5 years", daily/weekly/monthly/yearly aggregation, region and sub-region comparison, "consistently scaled data"; the page does not list properties or quotas. — [Google Trends API page](https://developers.google.com/search/apis/trends)
- Still alpha in late 2026 with reports of applicants getting no response; pytrends (unofficial) archived April 2025. — [Medium, 2026](https://medium.com/@wordstotech/google-trends-api-in-2026-the-official-alpha-python-options-and-what-actually-works-95d50970cd46); [DEV Community](https://dev.to/clearpull/google-trends-api-in-2026-five-ways-to-get-the-data-compared-3jmb) (secondary)
- Trending-searches RSS works without a key: `https://trends.google.com/trending/rss?geo=IN` returned live items on 2026-12-10 with `ht:approx_traffic` and linked news items. — tested by fetch, [feed](https://trends.google.com/trending/rss?geo=IN)

### Inferences
- Hourly: poll the RSS for `geo=IN` and `geo=US`, keyword-match for festivals, temples, excavations, deities (useful for news hooks like a temple discovery or festival date). Low frequency polling of a published RSS feed is the intended use of a feed.
- Weekly, manual or semi-manual: check `gprop=youtube` for a fixed list of evergreen topics and festivals. Scraping the explore widgets is against Google's terms (same automated-access clause applies) and pytrends breaks often.
- Apply for the Trends API alpha anyway (free; clear use case); ask in the application whether YouTube Search property is supported.

### Gaps
- Not confirmed whether the alpha API exposes YouTube Search data.

## 6. Shorts trending audio and remix sources

### Takeaway
The only official, public source is YouTube Charts "Top Songs on Shorts" (daily and weekly, per country). In-app, the Shorts camera's sound picker shows trending sounds (manual). For a narrated history channel, trending audio matters little; keep music low under narration.

### Cited Findings
- Daily Top Songs on Shorts and weekly Top Songs on Shorts (50 songs ranked by Shorts created) exist per country. — [PPC Land](https://ppc.land/youtube-charts/)
- 2026 year-end Top Songs on Shorts lists (e.g. "misery." by pupsies) ranked by Shorts created with songs that debuted in 2026 or grew strongly. — [Yahoo, YouTube 2026 trends](https://www.yahoo.com/entertainment/articles/youtube-reveals-biggest-internet-trends-140000092.html)
- Commercial scrapers resell this as data (e.g. Apify "YouTube Shorts Trending Songs & Sounds Today by Country"). — [Apify](https://apify.com/s_actors/youtube-shorts-trending-sounds)

### Inferences
- Commercial songs in our own uploads bring Content ID claims and are unusable on the Instagram side for business accounts; trending audio is a weak lever for us. A weekly human look at India's Top Songs on Shorts is enough.

### Gaps
- No official API or export for the Shorts song charts.

## 7. yt-dlp and scraping YouTube search results

### Takeaway
Scraping youtube.com search, the Charts site or the internal `youtubei` API is against YouTube's ToS and the API Developer Policies, and the paths are disallowed in robots.txt. Use the Data API for metadata. yt-dlp for downloading a specific video to study locally is a separate, also ToS-restricted, act; the project already keeps such files out of git.

### Cited Findings
- ToS automated-access clause (see section 3). — [YouTube Terms of Service](https://www.youtube.com/static?template=terms)
- robots.txt disallows `/results`, `/youtubei/`, `/feeds/videos.xml`, `/get_video`, `/api/`. — [robots.txt](https://www.youtube.com/robots.txt)
- Developer Policies forbid using scraped YouTube data in an API client. — [Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- Commercial scraping vendors acknowledge ToS opposition but argue it is not an absolute legal barrier for public data (vendor opinion, not legal advice). — [ScrapeOps](https://scrapeops.io/websites/youtube/how-to-scrape-youtube)

### Inferences
- Channel RSS (`https://www.youtube.com/feeds/videos.xml?channel_id=UC...`) is a public feed YouTube itself serves, but robots.txt disallows it for crawlers. Low-rate reading of a handful of feeds is common practice, yet the API `playlistItems.list` (1 unit) is the cleaner route and fits the quota easily.
- Mixing a scraped source into a radar that also uses the API would breach the Developer Policies even if the scraping itself is tolerated in practice. Keep the radar API-only.

### Gaps
- Enforcement in practice (account or key bans) for low-volume scraping is not documented.

## 8. Third-party free tools (vidIQ, Playboard, Social Blade, NoxInfluencer, TubeBuddy)

### Takeaway
vidIQ's free public trends pages (per country and category, hourly, ranked by views per hour, no login) are the best free "trending velocity" view for a human. Playboard has a usable free tier with daily limits. These are for manual checking; automating them is against their own terms in most cases (not verified individually) and re-uses scraped/derived YouTube data.

### Cited Findings
- vidIQ "Free YouTube trends tool, updated hourly": `https://vidiq.com/youtube-trends/in/` (and per category, e.g. `/in/sports/`, `/in/nonprofits-and-activism/`), 50 videos per country, ranked by views per hour, shows total views, age, length; "Refreshes every hour"; no sign-up; a free account adds Outliers and Most Viewed. Shorts are not labelled. — [vidIQ India trends](https://vidiq.com/youtube-trends/in/)
- Playboard free plan: 1 user, up to 200 channel and 200 video chart entries, search results limit 40, 5 basic and 3 advanced channel analyses per day, 3 video analyses per day, 1 year of subscriber/views history; paid from $29/month (Basic) to $599 (Enterprise). Shorts ranking coverage not stated on the plan page. — [Playboard plans](https://playboard.co/en/plan)

### Inferences
- Weekly manual routine for the owner: vidIQ trends India for "Education", "Travel & Events", "People & Blogs"; Playboard most-viewed Shorts for India with a keyword.
- Social Blade, NoxInfluencer and TubeBuddy free tiers were not researched in this session.

### Gaps
- Social Blade, NoxInfluencer, TubeBuddy free tiers and their ToS on automated access: not verified.
- Whether vidIQ trend pages include Shorts: not stated.

## Summary: recommended radar design (inference, for the report writer)
- **Hourly (API, default quotas, one Google Cloud project, API key only):** 4 niche `search.list` calls (search bucket, 96/day); `batchGetStats` re-measure of up to 500 to 2,000 candidates (240 to 960 calls of a 10,000/day bucket); `playlistItems.list` on ~150 niche channels (3,600 of 10,000 units); optional `mostPopular` IN/US pulse (72 units). Google Trends RSS for IN/US (no key).
- **Daily/weekly (human or LLM summary):** YouTube Charts Top Songs on Shorts (IN); blog.youtube Culture & Trends; Studio Research/Trends; vidIQ trends pages; Google Trends explore with `gprop=youtube` for festival and topic lists.
- **Compliance:** API only, no scraping; purge stored API statistics after 30 days; keep velocity metrics internal (never published); an API Compliance Audit is needed only if asking for more quota.
