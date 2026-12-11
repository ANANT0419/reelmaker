# India-specific trend sources and paid trend tools (temple / religion / history Shorts & Reels)

Researched 2026-12-10. "Probed" means I hit the URL from this cloud session with curl on 2026-12-10 and report the HTTP result; anything else is from web search and is marked unverified where relevant.

## 1. Festival and temple-event calendars (machine-readable)

### Takeaway
There is no official Drik Panchang API or ICS feed; the practical route is to compute festival dates offline with a Python panchang library (or import third-party ICS files) and cross-check against government holiday lists and temple-board announcements. Temple boards publish news, not feeds; their dates mostly reach the web via secondary blogs that disagree with each other.

### Cited Findings
**Drik Panchang and panchang data**
- No official Drik Panchang API or ICS export was found; its pages are copyrighted HTML calendars (e.g. year view `drikpanchang.com/calendars/hindu/hinducalendar.html?year=YYYY`) — [Drik Panchang](https://www.drikpanchang.com/calendars/indian/indiancalendar.html?lang=en). Scraping would be against its copyright notice; do not build on it.
- Third-party ICS: mypanchang.com offers Hindu festival ICS files with import instructions — [mypanchang](https://mypanchang.com/howtouseicsfile.php); dekhopanchang.com's 2026 festival calendar offers an ICS download — [Dekho Panchang](https://dekhopanchang.com/calendar). Licence terms not checked.
- JSON panchang API (DevDarsha), documented only in a dev.to post; terms unchecked — [dev.to](https://dev.to/devdarsha-api/how-to-get-hindu-calendar-and-panchang-data-as-json-2ll3).
- Python libraries (offline, fits "free and offline" rule):
  - `kalagana`: stdlib-only, Python 3.10+, library + CLI + local REST API with `GET /festivals?year=` (rule-derived festival dates). It calls itself "official" Drik Panchang library; that claim is unverified (it computes locally, not from drikpanchang.com) — [PyPI kalagana](https://pypi.org/project/kalagana/).
  - `panchang`: daily panchang + festival dates, Rust core via maturin, wheels for Linux/macOS/Windows — [PyPI panchang](https://pypi.org/project/panchang/).
  - `kaalavidya`: Panchanga class per date/location, ships a FastAPI dashboard — [PyPI kaalavidya](https://pypi.org/project/kaalavidya/).
  - `panchanga`: pure Python, Surya Siddhanta basis (will differ from Drik/modern-ephemeris dates) — [PyPI panchanga](https://pypi.org/project/panchanga/).
  - `drik-panchanga`: Swiss Ephemeris (pyswisseph) based panchanga.py — [README](https://cocalc.com/github/webresh/drik-panchanga/blob/master/README.md); blog reports tithi transitions within ~2 min of Drik Panchang (self-reported) — [drikganit](https://7h3ram.github.io/posts/drikganit.html).
  - `mcp-server-panchangam`: Telugu panchangam .ics feeds for 22 cities — [PyPI](https://pypi.org/project/mcp-server-panchangam/1.0.0/).

**Government holiday lists**
- DoPT issued the 2027 holiday O.M. (F.No. 12/2/2023-JCA) on 16 July 2026: 17 gazetted + 32 restricted holidays for central offices in Delhi/New Delhi (employees take any two RH); offices outside Delhi have 14 compulsory + 3 optional from a list; state-capital coordination committees may draw up local RH lists — [staffnews (gazetted)](https://www.staffnews.in/2026/07/list-of-holidays-for-the-year-2027-gazetted.html); [staffnews (restricted)](https://www.staffnews.in/2026/07/list-of-restricted-holidays-for-the-year-2027.html); [gconnect](https://www.gconnect.in/top-stories/central-government-holiday-list-2027.html).
- Sources disagree on details (5 vs 6 holidays falling on weekends; whether New Year's Day is gazetted or restricted) — [People Matters](https://www.peoplematters.in/article/business/central-government-holiday-list-2027-key-dates-for-business-operations-and-employee-leave-52957); [beincareer](https://beincareer.com/central-government-holiday-list-2027/).
- The lists are PDFs (Annexure I/II), linked from staffnews and the national portal entry — [india.gov.in service](https://services.india.gov.in/service/detail/holiday-list-dopt-1). dopt.gov.in did not respond from this session (probe: connection failed).
- The 32 restricted holidays are the useful part for us: they include smaller religious observances (Jain, Sikh, Buddhist, regional) that the 17 gazetted ones miss.

**Temple boards**
- TTD (Tirumala): no event feed found; dates reach the web via blogs like hindutone.com that give conflicting dates (Salakatla Brahmotsavam 2026 listed as Sept 14–23 and Sept 15–23) — [hindutone](https://hindutone.com/tirumala/tirumala-tirupati-festival-calendar-2026/). Vaikunta Ekadasi 2026 is reported as 20 Dec, with Vaikuntha Dwara darshan expected 20–29 Dec (unconfirmed by TTD) — [hindutone Dec 2026](https://hindutone.com/tirumala/tirumala-tirupati-calendar-december-2026-vaikuntha-ekadasi/). Official site responds (probe: `ttdevasthanams.ap.gov.in` 200) but is a JS app; tirumala.org is the stated place for announcements.
- Incredible India lists TTD Navaratri Brahmotsavam as 11–20 Oct 2026 — [Incredible India](https://www.incredibleindia.gov.in/en/festivals-and-events/andhra-pradesh/sri-venkateswara-swamy-brahmotsavam-).
- Sabarimala 2026-27: opened evening 16 Nov 2026, Mandala Pooja 27 Dec 2026, reopens 30 Dec, Makaravilakku 14 Jan 2027 — [The South First](https://thesouthfirst.com/news/sabarimala-set-to-open-on-16-november-for-mandala-makaravilakku-season-tdb-introduces-free-%E2%82%B92-lakh-pilgrim-insurance/); season close ~20 Jan 2027 per calendars — [hindu-blog](https://www.hindu-blog.com/2019/04/sabarimala-ayyappa-temple-calendar-opening-closing-dates.html?m=0). `sabarimala.kerala.gov.in` did not respond from this session.
- Srirangam: no event calendar or feed found in this pass.

**Kumbh: Nashik–Trimbakeshwar Simhastha 2027**
- Flag hoisting 31 Oct 2026; Mela concludes 24 July 2028 — [Deccan Chronicle](https://deccanchronicle.com/nation/nashik-kumbh-mela-2027-to-begin-with-flag-hoisting-on-october-31-2026-1882836); [ThePrint](https://theprint.in/india/simhastha-kumbh-mela-to-begin-in-nashik-trimbakeshwar-on-oct-31-next-year/2643959).
- Amrit Snan dates announced by Maharashtra CM (June 2025): 2 Aug 2027, 31 Aug 2027, 11 Sept 2027 (Trimbakeshwar third snan reported as 12 Sept); other parva snans Rishi Panchami 5 Sept, Bhadrapada Purnima 15 Sept 2027 — [Lokmat Times](https://www.lokmattimes.com/nashik/nashik-kumbh-mela-2027-cm-devendra-fadnavis-announces-amrit-snan-dates-preparations-begin-in-full-swing-a519); [Deccan Herald](https://www.deccanherald.com/india/maharashtra/cm-fadnavis-announces-schedule-of-simhastha-kumbh-mela-3567647). Contradicted in part by [Daily Jagran](https://www.thedailyjagran.com/maharashtra/nashik-simhastha-kumbh-mela-2027-maharashtra-govt-prepares-for-grand-event-check-holy-bath-dates-and-timings-10242016), which lists 29 July 2027 as first Amrit Snan (others call 29 July the Nagar Pradakshina).

### Inferences
- Best stack: compute tithi-based festivals locally with `kalagana` or a Swiss-Ephemeris library, then reconcile with the DoPT gazetted + restricted PDFs once a year (manual, ~1 hour) and with temple-board press notes for temple-specific events (Brahmotsavams, Vaikunta Ekadasi darshan, Sabarimala season).
- Regional date variation (amanta vs purnimanta, sunrise location) means one "festival date" can be off by a day between states; pick a reference city per episode.
- Nashik Simhastha is a long runway (Oct 2026 – mid 2028) with peaks Aug–Sept 2027: plan a content series, and treat 29 July 2027 as contested.

### Gaps
- No official TTD, Travancore Devaswom Board or Srirangam ICS/RSS feed found; I could not open their sites' event pages from here.
- Did not open the DoPT PDFs themselves or any state government list (state lists vary widely; each state's GAD publishes its own PDF).
- Licences of the PyPI libraries and third-party ICS files not checked; accuracy of `kalagana` festival rules vs Drik Panchang not tested.
- Jain/Sikh/Buddhist-specific calendars (e.g. SGPC Nanakshahi calendar) not researched in this pass.

## 2. Indian short-video apps: trend visibility

### Takeaway
None of Moj, Josh, ShareChat or Instagram India publishes a public machine-readable trending list. YouTube killed its Trending page in July 2025 (replaced by category charts, incl. a Shorts songs chart). The usable public signals are corporate/agency reports and in-app tools (Instagram's trending-audio list in the Professional Dashboard).

### Cited Findings
- YouTube announced removal of the Trending page and "Trending Now" list in July 2025 (effective 21 July across platforms), replaced by YouTube Charts categories (Trending Music Videos, Weekly Top Podcast Shows, Trending Movie Trailers) — [TechCrunch](https://techcrunch.com/2025/07/10/youtube-is-getting-rid-of-its-trending-page-and-trending-now-list); [Android Authority](https://www.androidauthority.com/youtube-trending-removed-3576664). Probe: `youtube.com/feed/trending?gl=IN` returns 200 but an empty shell with no video list.
- YouTube Charts India Shorts-songs chart exists: `https://charts.youtube.com/charts/TopShortsSongs/in/daily` (probe: 200; JS-rendered page, no documented API). Also `charts.youtube.com/charts/TopSongs/in/weekly` (200).
- Instagram's in-app trending-audio leaderboard shows top 50 trending songs, refreshed every few days (not country-filterable per this source) — [Buffer](https://buffer.com/resources/instagram-trending-reels/).
- Meta India year-end recap "What kept India scrolling in 2025" — [Meta newsroom](https://about.fb.com/news/2025/12/what-kept-india-scrolling-in-2025/) (not opened; content unverified).
- ShareChat/Moj publish marketing reports, not trend feeds: an MMA deck claims 325M+ MAU and 35 min/day (self-reported) — [MMA deck PDF](https://mmaglobal.com/files/speaker_presentations/sharechat_moj_mma_-_data_unplugged_deck_final.pdf); 2024 festive report: ~50% of 25–44s base purchases on short video, 86% favour regional content — [YourStory](https://yourstory.com/2024/09/short-form-videos-drive-over-47-consumer-choices-sharechat-moj); 2026 Kantar "State of Microdrama" report: ~100M monthly viewers — [exchange4media](https://www.exchange4media.com/digital-news/sharechat-mojs-microdrama-report-signals-a-new-storytelling-opportunity-for-brands-157691.html). ShareChat's strategy has shifted toward microdramas (QuickTV, May 2025) — [Inc42](https://inc42.com/features/why-sharechat-stopped-chasing-instagram-and-bet-big-on-microdramas/).
- Weekly "trending Reels songs India" roundups exist on blogs (e.g. Flickonclick) — [Flickonclick](https://www.flickonclick.com/5-trending-instagram-reels-songs-this-week/); quality unverified.

### Inferences
- For our niche, Moj/Josh/ShareChat are not worth monitoring programmatically; the regional-language insight (86% prefer regional content) argues for Hindi/Tamil/Telugu caption variants later.
- YouTube Data API `videos.list?chart=mostPopular&regionCode=IN` is the likely remaining machine-readable YouTube signal (not tested here; needs an API key).

### Gaps
- Josh (VerSe) trend pages/reports: not found.
- Whether YouTube Data API `mostPopular` still returns India results after the Trending page removal: not verified.
- No India-filtered public source for Instagram trending audio found.

## 3. Music charts for trending songs

### Takeaway
Apple Music India most-played via Apple's RSS generator is the cleanest free, keyless JSON source (verified live today). Spotify's public chart endpoint only serves global charts; India charts now need a Spotify login. JioSaavn has an undocumented JSON trending call that works. Billboard India Songs pages now 404.

### Cited Findings
- **Apple Music India (works, keyless JSON):** `https://rss.marketingtools.apple.com/api/v2/in/music/most-played/10/songs.json` — probe 200, feed `updated` = Thu, 10 Dec 2026 05:33 UTC; top entries Karan Aujla "Ashke", Cheema Y & Gur Sidhu tracks, a Tamil film song. Apple's generator lives at rss.marketingtools.apple.com — [Victor Wynne](https://victorwynne.com/apple-rss-generator/); [Apple docs](https://developer.apple.com/documentation/applemusicfeed.md). (Task brief's `rss.applemarketingtools.com` is the older hostname; the probed one is `rss.marketingtools.apple.com`.)
- **Spotify Charts India:** public JSON `https://charts-spotify-com-service.spotify.com/public/v0/charts` (probe 200) returns only REGIONAL_GLOBAL_WEEKLY, ALBUM_GLOBAL_WEEKLY, ARTIST_GLOBAL_WEEKLY (latest 2026-12-03). The India chart via `/auth/v0/charts/regional-in-weekly/latest` returns 401 (login token needed); `/public/v0/charts/regional-in-weekly/latest` 404. So India charts require a Spotify login (free account works in browser). Third-party mirror: [Soundcharts Spotify India](https://www.soundcharts.com/en/charts/spotify/india). Spotify also runs weekly city charts for 16 Indian cities (older announcement) — [Spotify newsroom India](https://newsroom.spotify.com/tag/india/).
- **JioSaavn:** undocumented web API `https://www.jiosaavn.com/api.php?__call=content.getTrending&api_version=4&_format=json&_marker=0&ctx=web6dot0&entity_type=song&entity_language=hindi` returned JSON with play counts (probe 200). Undocumented; may break; check ToS. Trending playlist page also loads (200).
- **Gaana:** `gaana.com/charts` reachable (301 to non-www); no API checked.
- **YouTube Music charts India:** `charts.youtube.com/charts/TopSongs/in/weekly` and `TopShortsSongs/in/daily` (both 200; JS-rendered). The Shorts songs chart is the most direct proxy for "songs used in short video".
- **Billboard India:** Billboard announced Billboard India (Nov 2025) and ran a weekly "India Songs" top-25 chart (Luminate data) at `billboard.com/charts/india-songs-hotw/` — [Billboard chart page, 2025-07-12](https://www.billboard.com/charts/india-songs-hotw/2025-07-12/). Probe today: the base URL and dated pages for 2026-06-20, 2026-11-28, 2026-12-05 all return 404; billboardindia.com did not respond. Status unclear (moved or discontinued).
- Third-party aggregator for Apple India top 100: [ChartStats](https://chartstats.com/IN/songs).

### Inferences
- Note the charts skew to Punjabi/film pop; devotional tracks rarely chart except around festivals. For our channel, music trends matter mainly for picking (licensed, in-app) background audio on Instagram, not for topics. Our pipeline uses its own audio, so this is lower priority.
- Daily cron: pull Apple IN JSON + JioSaavn trending (Hindi, plus Tamil/Telugu via `entity_language`) and diff against yesterday.

### Gaps
- Whether Spotify's India chart CSV download still works for a logged-in free account: not tested.
- Billboard India chart's current location: not found.
- No India devotional-specific chart found.

## 4. Indian news trending

### Takeaway
Google Trends Daily Search Trends RSS for India works keylessly and is multilingual (Malayalam, Telugu, Kannada, Tamil terms appear). Inshorts has an undocumented JSON endpoint that works. Times of India and Dailyhunt endpoints were not checked.

### Cited Findings
- **Google Trends IN RSS:** `https://trends.google.com/trending/rss?geo=IN` — probe 200, 10 items, each with `<ht:approx_traffic>` (e.g. "200+") and news links. Sample titles on 2026-12-10: "oyo ipo", "കോടി", "విజయవాడ", "ಬಿಗ್ ಬಾಸ್ - ಸೀಸನ್ 13", "சொத்து". Sub-national: add `geo=IN-KA` style codes (not tested).
- **Inshorts:** `https://inshorts.com/api/en/news?category=top_stories&max_limit=10&include_card_data=true` — probe 200, JSON with headlines (undocumented, ToS unchecked).
- **Wikipedia pageviews (bonus, official API):** `https://wikimedia.org/api/rest_v1/metrics/pageviews/top/hi.wikipedia/all-access/YYYY/MM/DD` — probe 200; on 2026-12-08 "हनुमान_चालीसा" was #3 on Hindi Wikipedia. Same for ta/te/kn/mr/bn wikis. Good free signal for religion/history interest.

### Inferences
- Google Trends RSS is too noisy (cricket, IPOs, TV) to drive topics alone; filter by a religion/temple/history keyword list and by regional scripts.
- Wikipedia top-pageviews on Indic wikis plus per-article pageview time series (same API) is the best free "what's rising" signal for our niche, and it is licence-clean.

### Gaps
- Times of India trending, Dailyhunt: no public endpoint researched (time budget).

## 5. Indian government sources

### Takeaway
PIB has working RSS feeds (all ministries mixed; no per-ministry feed found); Ministry of Culture/Tourism and ASI publish HTML press-release lists only.

### Cited Findings
- PIB RSS index — [PIB ViewRss](https://www.pib.gov.in/ViewRss.aspx). English press releases: `https://www.pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3&reg=3` (probe 200, English items). Without `reg=` it 302-redirects to the Hindi feed (`Lang=2 ... reg=48`). Items carry title + link only (no ministry tag), so filter by keywords or follow the link.
- Ministry-wise HTML listing: `pib.gov.in/newsite/pmreleases.aspx?mincode=36` (Tourism) — [PIB](https://pib.gov.in/newsite/pmreleases.aspx?mincode=36). Ministry press pages: [tourism.gov.in](https://www.tourism.gov.in/index.php/press-release), [indiaculture.gov.in](https://www.indiaculture.gov.in/press-release?page=42).
- ASI: `asi.nic.in` responds (probe 200, heavy HTML); no RSS found.
- Incredible India: `incredibleindia.gov.in/en/festivals-and-events` (probe 200, HTML; `/en/events` is 404). Has per-festival pages with dates, e.g. TTD Brahmotsavam — [Incredible India](https://www.incredibleindia.gov.in/en/festivals-and-events/andhra-pradesh/sri-venkateswara-swamy-brahmotsavam-).

### Inferences
- PIB English RSS + keyword filter (temple, ASI, heritage, excavation, Kumbh, UNESCO, Culture, Tourism) is a cheap daily scrape for "news hooks" (new excavations, UNESCO nominations, festival announcements).

### Gaps
- No ASI feed; did not test the PIB `Regid` values for other regional offices.

## 6. Paid trend tools (brief)

### Takeaway
None is India-specific or religion-aware; for a free-first pipeline they are optional. vidIQ is the cheapest YouTube-native option; Exploding Topics is mostly English/US and pricey.

### Cited Findings
- Exploding Topics (Semrush-owned): ~$39 / $99 / $249 per month, 7-day trial; $39 Entrepreneur tier billed annually with 100 tracked trends; API only on higher tiers — [trendsmcp comparison](https://trendsmcp.ai/trends-api-pricing-comparison); [Exploding Topics pro vs free](https://explodingtopics.com/blog/exploding-topics-pro-vs-free).
- vidIQ (official pages): Boost $19/mo or $199/yr; MAX $49/mo or $468/yr (US list prices; local pricing may vary) — [vidIQ plans](https://vidiq.com/plans). Third-party pages quote ~$39 Boost (likely outdated).
- Glimpse, TubeBuddy, Trendpop, Brandwatch, Talkwalker, Social Blade: no 2025–2026 pricing found in this pass.

### Inferences
- From general knowledge (unverified this pass): Social Blade has a free tier useful for tracking competitor channel growth; Brandwatch/Talkwalker are enterprise-priced (thousands per month) and out of scope.

### Gaps
- Glimpse, TubeBuddy, Trendpop, Social Blade current pricing and India coverage unverified.
- India marketing press (afaqs, Social Samosa) 2026 coverage of trend tools not found.
