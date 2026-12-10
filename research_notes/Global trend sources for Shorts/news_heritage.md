# News and heritage/archaeology feeds for a breaking-story radar

Method: on 2026-12-10 I fetched each URL once from the cloud session (honest client, user agents `Mozilla/5.0 ... feedcheck` / `reelmaker-feedcheck/0.1`), and checked the HTTP status, item count and newest `pubDate`. "Verified" below means it returned a live feed on that date. I did not try to get around blocked sites with spoofed browser headers. Those sites are listed as blocked to bots and unverified.

## GDELT DOC 2.0 API (and GEO/TV)

### Takeaway
GDELT DOC 2.0 is the only free, keyless, global feed that returns both article lists and per-15-minute volume timelines, so it works for spike detection. It throttles hard, though. In testing, 4 of 6 calls failed: two HTTP 429, one empty body and one dropped tunnel. The radar needs to run a few queries, spaced well apart and retried, not many.

### Cited Findings
- Endpoint `api.gdeltproject.org/api/v2/doc/doc`. Modes: `artlist` (article list), `timelinevol` (volume as % of all monitored coverage), `timelinevolraw` (raw counts plus a `norm` total), `timelinetone`, `timelinesourcecountry` — [GDELT DOC 2.0 launch post](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/)
- Query operators: `"exact phrase"`, `(a OR b)` (no nesting), `-` exclusion, `domain:` / `domainis:`, `sourcecountry:` (multi-word names without spaces), `sourcelang:`, `theme:`, `tone<`, `near20:"a b"`, `repeat3:"word"` — [GDELT launch post](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/)
- `timespan` defaults to 3 months, with a 15-minute minimum (units min/h/d/w/m), or `STARTDATETIME`/`ENDDATETIME` within the last 3 months. Timelines shorter than 72 h use 15-minute steps. Formats are json, csv, rss and jsonfeed, with rss and jsonfeed for artlist only — [GDELT launch post](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/)
- Tested 2026-12-10: `query=archaeologists&mode=timelinevolraw&format=csv&timespan=3d` returned rows such as `2026-12-08 17:15:00, Article Count 5, Total Monitored Articles 3965`. So it is live and gives raw counts with a denominator per 15-minute bin — tested (this session)
- Tested: a 429 body read "Please limit requests to one every 5 seconds ... All high-traffic users should switch to our ngrams dataset". This is the live server's own wording, and it states the rate limit. Third-party wrappers likewise pace at about 5–6 s — [GDELT rate-limiting post](https://blog.gdeltproject.org/?p=15416); [py-gdelt docs](https://rbozydar.github.io/py-gdelt/user-guide/rest-apis)
- Reports say throttling is unpredictable: a request that fails often succeeds seconds later, and one client example waits 60 s before retrying — [search summary of py-gdelt / Apify actors](https://rbozydar.github.io/py-gdelt/user-guide/rest-apis)
- GDELT points heavy users to the Web NGrams 3.0 dataset instead of the DOC API — [GDELT blog](https://blog.gdeltproject.org/?p=15416)

### Inferences
- For spike detection, use `timelinevolraw` per keyword group, compute `count/total` per 15-minute bin, and flag a bin when it is above k×(rolling 7-day median), or z > 3 with a minimum of about 5 articles. `timelinevol` already normalises. Then pull `artlist` only for the groups that spiked. Combine terms into one OR query, e.g. `(archaeologists OR excavation OR inscription) sourcelang:english`, plus one India query with `sourcecountry:india`. That keeps an hourly run to about 4–6 calls, spaced at least 6 s apart with backoff.
- `sourcecountry:IN` vs `sourcecountry:india`: the launch docs use full country names, so `india` is safer. My IN-filtered artlist tests failed through throttling, so neither form was confirmed.
- GDELT only tells you volume and links. Every claim still has to come from the linked primary article.

### Gaps
- No official current written rate limit or terms page was fetched. The "one every 5 seconds" figure comes only from the live 429 message.
- GEO 2.0 and TV 2.0 were not tested. The TV API historically covered US channels, so it has little India value (unverified).
- I don't know whether GDELT's ingestion had outages in 2025–2026. I found no source on that.

## Google News RSS search feeds

### Takeaway
They still work in Dec 2026 and are the best free near-real-time India signal. However, Google's terms restrict robots and non-personal use, so treat them as a grey-area discovery signal. Always cite the original publisher, never Google News.

### Cited Findings
- Tested 2026-12-10: `news.google.com/rss/search?q=archaeologists&hl=en-IN&gl=IN&ceid=IN:en` returned HTTP 200 with 100 items (newest 8 Dec 2026). `q=temple+excavation+when:1d` returned 6 items from the last 24 h, including "Thousand-Year-Old Chola-Era Inscription And Pallava Sculptures Unearthed In Tamil Nadu's Villupuram – ETV Bharat". So the `when:1d` operator works — tested (this session)
- The Google News terms (an older version) bar using "any robot, spider ... to monitor or copy content" and limit use to personal, non-commercial — [Google News Terms](https://www.google.com/intl/en_us/terms_google_news.html)
- Google has sent a cease-and-desist letter over scripts that turned Google News results into RSS — [InternetNews](https://internetnews.com/small-business/google-moves-to-block-rss-scraping)
- Unofficial wrappers mention using proxies to avoid IP blocking in production, which suggests throttling exists. No published limit was found — [google-news-rss npm](https://www.npmjs.com/package/google-news-rss)

### Inferences
- Fetch a few feeds hourly with an honest UA, not hundreds, and use them only to discover links. Item links are Google redirect URLs, so resolve them to the publisher.
- Spike signal: the count of `when:1h` / `when:1d` items per query compared with a baseline.

### Gaps
- No current (2026) official ToS specific to the RSS feeds was found, and no published rate limit.

## Archaeology/heritage RSS feeds

### Takeaway
Verified live feeds: Archaeology Magazine, Live Science, ScienceDaily archaeology, Smithsonian (history/latest), The Hindu, Indian Express, Times of India, UNESCO WHC news and PIB. Arkeonews, HeritageDaily, Live History India and Phys.org served HTML or 429 to a bot, and EurekAlert and Archaeology News Network feed URLs 404. Ancient Origins is live but stale and unreliable.

### Cited Findings (all tested 2026-12-10 unless marked)

| Source | Feed URL | Result | Newest item | Reliability / India coverage |
|---|---|---|---|---|
| Archaeology Magazine (AIA) | `https://archaeology.org/feed/` | 200, 10 items | 9 Dec 2026 | High (Archaeological Institute of America). Global; occasional India |
| Live Science archaeology | `https://www.livescience.com/feeds/tag/archaeology` | 200, 50 items | 7 Dec 2026 | Good popular-science, links to papers. Global |
| Live Science all | `https://www.livescience.com/feeds.xml` | 200, 50 items | 10 Dec 2026 | Same |
| ScienceDaily archaeology | `https://www.sciencedaily.com/rss/fossils_ruins/archaeology.xml` | 200, 60 items | 9 Dec 2026 | Reposts university press releases; good for traceable primary sources |
| Smithsonian archaeology | `https://www.smithsonianmag.com/rss/archaeology/` | 200 but **0 items** | n/a | Feed shell is empty, so use the next two |
| Smithsonian history / latest | `.../rss/history/`, `.../rss/latest_articles/` | 200, 21 / 10 items | 7 / 9 Dec 2026 | High; filter by keyword |
| Ancient Origins | `https://www.ancient-origins.net/rss.xml` | 200, 10 items | **7 Aug 2026 (stale)** | Low: fringe/sensational. Use only as a lead, never as a source |
| The Hindu history & culture | `https://www.thehindu.com/society/history-and-culture/feeder/default.rss` | 200, 60 items | 10 Dec 2026 | High; strong South India temples/inscriptions. Mixes in culture/lifestyle, so keyword-filter |
| The Hindu national | `https://www.thehindu.com/news/national/feeder/default.rss` | 200, 60 items | live | High |
| Indian Express art & culture | `https://indianexpress.com/section/lifestyle/art-and-culture/feed/` | 200, 200 items | 3 Dec 2026 | Good; slower cadence |
| Indian Express India | `https://indianexpress.com/section/india/feed/` | 200, 200 items | 10 Dec 2026 | Good; filter for ASI/excavation/temple |
| Times of India (feed id -2128936835) | `https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms` | 200, 20 items | 10 Dec 2026 | Medium: fast but headline-y; cross-check |
| UNESCO World Heritage news | `https://whc.unesco.org/en/news/rss/` | 200, 10 items | 8 Dec 2026 | Authoritative; low cadence (a few per week) |
| PIB (Press Information Bureau) | `https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3` | 200 after redirect, 20 items, **but redirected to `Lang=2` (Hindi) `reg=48`** | live | Official govt (Ministry of Culture, ASI releases appear here). Need to pin English: request `www.pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3` and check it doesn't redirect, or filter by ministry |
| Arkeonews | `https://arkeonews.net/feed/` (and `?feed=rss2`) | 200 but HTML homepage, not XML | n/a | Blocks bots (likely Cloudflare/caching). Medium reliability: aggregator, Turkey/Europe-heavy. Unverified |
| HeritageDaily | `https://www.heritagedaily.com/feed` (and FeedBurner) | 200 HTML / FeedBurner 0 items | n/a | Blocked to bots. Medium (press-release rewrites). Unverified |
| Live History India | `/feed`, `/rss` | 200 HTML (Next.js site, no feed found) | n/a | Good India-history storytelling, no RSS. Unverified |
| Phys.org archaeology | `https://phys.org/rss-feed/earth-news/archaeology-fossils/` | **429** (twice) | n/a | High (university releases), but rate-limits bots. Unverified today |
| EurekAlert | `https://www.eurekalert.org/rss/archaeology.xml`, `/rss.xml` | **404** | n/a | Old feed paths gone; new path unknown |
| Archaeology News Network | blogspot `/feeds/posts/default` | **404**; `.org/feed` no connection | n/a | Looks moved or defunct. Unverified |
| Guardian archaeology RSS | `https://www.theguardian.com/science/archaeology/rss` | **403** from here | n/a | High; use the Guardian API instead (below) |

### Inferences
- The minimum reliable core set: Archaeology Magazine, Live Science tag, ScienceDaily archaeology, The Hindu history & culture plus national, Indian Express India, UNESCO WHC and PIB (English, fixed), with Google News queries covering the India gaps (ETV Bharat, New Indian Express, Deccan Herald).
- The radar should log HTTP status per feed and alert when a feed goes stale (newest item older than N days), as Ancient Origins and Smithsonian archaeology already have.
- Source tiers for narration: primary (paper or press release, PIB/ASI, UNESCO) > Archaeology Magazine, The Hindu, Smithsonian > Live Science, Indian Express > TOI, Arkeonews, HeritageDaily (cross-check) > Ancient Origins (lead only).

### Gaps
- Arkeonews, HeritageDaily, Live History India and Phys.org were not verified because they block automated clients. Ask the owner whether to test from his laptop or skip them.
- I found no dedicated ASI press-release RSS. PIB is the route.
- No new EurekAlert archaeology feed URL was found.
- Cadence figures are a single snapshot, not measured over days.

## News APIs with free tiers

### Takeaway
Nearly every free tier forbids production or commercial use, or delays articles by 12–24 h, which kills "breaking" detection. The Guardian (5,000 calls a day, non-commercial) and NYT (500 a day, non-commercial) are the only useful free keys. A channel that may be monetised is commercial use.

### Cited Findings
- **NewsAPI.org** Developer plan: $0, 100 requests a day, articles delayed 24 h, 1 month of search, and it "cannot be used in a staging or production environment". Business costs $449/mo — [NewsAPI pricing](https://newsapi.org/pricing)
- **GNews** free: 100 requests a day, 10 articles per request, 12 h delay, non-commercial only. Essential costs €49.99/mo (commercial, real-time, 1,000 requests a day) — [GNews pricing](https://gnews.io/pricing)
- **NewsData.io** free: 200 credits a day, "data delayed by 12 hours", described as "for testing & personal projects". Commercial terms are not stated on the pricing page — [NewsData pricing](https://newsdata.io/pricing)
- **Mediastack** free: 100 calls a month, delayed data, non-commercial (the pricing page says so; the signup page conflicts) — [Mediastack pricing](https://mediastack.com/pricing)
- **Currents API**: sources conflict on 250 or 1,000 requests a day and on commercial use, so it is unresolved — [apiscout](https://apiscout.dev/blog/best-news-apis-developers-2026); [Currents' own comparison (vendor claim)](https://currentsapi.services/de/compare/pricing)
- **Guardian Open Platform**: 5,000 requests per key per day, about 12 calls/s, content for personal non-commercial use, and images/video need a commercial deal — [guardianapi CRAN docs](https://search.r-project.org/CRAN/refmans/guardianapi/html/guardianapi.html); one forum post cites 500/day, which conflicts — [guardian-api-talk](https://groups.google.com/g/guardian-api-talk/c/tp0VfMcamcY)
- **NYT APIs**: 500 requests a day and 5 a minute per key (sleep 12 s), non-commercial. These are third-party summaries of the NYT FAQ — [Jentic](https://jentic.com/apis/nytimes.com/article-search); older figures (4,000/day) are in the [Berkeley D-Lab guide](https://dlab.berkeley.edu/news/getting-started-nyt-api)

### Inferences
- For a possibly monetised channel, use RSS plus GDELT as the free backbone. Use the Guardian API for archaeology/religion tags (`section=science`, tag `science/archaeology`) only if the owner accepts the non-commercial clause, or ask the Guardian. Paid options start at about €50/mo (GNews).

### Gaps
- The Guardian and NYT official terms pages were not fetched (the Guardian site was unreachable via the fetch tool). Numbers come from secondary sources.
- The NewsData.io and Currents commercial terms are unverified.

## Event Registry and others (brief)

### Takeaway
No current information was found on Event Registry's (newsapi.ai) free plan. It needs a direct check.

### Cited Findings
- None. The search returned no Event Registry/newsapi.ai pricing data.

### Inferences
- Event Registry historically offered event clustering, which is useful for "is this story breaking". It is probably paid for real use (unverified).

### Gaps
- Event Registry free tier, limits and terms: unknown. Check newsapi.ai/plans.
