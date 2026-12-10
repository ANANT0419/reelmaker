# Trend signals from social platforms other than YouTube and Instagram (status as of 2026-12-10)

Scope: free, legal, machine-readable trend data for a faceless Shorts/Reels radar (temples, religion, history, archaeology; India + global English audience).

Method note: besides web research, I ran live, anonymous HTTP checks from this cloud session on 2026-12-10 (marked **[live test]**). A cloud datacenter IP may be treated differently from a home IP. I did not call TikTok Creative Center's internal JSON endpoint: the session's safety check blocked it, and its terms are unclear.

## Reddit: Data API terms, limits, access and useful subreddits

### Takeaway
Reddit is still the richest free text signal for our niche, but since 11 Nov 2025 every new API client needs manual approval under the Responsible Builder Policy. Approved OAuth clients get about 100 queries per minute. Anonymous `.json` access is blocked from a cloud IP **[live test]**. Third-party blogs say new public-access requests close in late 2026 and public access ends in March 2027. I could not confirm either date from a Reddit source. Apply now if we want Reddit at all.

### Cited Findings
- Free limit: "100 queries per minute per OAuth client id", averaged over a 10-minute window so short bursts are allowed. This comes from the Reddit Data API Wiki, quoted by third parties; the wiki itself returned HTTP 403 to my fetch. — [data365](https://data365.co/blog/reddit-api-limits); [apiserpent](https://apiserpent.com/blog/free-reddit-api)
- There is no longer a "10 QPM without OAuth" tier; that figure dates from the 2023 rules. The current wiki reportedly says traffic without OAuth or login is blocked. — [apiserpent](https://apiserpent.com/blog/free-reddit-api); [Activepieces](https://www.activepieces.com/blog/reddit-api-access-in-2026-how-to-get-started)
- Responsible Builder Policy, 11 Nov 2025: "You must request access and get explicit approval before accessing any Reddit data through our API". Self-service access is closed. The target is a 7-day turnaround on most tickets, and existing compliant access is unaffected. Some requests were rejected as non-compliant or lacking detail, and some rejections were reversed after escalation. Developers worry that requests get "blackholed". — [Responsible Builder Policy (mirror of support.reddithelp.com/hc/articles/42728983564564)](https://kapook.pages.dev/bl-https://support.reddithelp.com/hc/articles/42728983564564); [r/redditdev announcement thread (mirror)](https://r.datuan.dev/r/redditdev/s/gquSJqMgrM)
- The policy steers app builders to Devvit, Reddit's own Developer Platform. — [Responsible Builder Policy (mirror)](https://kapook.pages.dev/bl-https://support.reddithelp.com/hc/articles/42728983564564)
- Commercial use needs a contract with Reddit. **Unverified:** third-party blogs say new public-access requests close on 31 Oct 2026 and public access ends in March 2027, and that existing approved credentials keep their limits for now. — [data365 pricing](https://data365.co/blog/reddit-api-pricing); [xpoz (updated Oct 2026)](https://www.xpoz.ai/blog/guides/reddit-api-pricing-tiers-and-alternatives/)
- **[live test]** `https://www.reddit.com/r/hinduism/rising.json` returned HTTP 403 (HTML block page). `old.reddit.com/r/archaeology/hot.json` returned a 302 redirect. `www.reddit.com/r/hinduism/new/.rss` returned HTTP 404 with an Atom shell, and its headers showed `x-ratelimit-remaining: 0.0`. Unauthenticated access is not usable from this cloud environment.
- Reddit's API exposes `/r/{sub}/rising`, `/hot`, `/new` and `/top?t=day|week`. Each post carries `score`, `upvote_ratio`, `num_comments` and `created_utc`, so velocity can be computed as (score + comments) / age. This is general API knowledge, not re-verified in 2026 docs.

### Inferences
- With 100 QPM, polling six subreddits (r/india, r/hinduism, r/archaeology, r/history, r/AskHistorians, r/indianhistory) across rising, hot and top-day every 30 minutes costs about 18 requests per run, far below the cap. The limit is not the obstacle; approval is.
- A rising-post score could be: posts in `/rising`, or posts under 6 hours old whose (score + 2 × comments) / hours is in the subreddit's top decile over 30 days. In r/AskHistorians, a top answered question is a strong "people want to know this" signal. r/archaeology posts often link news of new finds, so they work as a discovery feed.
- If approval is denied or public access ends in 2027, the legal fallback is manual review, or Devvit (an app that runs inside Reddit), which does not suit an external radar.

### Gaps
- I could not read the Reddit Data API Wiki or redditinc.com directly; both returned 403 or could not be fetched. The 100 QPM figure and the 2026-2027 closure dates rest on secondary sources.
- I could not confirm whether a personal, non-commercial trend radar for a monetised channel counts as "commercial" under Reddit's terms. Ask Reddit in the access request.

## X/Twitter: trends API access and pricing in 2026

### Takeaway
X has no meaningful free tier in 2026. Its official docs describe pay-per-use credits only. Trends cost $0.010 per request, Post reads $0.005 each, and the monthly cap is 3M Post reads. A small trends poll is cheap but not free.

### Cited Findings
- Official pricing: "pay-per-usage pricing with no subscriptions". Credits are bought in the Developer Console with no minimum spend. Post reads cost $0.005, User reads $0.010, Owned Reads $0.001. Trends are listed at $0.010 per request, and `trends.new` Activity API webhook events at $0.005 per event. "Pay-per-usage plans are capped at 3 million Post reads per monthly billing cycle." — [docs.x.com pricing](https://docs.x.com/x-api/getting-started/pricing)
- Pay-per-use became the default around 6 Feb 2026, and the free tier closed to new projects. Legacy free users reportedly got a one-time $10 voucher (another source says $0). Free scaled access remains only for case-by-case "for-good public utility apps". — [Gigazine](https://www.gigazine.net/gsc_news/en/20260209-x-api-pay-per-use/); [roboin](https://roboin.io/article/en/2026/02/08/x-transitions-api-to-pay-per-use-model-ending-free-plan/); [Open Terms Archive](https://opentermsarchive.org/en/memos/x-replaces-its-dollar200-entry-level-api-plan-with-a-pay-per-use-model/)
- Conflict: some third-party sources give a 2M-read monthly cap; the official page says 3M. — [opentweet](https://opentweet.io/answers/is-the-x-api-free-in-2026) vs [docs.x.com](https://docs.x.com/x-api/getting-started/pricing)
- The pay-per-use model was first piloted in Oct 2025. — [TechCrunch](https://techcrunch.com/2025/10/21/x-is-testing-a-pay-per-use-pricing-model-for-its-api)

### Inferences
- Polling trends for India (WOEID 23424848) plus US, UK and worldwide once an hour is about 2,900 requests a month, roughly $29 a month. Four times a day is about $5 a month. X trends are dominated by politics, cricket and film, so their value for temples and history is low except on festival days.

### Gaps
- The official page lists "Trends" without saying whether trends-by-WOEID and personalised trends are both available on pay-per-use. I did not verify country (WOEID) coverage for India in 2026.

## Bluesky: Jetstream/firehose, searchPosts, trending topics

### Takeaway
This is the best free, no-auth trend feed found. `app.bsky.unspecced.getTrendingTopics` and `getTrends` work anonymously on `public.api.bsky.app` **[live test]**, and `getTrends` returns post counts, start time, status and category. Anonymous `searchPosts` returns 403, so search needs a free account (app password). The audience is US/EU-skewed and politics-heavy, so it is weak for India.

### Cited Findings
- **[live test]** `GET https://public.api.bsky.app/xrpc/app.bsky.unspecced.getTrendingTopics?limit=5` returned HTTP 200 with `topics[]` (topic, displayName, description, link to a feed).
- **[live test]** `GET .../app.bsky.unspecced.getTrends?limit=3` returned HTTP 200 with `trends[]` containing `displayName`, `description`, `startedAt`, `postCount` (e.g. 1262), `status` (e.g. "cooling") and `category` (e.g. "politics").
- **[live test]** `GET https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts?q=temple` returned HTTP 403.
- The official docs say public endpoints that need no auth can be called against `https://public.api.bsky.app`, and they list searchPosts there. Developers report 403 in practice, and one guide says search now needs auth via an app password. — [docs.bsky.app searchPosts](https://docs.bsky.app/docs/api/app-bsky-feed-search-posts); [bsky-docs issue #332](https://github.com/bluesky-social/bsky-docs/issues/332); [DEV guide](https://dev.to/0012303/how-to-scrape-bluesky-with-the-at-protocol-free-no-api-key-2pb8)
- `getTrendingTopics` declares optional auth and depends on a separate topics service; it returns an error if that service is unavailable. It is "unspecced", meaning it can change without notice. — [@atproto/bsky source](https://cdn.jsdelivr.net/npm/@atproto/bsky@0.0.234/src/api/app/bsky/unspecced/getTrendingTopics.ts)
- Bluesky launched Trending Topics in search in Dec 2024. — [Engadget](https://www.engadget.com/social-media/bluesky-launches-a-trending-topics-feature-in-search-140049208.html)

### Inferences
- For our niche, a keyword watch beats the global trend list. Options: (a) authenticated `searchPosts` with a free account and app password for terms like "temple", "archaeologists", "excavation", "Harappa", with `sort=top`; or (b) Jetstream, the public JSON firehose (wss://jetstream*.bsky.network), filtered locally by keyword. Jetstream is free and needs no auth, from general AT Protocol knowledge that I did not re-verify this session. A CPU-only GitHub Actions run can sample Jetstream for a few minutes per run.

### Gaps
- I did not verify current Bluesky rate limits for AppView or authenticated search (historically about 3,000 requests per 5 minutes per IP on the PDS).
- I found no data on how many Indian users Bluesky has.

## Mastodon: /api/v1/trends on large instances

### Takeaway
Free, no auth, and working **[live test]**: `/api/v1/trends/tags`, `/statuses` and `/links` on mastodon.social, limited to 300 requests per 5 minutes. Tags include 7-day daily `uses` and `accounts` history, which is good for velocity. The audience is small and tech/EU-skewed, so the signal for our niche is weak. Treat it as a low-priority secondary source; following hashtags such as #archaeology or #history is more useful than the global trend list.

### Cited Findings
- Endpoints: `GET /api/v1/trends/tags` (limit default 10, max 20), `/trends/statuses` (default 20, max 40) and `/trends/links` (default 10, max 20). All are public with no OAuth and support `offset`. Tags and links carry a `history[]` of daily `{day, uses, accounts}`. Results are ordered by an internal trending score that is recalculated periodically. — [docs.joinmastodon.org trends](https://docs.joinmastodon.org/methods/trends/)
- **[live test]** mastodon.social returned 200 for tags, links and statuses, with headers `x-ratelimit-limit: 300`, `x-ratelimit-remaining: 299` and a reset at the next 5-minute boundary.
- `GET /api/v1/timelines/tag/{hashtag}` (public hashtag timeline) is part of the same public API (general Mastodon API knowledge; my live call to it was blocked together with other URLs, so it is untested here).

### Inferences
- Each instance computes its own trends. To get a wider picture, query several large instances (mastodon.social, mastodon.online, mstdn.social) and merge the results.

### Gaps
- Mastodon's trend moderation (admins can require review before a tag trends) was not verified from docs this session.

## Threads API: keyword search and trends

### Takeaway
There is no trends endpoint. Public keyword and topic-tag search exists, but it needs Meta app review for the `threads_keyword_search` permission. Without review, search returns only your own posts. Once approved it is free, with 2,200 queries per user per rolling 24 hours.

### Cited Findings
- The `threads_keyword_search` permission (plus `threads_basic`) is required. If the app is not approved, results are limited to the authenticated user's own posts. "A user can send a maximum of 2,200 queries within a rolling 24-hour period." Queries that return no results don't count. Topic tags are searched with `search_mode=TAG`; `search_type=TOP|RECENT`. No trending endpoint is documented. — [Threads keyword search docs](https://developers.facebook.com/docs/threads/keyword-search)
- A Meta developer community thread reports the endpoint returning HTTP 500 errors frequently (date unclear). — [Meta community](https://developers.facebook.com/community/threads/1035498375647628/)

### Inferences
- Threads is popular in India (Instagram-linked). Approved keyword search for "temple", "mandir", "archaeology" with `search_type=TOP` would be a decent India-relevant signal. App review needs a business-verified Meta app; the owner's Instagram/Meta developer setup could be reused.

### Gaps
- I did not check whether app review for keyword search is currently granted to small or individual developers.

## Pinterest Trends

### Takeaway
trends.pinterest.com is a free public web tool. The Trends API (`/v5/trends/keywords/{region}/top/{trend_type}`) is limited to "agencies, Enterprise clients, and partner platforms", so it is effectively gated. India coverage is unconfirmed.

### Cited Findings
- The Trends API "allows agencies, Enterprise clients, and partner platforms to integrate Trends into their own systems". It requires `region` and `trend_type` (example: US, `growing`). — [Pinterest developer docs](https://developers.pinterest.com/docs/analytics-and-reports/trends/)
- A Pinterest community thread (Jan 2024) says the endpoint is "not widely available at the moment". — [community.pinterest.biz](https://community.pinterest.biz/t/list-trending-keywords-access/2617.md)
- The public Trends tool is documented in the Pinterest Business help centre. — [Pinterest help](https://help.pinterest.com/en/business/article/pinterest-trends)

### Inferences
- The Pinterest audience is aesthetics/travel/DIY. It is of some use for travel-temple visuals (for example "Hampi travel") but low priority. Use the public tool manually, monthly; don't scrape it.

### Gaps
- I could not confirm whether `IN` is a supported region in the tool or the API.

## TikTok: Creative Center and Research API

### Takeaway
Creative Center (trending hashtags, songs, creators and videos by country) is public with no login, but TikTok offers no public API for it. Third-party scrapers hit its internal page loader, and whether that is permitted is unverified. The Research API is only for non-commercial academic or non-profit researchers in the US, EEA, UK, Switzerland and Canada, so we are not eligible. TikTok is banned in India, so any signal would be US/UK/global only.

### Cited Findings
- Research API eligibility: researchers must be in an eligible region and affiliated with an eligible organisation (an academic institution in the US, EEA, UK, Canada or Switzerland, or an EU not-for-profit or independent research body). They must be independent of commercial interests and research on a non-commercial, public-interest basis. — [TikTok Research API product page](https://developers.tiktok.com/products/research-api)
- Creators, advertisers and commercial users must still meet these criteria; a developer account alone isn't enough. — [Research API FAQ](https://developers.tiktok.com/doc/research-api-faq)
- Creative Center is "publicly accessible (no login required)". Vendors say "TikTok does not offer a public API for Creative Center trends". Scrapers send anonymous requests to the same page loader the site uses. — [Apify automation-lab Creative Center scraper](https://apify.com/automation-lab/tiktok-creative-center-scraper.md); [Apify webdata_labs](https://apify.com/webdata_labs/tiktok-hashtag-trends-scraper.md)

### Inferences
- The safe route is a human glance at Creative Center (US/UK, filters for "Education" or "Travel") once a week, recorded by hand. Automated scraping is a terms-of-service risk. Paid Apify actors exist (around $2 per 1K items) but do not resolve the legality question.

### Gaps
- I found no TikTok terms text specific to Creative Center scraping. I did not confirm whether India still appears as a country filter there (it shouldn't, given the ban).

## Snapchat Trends, Quora, Telegram, Facebook/Meta Content Library

### Takeaway
None of these is a strong automated source. Snapchat Trends is a free public keyword tool with no API, and India filtering is unconfirmed. Telegram public channels can be read via the `t.me/s/<channel>` web preview without login, which is useful for watching specific Indian history or temple channels. I found nothing on a Quora API (it has no public API, from general knowledge). The Meta Content Library, which replaced CrowdTangle (shut down Aug 2024), is limited to academic or non-profit researchers, so it is closed to us.

### Cited Findings
- Snapchat Trends: launched Aug 2021, free, no account needed. It shows keyword usage from captions in public and shared Stories, not chats, and compares up to 5 keywords. — [Engadget](https://www.engadget.com/snapchat-trends-announcement-192010876.html?src=rss); [Search Engine Journal](https://www.searchenginejournal.com/snapchat-trends/416689/)
- Snapchat has more than 250M monthly active users in India (July 2025). — [Snap newsroom](https://newsroom.snap.com/india-mau-250m?lang=es-ES)
- Telegram: `t.me/s/<channel>` is a public, server-rendered HTML view of a public channel's recent posts, with no login. It supports paging and `?q=` search. Comments and reactions are not exposed. MTProto needs app registration and phone login. — [DEV](https://dev.to/perufitlife/how-to-scrape-public-telegram-channels-without-the-api-login-or-mtproto-4438); [Apify tugelbay](https://apify.com/tugelbay/telegram-posts-scraper)
- CrowdTangle shut down 14 Aug 2024. Meta Content Library requires affiliation with "a qualified academic institution or a qualified research institution". It has only "several hundred" researchers, versus tens of thousands on CrowdTangle. — [Meta get access](https://developers.facebook.com/docs/content-library-and-api/get-access); [TechCrunch](https://techcrunch.com/2024/08/15/meta-shut-down-crowdtangle-a-tool-for-tracking-disinformation-heres-how-its-replacement-compares); [Engadget](https://www.engadget.com/big-tech/meta-killed-crowdtangle-an-invaluable-research-tool-because-what-it-showed-was-inconvenient-121700584.html)

### Inferences
- Telegram is worth a light watch list: a few public Indian history, archaeology and news channels, polled daily via `t.me/s/`, with view counts if present. The read is public, but bulk scraping still carries terms-of-service risk, so keep it low-volume.
- Snapchat Trends is useful only for manual checks of Gen-Z interest in a keyword (e.g. "Diwali", "Ram Mandir").

### Gaps
- Snapchat Trends country coverage (India) and any API: not found.
- Quora: no source found in this session; no public API is assumed but unverified.
- Telegram's official terms on automated reading of t.me previews: not found.
- Meta Content Library fees for 2025-2026: not found.

## Summary ranking for the radar (inference)
1. **Bluesky** `getTrends` (no auth, free; tested) plus authenticated keyword search or Jetstream. Weak for India, but free and stable enough.
2. **Reddit** via approved OAuth (100 QPM). Best niche signal, but needs approval now and its long-term future is uncertain.
3. **Mastodon** trends and hashtag timelines (free, 300 requests per 5 min; tested). Low volume.
4. **Threads** keyword search: India-relevant, but needs Meta app review.
5. **X**: paid at about $0.01 per trends call; only if budget allows.
6. Manual only: TikTok Creative Center (US/UK), Pinterest Trends, Snapchat Trends. Out of reach: TikTok Research API, Meta Content Library.
