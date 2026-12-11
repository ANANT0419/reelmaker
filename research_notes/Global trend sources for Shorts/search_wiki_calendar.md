# Search trends, Wikipedia/Wikimedia attention, and calendar sources for a trend radar

Scope: free, legal, machine-readable sources for a faceless Shorts/Reels channel on temples, religion, history and archaeology (India + global English audience). Researched 2026-12-10. "Live probe" means the endpoint was called with curl from a cloud session on 2026-12-10 around 05:00–05:35 UTC and the result is recorded here.

## (a) Search trends: Google Trends, Bing, Yahoo, DuckDuckGo

### Takeaway
The only free, keyless, working Google source is the public "Trending now" RSS feed (`https://trends.google.com/trending/rss?geo=IN`): 10 items per country, a bucketed `approx_traffic`, and about 3 news links each. It is a breaking-news signal, not a niche keyword tool. The official Google Trends API is still an invite-only alpha. pytrends is archived and its trending endpoints are broken. Bing's search APIs were retired in Aug 2025, and I found no usable Yahoo or DuckDuckGo trend API.

### Cited Findings
**Google Trends "Trending now" RSS**
- Live probe: `GET https://trends.google.com/trending/rss?geo=IN` returned HTTP 200 (about 24 KB of XML) with no key or cookies. The channel title is "Daily Search Trends", and there were exactly **10 `<item>`s**. Each item had `<title>`, `<ht:approx_traffic>` (e.g. "200+"), `<pubDate>`, `<ht:picture>` and `<ht:picture_source>`, plus **3 `<ht:news_item>`** blocks, each with `news_item_title`, `news_item_snippet` (empty), `news_item_url`, `news_item_picture` and `news_item_source`. The 10 items' pubDates spanned only about 40 minutes (20:40–21:20 PST), so the feed shows the *latest* 10 trends, not a day's top 10. (Probe; no official schema doc found.)
- Live probe: `geo=US&hours=4` also returned 200. I did not verify whether `hours` changes the content (unverified).
- Google help: Trending now data is "refreshed on average every ten minutes". The time windows are past 4 h, 24 h (default), 48 h and 7 days. Category filters are Sports, Entertainment, Technology, Business and Finance, Politics and Health; there is **no Religion/History category**. There is an "active trends only" toggle. Search volume is "bucketed traffic … with percent growth against a predicted baseline". Export offers Sheets, CSV, clipboard and **RSS feed** — [Google Trends Help: Trending now](https://support.google.com/trends/answer/3076011?hl=en)
- The help page does not mention YouTube or News search filters for Trending now. (The Explore tool's web/image/news/shopping/YouTube property filter is a separate feature with no free API; see Gaps.) — [Google Trends Help](https://support.google.com/trends/answer/3076011?hl=en)
- Third-party docs also say 10 trends per country, `approx_traffic` is a lower-bound bucket, and there are up to 3 news links — [Apify actor](https://apify.com/automatron/google-trends-now-feed); [Apify dr_ben](https://apify.com/dr_ben/google-trending-searches)
- Live probe: the old internal JSON endpoint `trends.google.com/trends/api/dailytrends?geo=IN` returns **404**. The legacy daily/realtime trends JSON used by older scrapers is gone (probe).

**Official Google Trends API (alpha)**
- Google announced it on 24 Jul 2025 as an alpha for a limited number of developers, with access by application form. It offers a 5-year rolling window, consistently scaled data (comparable across requests), and ISO 3166-2 regions — [Search Central blog](https://developers.google.com/search/blog/2025/07/trends-api); [apply page](https://developers.google.com/search/apis/trends)
- There is no 1:1 support; feedback is reviewed in aggregate — [alpha help](https://developers.google.com/search/apis/trends/help)
- 2026 status: secondary sources (Oct 2026) still describe it as invite-only. **I could not confirm general availability on Google's own pages, so treat it as unverified.** — [apiserpent blog](https://apiserpent.com/blog/pytrends-dead-google-trends-data-2026)

**pytrends**
- The repository was archived on 17 Apr 2025. The last PyPI release is 4.9.2 (Apr 2023), which I confirmed on the PyPI JSON API on 2026-12-10. 429 throttling is undocumented and unresolved, and the old README's advice to "sleep 60 s" is anecdotal — [apiserpent](https://apiserpent.com/blog/pytrends-dead-google-trends-data-2026); [dev.to](https://dev.to/esteban_ortega/pytrends-is-dead-heres-how-to-get-google-trends-data-in-2026-1a18)
- Scrapfly's test (11 Sep 2026): Explore methods (interest_over_time etc.) still worked, but **all trending-search methods returned 404**. This is a single vendor source — [Scrapfly](https://scrapfly.io/blog/posts/google-trends-api-alternatives)
- ToS: Google's Terms forbid automated access that circumvents its systems. I found no Trends-specific permission for scraping Explore. The RSS feed is offered by Google as an export, so polling it at a modest rate is the defensible route (inference; I did not fetch the ToS text).

**Bing / Yahoo / DuckDuckGo**
- The Bing Search APIs, including Bing News Search with its trending-topics endpoint, were **retired on 11 Aug 2025**, and existing instances were decommissioned. The suggested replacement is "Grounding with Bing Search" inside Azure AI Agents, which returns LLM-mediated output, not raw trends — [Microsoft Learn](https://learn.microsoft.com/en-us/lifecycle/announcements/bing-search-api-retirement); [The Register](https://www.theregister.com/2025/05/15/bing_search_apis_retired/)
- Yahoo trending and DuckDuckGo: I found no public, documented trend API (see Gaps).

### Inferences
- Poll the IN, US and GB RSS feeds every 15–30 min, dedupe titles, and keyword-match them against a niche lexicon (temple names, deities, festivals, "ASI", "excavation", "archaeolog*", "ancient"). Expect few hits; the value is in catching spikes like an excavation news story or a temple-event stampede, plus festival days.
- `approx_traffic` buckets in India are coarse ("200+", "2000+", ...). Use the bucket only as a rough rank.
- For niche keyword interest (e.g. "Kailasa temple" over time), apply for the Trends API alpha. Until then, Wikipedia pageviews (section b) are the better free proxy.

### Gaps
- No official schema document for the RSS. Its fields are known from the probe and third-party docs.
- The effect of the `hours` parameter and any `category` parameter on the RSS was not verified.
- No free API for YouTube-search trends or Google News-search trends was found. The Explore property filter (YouTube Search / News Search) is reachable only through the UI, scrapers, or the Trends API alpha (if it exposes properties, which was not verified).
- I did not confirm Yahoo or DuckDuckGo absence from primary docs. Absence of evidence only.
- Whether the Trends API alpha opened more widely in 2026 is not confirmed.

## (b) Wikipedia / Wikimedia attention signals

### Takeaway
Wikimedia gives free, keyless JSON for daily per-article views, top-1000 per wiki, **top-per-country (IN)**, a daily "most read" list, and "On this day" (events, births, deaths, holidays, selected). Data lags about 1–2 days. Since 2026, rate limits are enforced per client: **10 req/min with no identifying User-Agent and 200 req/min with a compliant UA that includes contact info**, at most 3 concurrent requests, and Retry-After on 429 must be respected. api.wikimedia.org is being deprecated from July 2026, so use per-wiki `rest_v1` routes.

### Cited Findings
**Rate limits and User-Agent**
- Per-minute limits: unidentified (IP only) **10**; unauthenticated bot with a compliant User-Agent **200**; authenticated new users 200; established editors 2000; bot-flagged accounts and Wikimedia Cloud Services exempt. Keep **≤3 concurrent** requests and honour `Retry-After` on 429. Without it, wait ≥5 s or back off exponentially. These limits are "new in 2026 … subject to experimentation"; the page was last edited 8 Nov 2026 — [mediawiki.org Rate limits](https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits)
- The UA must include contact info (email or URL), e.g. `CoolBot/0.0 (https://example.org/coolbot/; coolbot@example.org) generic-library/0.0` — [same page](https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits)
- Live probe: back-to-back calls with a UA lacking a real URL or email got **HTTP 429** with `x-envoy-ratelimited: true` and `retry-after: 4` on the 3rd–5th request. Spacing calls 6 s apart worked. Cloud egress IPs may also be shared, so budget for this (probe).

**Pageviews (AQS, `wikimedia.org/api/rest_v1/metrics/pageviews/...`), no key**
- Per article: `/per-article/{project}/{access}/{agent}/{article}/{daily|monthly}/{YYYYMMDD}/{YYYYMMDD}`, e.g. `.../per-article/en.wikipedia/all-access/user/Kashi_Vishwanath_Temple/daily/20261201/20261210`. Use `agent=user` to drop bots. (Route verified by probe; it returned 429 at the time because of the rate limit above.)
- Top 1000 per wiki per day: `/top/en.wikipedia/all-access/2026/12/08` returned 200 (rank 4 was "Primitive_accumulation"). **`/top/.../2026/12/09` returned 404 ("not loaded yet") at 05:30 UTC on 12-10**, so latency is at least 1 day and the previous day's data lands some time after about 05:30 UTC. `hi.wikipedia` top works too: on 12-08, rank 3 was हनुमान_चालीसा and rank 4 was रामायण_(2026_फिल्म) (probe).
- **Top per country:** `/top-per-country/IN/all-access/2026/12/08` returned 200 with cache-control 4 h. It mixes projects (each row has `project`) and gives `views_ceil` (rounded, privacy-protected). On 12-08 the IN ranks were Main_Page, .xxx, Ramayana_(2026_film), Eetha, ... (probe). Route documented at [Wikimedia Analytics API](https://doc.wikimedia.org/analytics-api/) (not fetched; route verified by probe).

**Feed API**
- `GET https://en.wikipedia.org/api/rest_v1/feed/featured/{YYYY}/{MM}/{DD}` returned 200 with keys `tfa`, `mostread`, `image`, `onthisday`. `mostread` for 2026-12-09 carried date 2026-12-08Z (a 1-day lag) and included the top articles with view counts. `hi.wikipedia.org/.../feed/featured` returned only `mostread` and `image` (no On-this-day on Hindi) (probe).
- On this day: `GET https://api.wikimedia.org/feed/v1/wikipedia/en/onthisday/all/12/10` returned 200, with types `all|selected|events|births|deaths|holidays`. The per-wiki equivalent `https://en.wikipedia.org/api/rest_v1/feed/onthisday/holidays/12/10` returned 200 (e.g. "Alfred Nobel Day"). Each entry links Wikipedia pages with `wikibase_item` QIDs. Cache: s-maxage 300 (probe). Month and day must be zero-padded — [Phabricator T336761](https://phabricator.wikimedia.org/T336761)
- **Deprecation:** "July 2026: gradual deprecation of api.wikimedia.org endpoints begins". The endpoints were to work until at least June 2026 and then migrate to new routes. Prefer the `{wiki}/api/rest_v1/feed/...` path — [Wikimedia APIs Changelog](https://www.mediawiki.org/wiki/Wikimedia_APIs/Changelog); [Phabricator T336761](https://phabricator.wikimedia.org/T336761)

**Wikidata anniversaries**
- Live probe: `https://query.wikidata.org/sparql?format=json&query=...` returned 200 without a key. A count of `wdt:P31 wd:Q44539` gave 7613 (I believe Q44539 = "temple", but the label was not checked in the probe). Use SPARQL with `P571` (inception), `P580` (start time) and `P585` (point in time), filtering `MONTH()/DAY()` = today+N and `(year(now) - year) % 25 = 0` (or 50, 100, 1000) to find round anniversaries of temple consecrations, discoveries and battles. Mind the precision (`wikibase:timePrecision`), since most ancient dates are year- or century-precision only (the query approach is inference; the endpoint was verified).

**Current events portal, Wikinews**
- The `Portal:Current_events` daily pages (e.g. `Portal:Current_events/2026_December_9`) can be pulled through the action API `action=parse`. This was not probed (inference).
- en.wikinews action API probe returned 429 (rate limit). Activity and status were not established.

### Inferences
- The best niche attention signal: keep a watchlist of about 500–2000 temple, site and deity articles (en + hi) and pull daily per-article views, flagging z-score spikes versus a 30-day baseline. At a 200/min compliant limit this is about 10 min per day sequentially. Alternatively, pull the daily `top` (1000 rows) for en and hi and intersect it with the watchlist or a category set (2 calls).
- `top-per-country/IN` is the cleanest "what is India reading on Wikipedia" signal and directly fits the India audience.
- "On this day" `events` and `holidays`, combined with Wikidata round-anniversary queries, give a deterministic dated content calendar 1–4 weeks ahead.
- Run on GitHub Actions with a UA such as `reelmaker-radar/1.0 (https://github.com/<owner>/reelmaker; <email>)`, with ≤3 concurrent requests and backoff.

### Gaps
- Exact time of day that the previous day's pageviews land was not measured (only "not yet at 05:30 UTC").
- New routes replacing api.wikimedia.org feed endpoints after deprecation are not announced in sources found.
- The status of Wikinews in 2026 was not verified.
- WDQS (Wikidata Query Service) limits were not checked. Historically there is a 60 s query timeout. The 2025–26 graph split (scholarly articles) may affect some queries (unverified).

## (c) Dated calendar events: UN/UNESCO days, astronomy, Indian holidays, Hindu festival dates

### Takeaway
For astronomy, the **USNO API** (keyless JSON) gives solstices, equinoxes and eclipses directly. UN and UNESCO day lists have no API: scrape them once a year and hand-maintain a YAML (un.org blocked our probe with 403). Nager.Date has **no India**. The DoPT 2027 holiday order (17 gazetted, 32 restricted) is a PDF. Calendarific's free tier is 500 calls/month. For Hindu festival dates, a Swiss-Ephemeris panchang library (e.g. `panchang` on PyPI, MIT, with festival output) computed offline is the free route, cross-checked against the DoPT list and Drik Panchang by hand.

### Cited Findings
**Astronomy**
- Live probe: `https://aa.usno.navy.mil/api/seasons?year=2027` returned 200 JSON (apiversion 4.0.1) with perihelion, equinox and solstice times in UT (e.g. Equinox 2027-03-20 20:25, Solstice 2027-06-21 14:11).
- Live probe: `https://aa.usno.navy.mil/api/eclipses/solar/year?year=2027` returned "Annular Solar Eclipse of 6 February 2027" and "Total Solar Eclipse of 2 August 2027". No key needed. There is also `/api/eclipses/solar/date?date=...&coords=lat,lon` for local circumstances (not probed; known from USNO docs, unverified).
- NASA GSFC eclipse pages (`eclipse.gsfc.nasa.gov/SEdecade/SEdecade2021.html`) returned 200 but are HTML tables (F. Espenak). They need scraping and are better as a cross-check (probe).

**UN / UNESCO**
- `https://www.un.org/en/observances/list-days-weeks` returned **403 (CloudFront block)** to curl from the cloud session (probe). I found no JSON or ICS feed. UNESCO's list (`unesco.org/en/days`) was not probed. World Heritage Day (18 Apr) is an ICOMOS day, not a UN one (from memory, unverified).

**Indian government holidays**
- DoPT O.M. of 16 Jul 2026 lists the 2027 holidays: **17 gazetted and 32 restricted** for central offices in Delhi/New Delhi (employees choose 2 RH). Offices outside Delhi get 14 compulsory holidays plus 3 chosen by state coordination committees. Diwali (Deepavali) falls on Fri 29 Oct 2027 — [staffnews gazetted](https://www.staffnews.in/2026/07/list-of-holidays-for-the-year-2027-gazetted.html); [staffnews restricted](https://www.staffnews.in/2026/07/list-of-restricted-holidays-for-the-year-2027.html); [gconnect](https://www.gconnect.in/top-stories/central-government-holiday-list-2027.html). These are secondary sites quoting the order; the official PDF is on dopt.gov.in (not fetched). The order is published as a PDF with no API.
- Live probe: `https://date.nager.at/api/v3/PublicHolidays/2027/IN` returned **HTTP 204 (no content)**. India is not among Nager.Date's supported countries (probe).
- Calendarific: the official pricing page gives the **free plan as 500 calls/month**, with attribution required and a single language (aggregators claim 1000/month, likely outdated). It claims 230+ countries including religious holidays. Indian/Hindu festival coverage on the free tier was not verified — [Calendarific pricing](https://calendarific.com/pricing)

**Hindu festival dates (computed)**
- Drik Panchang: I found no public API (absence of evidence; not confirmed by Drik).
- `panchang` (PyPI 0.2.15, MIT): "Bhāratīya calendar infrastructure — Panchang, festivals, muhurat, and regional calendars". It uses a Rust core with Python wheels and Swiss Ephemeris with Lahiri ayanamsa. Its examples output Makar Sankranti and Maha Shivaratri (version and license checked via PyPI JSON on 2026-12-10) — [PyPI panchang](https://pypi.org/project/panchang/)
- `drik-panchanga`: Swiss Ephemeris (pyswisseph) tithi, nakshatra, yoga, karana and vaara. It is a calculator only, with no festival list — [GitHub fork](https://github.com/rahulyhg/drik-panchanga-skaligotla); [README](https://cocalc.com/github/webresh/drik-panchanga/blob/master/README.md)
- `jyotisha` (sanskrit-coders): PyPI latest is 0.1.9 (checked 2026-12-10). It is known for generating festival calendars, but I did not verify maintenance status because GitHub API access was blocked in this session.
- Others: `vedic-panchang` (MIT, Swiss Ephemeris, new), `kaalavidya` (drik and siddhantic methods), `PyJHora` (vratha finder by tithi/nakshatra) — [vedic-panchang](https://pypi.org/project/vedic-panchang/); [kaalavidya](https://pypi.org/project/kaalavidya/); [PyJHora](https://pypi.org/project/PyJHora/)
- Swiss Ephemeris is AGPL or commercial (from memory; pyswisseph is AGPL). That is fine for internal use in a private pipeline but worth noting.

### Inferences
- Build a `calendar/` YAML each December from five inputs:
  - USNO seasons and eclipses
  - a hand-kept UN/UNESCO and heritage day list
  - the DoPT gazetted and restricted list (manual entry from the PDF, about 50 rows)
  - festival dates computed with `panchang`, cross-checked against DoPT and a published almanac
  - Wikidata round anniversaries

  Lead time matters more than freshness: the radar should surface each event 10–21 days ahead so the episode can be produced.
- Regional variation (e.g. Amavasyant vs Purnimant months, Ekadashi on different days in different regions) means computed festival dates should be labelled "estimate" in the claim system unless they are matched to DoPT or a temple's own announcement.

### Gaps
- No free, official, machine-readable feed for UN or UNESCO days, and un.org blocked the probe.
- Calendarific's India and Hindu coverage on the free tier is unknown; it needs a free key to test.
- No package was validated against Drik Panchang for 2027 dates. Validation was not done.
- The official DoPT PDF was not fetched directly. Counts come from secondary sites that agree with each other.
- I did not check timeanddate.com's API (paid) or the Hindu-festival coverage of other holiday APIs (e.g. AbstractAPI, API Ninjas).
