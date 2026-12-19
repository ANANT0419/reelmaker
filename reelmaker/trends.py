"""Trend radar (trend chat, docs/16-trends.md): finds fast-rising topics our niche can own and says when
one is "very high in numbers", i.e. worth a batch of 4-5 special Shorts outside the regular schedule.

Free sources only, no logins: the calendar in research/trends.yaml, Wikimedia pageviews (per-article and
the daily top lists, incl. India), Google Trends' public RSS (India, US), news and heritage RSS feeds, public
Instagram trend roundups, and the YouTube Data API with the channel's own login (never page scraping). Writes status/trends.json. It never starts a batch: a firing topic is a proposal for the owner.

  python -m reelmaker.trends                 run every source, write status/trends.json, print a summary
  python -m reelmaker.trends --no-youtube    skip YouTube (fastest)
  python -m reelmaker.trends publish         (workflow) write status/trends.json to main via the contents
                                             API when the fired/hot topics change or it is a day old

Trigger ("very high in numbers"), per topic:
  planned  a calendar event 3-14 days away whose main article peaked >= 20,000 English-Wikipedia views/day
           around last year's date (expected demand; gives time to research and build).
  breaking two independent "hot" signals on the same topic within the run, or one "extreme" signal:
           wiki      yesterday >= 5x the article's 30-day median and >= 20,000 views (extreme: 10x, 100,000)
           wikitop   a niche article in yesterday's English-Wikipedia top 1000 with >= 50,000 views
           gtrends   Google Trends daily (IN or US) with approx traffic >= 20,000 (extreme: 100,000)
           youtube   a Short under 72 h old with >= 5,000 views/hour (Data API search + stats)
           news      3+ niche stories in 24 h from 2+ feeds (RSS)
           wikitop_in a niche article in India's Wikipedia top list with >= 10,000 views
           instagram a post under 72 h old in a watched hashtag's top posts with >= 50,000 likes, or a watched
                     profile's post with >= 5x that profile's median likes and >= 10,000 likes
           owner     a trend the owner reported (topics/requests.yaml, kind: trend): fires at once, as a proposal
  Patterns: a hashtag that shows up in the recent top posts of 3+ different watched hashtags is listed under
  `patterns` (a format or topic spreading across our niche).
Instagram (Graph API, IG_TOKEN + IG_USER_ID + IG_API=https://graph.facebook.com/...): hashtag search is capped
by Meta at 30 unique hashtags per 7 days, so research/trends.yaml keeps the list short and fixed. The API does not
expose a reel's song/audio, so trending audio comes from the owner's tips.
"""
import json
import re
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "research" / "trends.yaml"
CALENDAR = ROOT / "research" / "calendar.yaml"
OUT = ROOT / "status" / "trends.json"
UA = "reelmaker-trends/1.0 (https://github.com/anant0419/reelmaker; trend radar, a few requests a day)"

PLAN_MIN_PEAK, PLAN_DAYS = 20_000, (3, 14)
WIKI_RATIO, WIKI_MIN, WIKI_X_RATIO, WIKI_X_MIN = 5, 20_000, 10, 100_000
TOP_MIN = 50_000
GT_MIN, GT_X = 20_000, 100_000
IG_TOP_LIKES, IG_PROF_X, IG_PROF_MIN, IG_AGE_H = 50_000, 5, 10_000, 72
REQUESTS = ROOT / "topics" / "requests.yaml"
YT_VPH, YT_SUB_X, YT_AGE_H = 5_000, 3, 72
# World mode (owner, Dec 11: "trend can be for anything ... all over the world"): a big spike outside our niche
# becomes `world:<name>`. Stricter bars than niche topics, and a spike (not an evergreen page) is required.
WORLD_TOP_MIN, WORLD_TOP_IN_MIN, WORLD_GT_MIN, WORLD_SPIKE, WORLD_CHECKS = 150_000, 40_000, 100_000, 5, 6
CAL_PLAN_DAYS = (4, 8)   # calendar.yaml: start about a week before post_on (owner, Dec 11: keep ideas in store, stay current)
CAL_DECIDED = {"done", "deferred", "no", "yes"}


def get(url: str, tries: int = 4, ua: str | None = None) -> bytes | None:
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": ua or UA}), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 * (i + 1))   # Wikimedia rate-limits shared IPs now and then
        except (urllib.error.URLError, TimeoutError):
            time.sleep(3 * (i + 1))
    return None


def load_input() -> dict:
    import yaml
    return yaml.safe_load(INPUT.read_text())


def has(text: str, kw: str) -> bool:
    """Whole-word match (plural -s allowed); 'archaeolog*' matches as a prefix. So 'rama' is not 'Obama'."""
    kw = kw.lower()
    pat = r"\b" + re.escape(kw[:-1]) if kw.endswith("*") else r"\b" + re.escape(kw) + r"s?\b"
    return re.search(pat, text.lower()) is not None


def excluded(text: str, cfg: dict) -> bool:
    """Politics, communal angles, crime and tragedies are never proposed (owner rules)."""
    return any(has(text, k) for k in cfg.get("exclude_keywords", []))


def topic_of(text: str, cfg: dict, label: str | None = None) -> str | None:
    """The topic whose keyword appears in text, else 'niche:<label>' if a niche keyword does, else None.
    None for anything on the exclude list."""
    if excluded(text, cfg):
        return None
    for t in cfg["topics"]:
        if any(has(text, k) for k in t["keywords"]):
            return t["id"]
    if any(has(text, k) for k in cfg["niche_keywords"]):
        return "niche:" + (label or text)[:80]
    return None


# ---------- sources ----------
def load_calendar() -> list[dict]:
    import yaml
    try:
        return yaml.safe_load(CALENDAR.read_text()).get("entries") or []
    except (OSError, AttributeError):
        return []


def _d(v) -> date:
    return v if isinstance(v, date) else date.fromisoformat(str(v))


def calendar(cfg: dict, today: date) -> list[dict]:
    out = []
    for e in cfg.get("calendar", []):
        post = _d(e.get("post_on") or e["date"])
        left = (post - today).days
        if not 0 <= left <= 45:
            continue
        due = CAL_PLAN_DAYS[0] <= left <= CAL_PLAN_DAYS[1] and (e.get("peak_last_year") or 0) >= PLAN_MIN_PEAK
        level = "planned" if due and e.get("status", "idea") not in CAL_DECIDED else "watch"
        out.append({"source": "calendar", "topic": e["id"], "name": e["name"], "date": _d(e["date"]).isoformat(),
                    "post_on": post.isoformat(), "days_left": left, "peak_last_year": e.get("peak_last_year"),
                    "kind": e.get("kind"), "angle": e.get("angle", ""), "status": e.get("status", "idea"), "level": level})
    for e in cfg.get("events", []):
        d = e["date"] if isinstance(e["date"], date) else date.fromisoformat(str(e["date"]))
        left = (d - today).days
        if 0 <= left <= 30:
            level = "planned" if PLAN_DAYS[0] <= left <= PLAN_DAYS[1] and e.get("peak_last_year", 0) >= PLAN_MIN_PEAK else "watch"
            out.append({"source": "calendar", "topic": e["id"], "name": e["name"], "date": d.isoformat(),
                        "days_left": left, "peak_last_year": e.get("peak_last_year"), "level": level, "note": e.get("note", "")})
    return out


def wiki(cfg: dict, today: date) -> list[dict]:
    out = []
    end, start = today - timedelta(days=1), today - timedelta(days=31)
    for t in cfg["topics"]:
        for a in t.get("wiki", []):
            raw = get("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
                      f"{urllib.parse.quote(a, safe='')}/daily/{start:%Y%m%d}/{end:%Y%m%d}")
            time.sleep(0.5)
            if not raw:
                out.append({"source": "wiki", "topic": t["id"], "article": a, "level": "error"}); continue
            views = [i["views"] for i in json.loads(raw)["items"]]
            if len(views) < 8:
                continue
            y, med = views[-1], statistics.median(views[:-1]) or 1
            r = y / med
            level = ("extreme" if r >= WIKI_X_RATIO and y >= WIKI_X_MIN else
                     "hot" if r >= WIKI_RATIO and y >= WIKI_MIN else "rising" if r >= 2 else "quiet")
            out.append({"source": "wiki", "topic": t["id"], "article": a, "yesterday": y, "median30": round(med),
                        "ratio": round(r, 1), "level": level})
    return out


def spike(article: str, today: date, project: str = "en.wikipedia") -> tuple[int, float] | None:
    """(yesterday's views, ratio to the 30-day median) for one article, or None."""
    end, start = today - timedelta(days=1), today - timedelta(days=31)
    raw = get(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{project}/all-access/user/"
              f"{urllib.parse.quote(article, safe='')}/daily/{start:%Y%m%d}/{end:%Y%m%d}", tries=2)
    time.sleep(0.5)
    if not raw:
        return None
    v = [i["views"] for i in json.loads(raw)["items"]]
    if len(v) < 3:
        return (v[-1] if v else 0), 99.0   # a brand-new page is a spike by definition
    return v[-1], v[-1] / (statistics.median(v[:-1]) or 1)


def describe(article: str, project: str = "en.wikipedia") -> str:
    """Wikipedia's one-line description ("American singer-songwriter"), or ''."""
    raw = get(f"https://{project.replace('.wikipedia', '')}.wikipedia.org/api/rest_v1/page/summary/"
              f"{urllib.parse.quote(article, safe='')}", tries=2)
    try:
        return json.loads(raw).get("description", "") if raw else ""
    except ValueError:
        return ""


def recently_died(desc: str, today: date) -> bool:
    """'American musician (1945–2026)': a life span ending this year or last means a death is the news."""
    m = re.search(r"\(\s*(?:c\.\s*)?\d{3,4}\s*[–-]\s*(\d{4})\s*\)", desc)
    return bool(m) and int(m.group(1)) >= today.year - 1


def world_signals(source: str, cands: list[dict], today: date, cfg: dict | None = None) -> list[dict]:
    """Big non-niche pages that are spiking (checked one by one, at most WORLD_CHECKS). Pages whose description
    is political, military or criminal are dropped (owner rules)."""
    out = []
    bad = (cfg or {}).get("world_exclude_descriptions", []) + (cfg or {}).get("world_skip_descriptions", [])
    for a in cands[:WORLD_CHECKS]:
        sp = spike(a["article"], today, a.get("project") or "en.wikipedia")
        if sp and sp[1] >= WORLD_SPIKE:
            desc = describe(a["article"], a.get("project") or "en.wikipedia")
            if any(has(desc, k) for k in bad) or recently_died(desc, today) or re.search(r"wikimedia|ويكيميديا|विकिमीडिया|main page", desc, re.I):
                continue
            out.append({"description": desc, "source": source, "topic": "world:" + a["article"].replace("_", " ")[:80], "article": a["article"],
                        "project": a.get("project"), "rank": a.get("rank"), "views": a["views"], "ratio": round(sp[1], 1),
                        "level": "hot", "world": True})
    return out


TOP_IN_MIN = 10_000   # top-per-country/IN gives rounded views; India-only numbers are smaller


def wikitop_in(cfg: dict, today: date) -> list[dict]:
    """What India is reading on Wikipedia (all languages; yesterday or the day before)."""
    for back in (1, 2):
        d = today - timedelta(days=back)
        raw = get(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top-per-country/IN/all-access/{d:%Y/%m/%d}", tries=2)
        if raw:
            break
    else:
        return [{"source": "wikitop_in", "level": "error"}]
    out, world = [], []
    for a in json.loads(raw)["items"][0]["articles"]:
        title = a["article"].replace("_", " ")
        views = a.get("views_ceil") or a.get("views") or 0
        if ":" in title or views < TOP_IN_MIN or title in WORLD_SKIP:
            continue
        tp = topic_of(title, cfg)
        if tp:
            out.append({"source": "wikitop_in", "topic": tp, "article": a["article"], "project": a.get("project"),
                        "rank": a.get("rank"), "views": views, "day": d.isoformat(), "level": "hot"})
        elif views >= WORLD_TOP_IN_MIN and not excluded(title, cfg):
            world.append({"article": a["article"], "project": a.get("project"), "rank": a.get("rank"), "views": views})
    return out + world_signals("wikitop_in", world, today, cfg)


def wikitop(cfg: dict, today: date) -> list[dict]:
    for back in (1, 2):   # the top list for yesterday may not be ready yet
        d = today - timedelta(days=back)
        raw = get(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{d:%Y/%m/%d}", tries=2)
        if raw:
            break
    else:
        return [{"source": "wikitop", "level": "error"}]
    out, world = [], []
    for a in json.loads(raw)["items"][0]["articles"]:
        title = a["article"].replace("_", " ")
        if ":" in title or a["views"] < TOP_MIN or title in WORLD_SKIP:
            continue
        tp = topic_of(title, cfg)
        if tp:
            out.append({"source": "wikitop", "topic": tp, "article": a["article"], "rank": a["rank"],
                        "views": a["views"], "day": d.isoformat(), "level": "hot"})
        elif a["views"] >= WORLD_TOP_MIN and not excluded(title, cfg):
            world.append({"article": a["article"], "rank": a["rank"], "views": a["views"]})
    return out + world_signals("wikitop", world, today, cfg)


def traffic(s: str) -> int:
    m = re.match(r"([\d,.]+)\s*([KkMm]?)", s or "")
    if not m:
        return 0
    n = float(m.group(1).replace(",", ""))
    return int(n * {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1))


def gtrends(cfg: dict) -> list[dict]:
    out = []
    for geo in ("IN", "US"):
        raw = get(f"https://trends.google.com/trending/rss?geo={geo}", tries=2)
        if not raw:
            out.append({"source": "gtrends", "geo": geo, "level": "error"}); continue
        for it in re.findall(r"<item>(.*?)</item>", raw.decode("utf-8", "replace"), re.S):
            title = re.search(r"<title>(.*?)</title>", it, re.S).group(1)
            news = re.findall(r"<ht:news_item_title>(.*?)</ht:news_item_title>", it, re.S)
            tr = traffic((re.search(r"<ht:approx_traffic>(.*?)</ht:approx_traffic>", it) or [None, ""])[1])
            text = " ".join([title] + news)
            tp = topic_of(text, cfg, label=title)
            if tp:
                lvl = "extreme" if tr >= GT_X else "hot" if tr >= GT_MIN else "rising"
                out.append({"source": "gtrends", "geo": geo, "topic": tp, "query": title, "traffic": tr,
                            "news": news[:1], "level": lvl})
            elif excluded(text, cfg):   # kept (as `quiet`) so a wiki spike on the same name is dropped too
                out.append({"source": "gtrends", "geo": geo, "query": title, "level": "quiet", "excluded": True})
            elif tr >= WORLD_GT_MIN and not any(has(title, k) for k in cfg.get("world_skip_queries", [])):
                out.append({"source": "gtrends", "geo": geo, "topic": "world:" + title[:80], "query": title, "traffic": tr,
                            "news": news[:1], "level": "hot", "world": True})
    return out


WORLD_SKIP = {"Main Page", "Cleopatra", "YouTube", "Google", "ChatGPT", "Facebook", "Instagram", "WhatsApp", "Deaths in 2026",
              "Deaths in 2027", "XXX", "XXXTentacion", "Bible", "Wikipedia", "India", "United States", "Donald Trump"}


def _words(t: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", t.lower().replace("_", " "))) - {"the", "of", "a", "and", "film", "season", "series"}


def merge_world(signals: list[dict]) -> list[dict]:
    """One name across sources: a Google query and a Wikipedia page on the same subject share a topic.
    A wiki spike whose name matches an excluded Google story (a death, a crime) is dropped."""
    bad = [_words(s["query"]) for s in signals if s.get("excluded")]
    wiki = [s for s in signals if s.get("world") and s["source"] != "gtrends"]
    keep = []
    for s in signals:
        if s.get("world") and s["source"] != "gtrends" and any(b and b <= _words(s["article"]) or
                                                               _words(s["article"]) and _words(s["article"]) <= b for b in bad):
            continue
        if s.get("world") and s["source"] == "gtrends":
            q = _words(s["query"])
            for w in wiki:
                aw = _words(w["article"])
                if q and aw and (q <= aw or aw <= q):
                    s["topic"] = w["topic"]
                    break
        keep.append(s)
    return keep


def _yt_token() -> str | None:
    """OAuth access token from the channel's refresh token (repo secrets YT_CLIENT_ID/SECRET/REFRESH_TOKEN)."""
    import os
    ids = [os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")]
    if not all(ids):
        return None
    data = urllib.parse.urlencode({"client_id": ids[0], "client_secret": ids[1], "refresh_token": ids[2],
                                   "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data), timeout=30) as r:
            return json.loads(r.read()).get("access_token")
    except (urllib.error.URLError, ValueError):
        return None


def _yt(path: str, tok: str, **params) -> dict | None:
    url = "https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"}), timeout=30) as r:
            return json.loads(r.read())
    except (urllib.error.URLError, ValueError):
        return None


YT_SEARCHES_PER_RUN = 3   # search.list has its own 100-calls/day bucket (June 2026): 3 an hour = 72, leaving ~25 for crowding checks


def youtube(cfg: dict, now: datetime) -> list[dict]:
    """YouTube Data API (not page scraping, which YouTube's terms forbid): for up to 4 topic queries a run,
    the most-viewed Shorts of the last 48 h (search.list, 1 call each), then their stats (videos.list, 1 unit)
    to get views per hour. Uses the channel's own OAuth login; stats are not stored beyond the run's output."""
    tok = _yt_token()
    if not tok:
        return [{"source": "youtube", "level": "error", "note": "needs YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN"}]
    queries = [t for t in cfg["topics"] if t.get("youtube")]
    if not queries:
        return []
    k = now.hour % max(1, len(queries))             # rotate topics across hours to stay in quota
    queries = (queries[k:] + queries[:k])[:YT_SEARCHES_PER_RUN]
    after = (now - timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = []
    for t in queries:
        r = _yt("search", tok, part="id", q=t["youtube"], type="video", order="viewCount", publishedAfter=after,
                videoDuration="short", maxResults=15, relevanceLanguage="en")
        if r is None:
            out.append({"source": "youtube", "topic": t["id"], "level": "error"}); continue
        ids = [i["id"]["videoId"] for i in r.get("items", []) if i.get("id", {}).get("videoId")]
        if not ids:
            continue
        v = _yt("videos", tok, part="snippet,statistics,contentDetails", id=",".join(ids)) or {}
        for it in v.get("items", []):
            pub = datetime.fromisoformat(it["snippet"]["publishedAt"].replace("Z", "+00:00"))
            age = max(1.0, (now - pub).total_seconds() / 3600)
            views = int(it.get("statistics", {}).get("viewCount", 0))
            vph = views / age
            out.append({"source": "youtube", "topic": t["id"], "title": it["snippet"]["title"][:100],
                        "url": f"https://youtube.com/shorts/{it['id']}", "channel": it["snippet"].get("channelTitle"),
                        "views": views, "hours": round(age), "views_per_hour": round(vph),
                        "level": "hot" if age <= YT_AGE_H and vph >= YT_VPH else "quiet"})
    return out


IG_ERRORS: list[str] = []


def _ig(path: str, **params) -> dict | None:
    import os
    tok, api = os.environ.get("IG_TOKEN"), (os.environ.get("IG_API") or "").rstrip("/")
    if not tok or "graph.facebook.com" not in api:
        return None
    url = f"{api}/{path}?" + urllib.parse.urlencode({**params, "access_token": tok})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:   # keep Meta's message (never the token) so the log says why
        try:
            msg = json.loads(e.read()).get("error", {}).get("message", "")
        except ValueError:
            msg = ""
        IG_ERRORS.append(f"{path.split('/')[-1][:30]}: HTTP {e.code} {msg[:160]}")
        return None
    except (urllib.error.URLError, TimeoutError) as e:
        IG_ERRORS.append(f"{path[:30]}: {e}")
        return None


def _age_h(ts: str, now: datetime) -> float:
    return (now - datetime.fromisoformat(ts.replace("+0000", "+00:00"))).total_seconds() / 3600


def instagram(cfg: dict, now: datetime) -> list[dict]:
    """Watched hashtags' top posts and watched profiles' outlier posts (Instagram Graph API)."""
    import os
    ig = cfg.get("instagram") or {}
    uid = os.environ.get("IG_USER_ID")
    if not uid or _ig(uid, fields="id") is None:
        return [{"source": "instagram", "level": "error",
                 "note": "; ".join(IG_ERRORS) or "needs IG_TOKEN, IG_USER_ID and a graph.facebook.com IG_API"}]
    out, tag_hits, seen = [], {}, 0
    fields = "caption,like_count,comments_count,timestamp,media_type,permalink"
    for tag in ig.get("hashtags", []):
        h = _ig("ig_hashtag_search", user_id=uid, q=tag)
        if not h or not h.get("data"):
            out.append({"source": "instagram", "tag": tag, "level": "error"}); continue
        top = _ig(f"{h['data'][0]['id']}/top_media", user_id=uid, fields=fields, limit=50) or {}
        for m in top.get("data", []):
            seen += 1
            if not m.get("timestamp") or _age_h(m["timestamp"], now) > IG_AGE_H:
                continue
            cap = (m.get("caption") or "").replace("\n", " ")
            for t in set(re.findall(r"#(\w+)", cap.lower())) - {tag.lower()}:
                tag_hits.setdefault(t, set()).add(tag)
            likes = m.get("like_count") or 0
            if likes >= IG_TOP_LIKES:
                out.append({"source": "instagram", "via": "#" + tag, "topic": topic_of(cap, cfg, label=cap[:60]) or f"ig:#{tag} {cap[:50]}",
                            "likes": likes, "comments": m.get("comments_count"), "hours": round(_age_h(m["timestamp"], now)),
                            "url": m.get("permalink"), "caption": cap[:120], "level": "hot"})
    for user in ig.get("profiles", []):
        bd = _ig(uid, fields=f"business_discovery.username({user}){{followers_count,media.limit(25){{{fields}}}}}")
        media = ((bd or {}).get("business_discovery") or {}).get("media", {}).get("data", [])
        if not media:
            out.append({"source": "instagram", "profile": user, "level": "error"}); continue
        seen += len(media)
        med = statistics.median([m.get("like_count") or 0 for m in media]) or 1
        for m in media:
            if not m.get("timestamp") or _age_h(m["timestamp"], now) > IG_AGE_H:
                continue
            likes = m.get("like_count") or 0
            if likes >= IG_PROF_X * med and likes >= IG_PROF_MIN:
                cap = (m.get("caption") or "").replace("\n", " ")
                out.append({"source": "instagram", "via": "@" + user, "topic": topic_of(cap, cfg, label=cap[:60]) or f"ig:@{user} {cap[:50]}",
                            "likes": likes, "x_median": round(likes / med, 1), "hours": round(_age_h(m["timestamp"], now)),
                            "url": m.get("permalink"), "caption": cap[:120], "level": "hot"})
    out.append({"source": "instagram", "level": "info", "posts_seen": seen, "errors": IG_ERRORS[:10]})
    patterns = sorted(((t, sorted(v)) for t, v in tag_hits.items() if len(v) >= 3), key=lambda x: -len(x[1]))
    if patterns:
        out.append({"source": "instagram", "level": "pattern", "patterns": [{"hashtag": t, "seen_in": v} for t, v in patterns[:15]]})
    return out


def owner_tips(cfg: dict) -> list[dict]:
    """Trends the owner reported from the dashboard: topics/requests.yaml items with kind: trend, not done."""
    import yaml
    try:
        reqs = (yaml.safe_load(REQUESTS.read_text()) or {}).get("requests") or []
    except (OSError, ValueError):
        return []
    out = []
    for r in reqs:
        if isinstance(r, dict) and r.get("kind") == "trend" and r.get("status") not in ("done", "declined"):
            text = str(r.get("topic") or r.get("note") or "")
            out.append({"source": "owner", "topic": topic_of(text, cfg) or "owner:" + text[:80], "tip": text,
                        "link": r.get("link"), "note": r.get("note"), "level": "extreme"})
    return out


# ---------- news and heritage feeds (RSS; checked live Dec 10, 2026) ----------
NEWS_FEEDS = {
    "archaeology.org": "https://archaeology.org/feed/",
    "livescience": "https://www.livescience.com/feeds/tag/archaeology",
    "sciencedaily": "https://www.sciencedaily.com/rss/fossils_ruins/archaeology.xml",
    "unesco-whc": "https://whc.unesco.org/en/news/rss/",
    "thehindu-culture": "https://www.thehindu.com/society/history-and-culture/feeder/default.rss",
    "thehindu-national": "https://www.thehindu.com/news/national/feeder/default.rss",
    "indianexpress-culture": "https://indianexpress.com/section/lifestyle/art-and-culture/feed/",
    "toi": "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms",
    "pib": "https://www.pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3&reg=3",   # reg=3 keeps it English
}
NEWS_HOURS = 24
NEWS_UA = "Mozilla/5.0 (compatible; reelmaker-trends/1.0)"   # PIB answers 403 to a user agent holding a URL (Dec 11)


def news(cfg: dict, now: datetime) -> list[dict]:
    """Niche stories from the last 24 h. A topic covered by 3+ stories from 2+ feeds is hot."""
    from email.utils import parsedate_to_datetime
    import html as _html
    out, failed = [], []
    for name, url in NEWS_FEEDS.items():
        raw = get(url, tries=2, ua=NEWS_UA)
        if not raw:
            failed.append(name); continue
        for it in re.findall(r"(?s)<item[ >](.*?)</item>", raw.decode("utf-8", "replace"))[:60]:
            ti = _html.unescape(re.sub(r"<!\[CDATA\[|\]\]>|<[^>]+>", "", (re.search(r"(?s)<title>(.*?)</title>", it) or [None, ""])[1])).strip()
            d = (re.search(r"(?s)<pubDate>(.*?)</pubDate>", it) or [None, ""])[1].strip()
            try:
                t = parsedate_to_datetime(d)
                t = t if t.tzinfo else t.replace(tzinfo=timezone.utc)
            except (TypeError, ValueError):
                continue
            if now - t > timedelta(hours=NEWS_HOURS):
                continue
            tp = topic_of(ti, cfg, label=ti)
            if tp:
                link = re.sub(r"<!\[CDATA\[|\]\]>", "", (re.search(r"(?s)<link>(.*?)</link>", it) or [None, ""])[1]).strip()
                out.append({"source": "news", "feed": name, "topic": tp, "title": ti[:140], "url": link,
                            "hours": max(0, round((now - t).total_seconds() / 3600)), "level": "rising"})
    by: dict[str, list] = {}
    for s_ in out:
        if s_.get("topic"):
            by.setdefault(s_["topic"], []).append(s_)
    for tp, ss in by.items():
        if len(ss) >= 3 and len({x["feed"] for x in ss}) >= 2:
            for x in ss:
                x["level"] = "hot"
    if failed:   # one dead feed is a note; the source only counts as failing when most feeds are down
        out.append({"source": "news", "feeds_failed": failed, "note": "feeds failing: " + ", ".join(failed),
                    "level": "error" if len(failed) * 2 > len(NEWS_FEEDS) else "note"})
    return out


# ---------- Instagram trend roundups (public pages; Meta's API is closed to us) ----------
# Pages whose robots.txt allows reading (checked Dec 10, 2026; research_notes/.../instagram.md). We keep only
# trend/song names as text and never open instagram.com. Refreshed at most once a day (cached in trends.json).
ROUNDUPS = {
    "virlo": "https://virlo.ai/data/trending-songs-on-instagram",          # daily, top 15 by new Reels in 7 days
    "later": "https://later.com/blog/instagram-reels-trends/",              # weekly trends (formats)
    "socialbee": "https://socialbee.com/blog/trending-instagram-songs-this-week/",   # weekly songs
    "metricool": "https://metricool.com/trending-instagram-songs/",         # weekly top 10 songs
    "buffer": "https://buffer.com/resources/trending-audio-instagram/",     # monthly songs
    "socialketchup": "https://www.socialketchup.in/rss",                        # India: weekly trend roundup (RSS)
}
ROUNDUP_MAX_AGE = timedelta(hours=20)


def _text(raw: bytes) -> str:
    import html as _html
    t = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", "", raw.decode("utf-8", "replace"))
    return t, _html.unescape


def _heads(raw: bytes) -> list[str]:
    t, un = _text(raw)
    return [re.sub(r"\s+", " ", un(re.sub(r"<[^>]+>", "", h))).strip()
            for h in re.findall(r"(?s)<h[234][^>]*>(.*?)</h[234]>", t)]


def parse_roundup(name: str, raw: bytes) -> list[dict]:
    """Current items of one roundup page: [{name, by?, date?, n?}]. Empty if the layout changed."""
    if name == "virlo":
        t, un = _text(raw)
        txt = re.sub(r"\s+", " ", un(re.sub(r"<[^>]+>", " | ", t)))
        i = txt.find("Reels (7 days)")
        rows = re.findall(r"(\d{1,2})\. ([^|]+?) \|[ |]+([^|]+?) \|[ |]+(\d+) \|", txt[i:i + 6000] if i >= 0 else "")
        return [{"name": n.strip(), "by": a.strip(), "n": int(c)} for _, n, a, c in rows][:15]
    hs = _heads(raw) if name != "socialketchup" else []
    if name == "later":
        out = []
        for h in hs:
            m = re.match(r"Trend: (.+?)\s*[—–-]\s*([A-Z][a-z]+ \d{1,2}, \d{4})$", h)
            if m:
                out.append({"name": m.group(1).strip(), "date": m.group(2)})
        newest = out[0]["date"] if out else None
        return [o for o in out if o["date"] == newest]
    if name == "socialbee":
        out, started = [], False
        for h in hs:
            if re.search(r"\(\w+ \d{1,2}, \d{4}\)", h):
                if started:
                    break
                started = True
                continue
            if started and "Trending Instagram Audio" in h:
                out.append({"name": h.split(" – Trending")[0].strip()})
        return out
    if name == "metricool":
        return [{"name": m.group(1).strip(), "by": m.group(2).strip()} for h in hs
                for m in [re.match(r"#\d+\.? (.+?) [–-] (.+)$", h)] if m]
    if name == "buffer":
        out, on = [], False
        for h in hs:
            if h.startswith("Trending songs on Instagram"):
                on = True; continue
            if on and re.match(r"\d+\. ", h):
                out.append({"name": h.split(". ", 1)[1].strip()})
            elif on and out:
                break
        return out
    if name == "socialketchup":
        import html as _html
        out = []
        for it in re.findall(r"(?s)<item>(.*?)</item>", raw.decode("utf-8", "replace"))[:30]:
            ti = _html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", (re.search(r"(?s)<title>(.*?)</title>", it) or [None, ""])[1])).strip()
            link = (re.search(r"(?s)<link>(.*?)</link>", it) or [None, ""])[1].strip()
            d = (re.search(r"<pubDate>(.*?)</pubDate>", it) or [None, ""])[1][:16]
            if re.search(r"\b(trend|trends|trending|viral|audio)\b", ti, re.I):
                out.append({"name": ti, "date": d, "url": link})
        return out[:8]
    return []


def _norm(n: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", n.lower().split(" (")[0].split(" by ")[0]).strip()


def roundups(cfg: dict, now: datetime) -> tuple[dict, list[dict]]:
    """Instagram trend roundups: refreshed daily, cached in status/trends.json. Returns (roundups, signals)."""
    try:
        prev = json.loads(OUT.read_text()).get("instagram_roundups") or {}
    except (OSError, ValueError):
        prev = {}
    out = {}
    for name, url in ROUNDUPS.items():
        old = prev.get(name) or {}
        fresh = old.get("fetched") and now - datetime.fromisoformat(old["fetched"].replace("Z", "+00:00")) < ROUNDUP_MAX_AGE
        if fresh and old.get("items"):
            out[name] = old; continue
        raw = get(url, tries=2)
        items = parse_roundup(name, raw) if raw else []
        if items:
            out[name] = {"fetched": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "url": url, "items": items}
        else:
            out[name] = {**old, "error": "fetch failed" if not raw else "layout changed: no items parsed", "url": url}
    # songs/formats named by 2+ sources this week; niche matches become (low-level) topic signals
    seen: dict[str, set] = {}
    for name, r in out.items():
        for it in r.get("items", []):
            seen.setdefault(_norm(it["name"]), set()).add(name)
    consensus = sorted(((k, sorted(v)) for k, v in seen.items() if len(v) >= 2 and k), key=lambda x: -len(x[1]))
    out["_consensus"] = [{"name": k, "sources": v} for k, v in consensus[:20]]
    sig = []
    for name, r in out.items():
        if name.startswith("_"):
            continue
        for it in r.get("items", []):
            tp = topic_of(it["name"], cfg)
            if tp:
                sig.append({"source": "roundup", "via": name, "topic": tp, "item": it["name"], "level": "rising"})
    return out, sig


# ---------- decision ----------
def decide(signals: list[dict], cfg: dict) -> list[dict]:
    names = {t["id"]: t["name"] for t in cfg["topics"]} | {e["id"]: e["name"] for e in cfg.get("calendar", [])}
    by: dict[str, list[dict]] = {}
    for s in signals:
        if s.get("topic") and s["level"] not in ("error", "quiet", "pattern", "info"):
            by.setdefault(s["topic"], []).append(s)
    topics = []
    for tp, ss in by.items():
        hot_sources = {s["source"] for s in ss if s["level"] in ("hot", "extreme")}
        extreme = any(s["level"] == "extreme" for s in ss)
        planned = any(s["level"] == "planned" for s in ss)
        state = ("fire" if planned or extreme or len(hot_sources) >= 2 else
                 "hot" if hot_sources else "watch")
        owner = any(s["source"] == "owner" for s in ss)
        why = ("the owner reported it" if owner else
               "planned: festival/date ahead with high demand last year" if planned else
               "extreme signal" if extreme else f"{len(hot_sources)} hot sources" if hot_sources else "rising or upcoming")
        name = names.get(tp, tp.split(":", 1)[1] if tp.split(":", 1)[0] in ("niche", "ig", "owner", "world") else tp)
        topics.append({"topic": tp, "name": name, "state": state, "why": why,
                       "signals": ss})
    order = {"fire": 0, "hot": 1, "watch": 2}
    return sorted(topics, key=lambda t: (order[t["state"]], t["topic"]))


def run(use_youtube: bool = True, now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    cfg = load_input()
    cfg["calendar"] = load_calendar()
    today = now.date()
    signals = (owner_tips(cfg) + calendar(cfg, today) + wiki(cfg, today) + wikitop(cfg, today)
               + wikitop_in(cfg, today) + gtrends(cfg) + instagram(cfg, now) + news(cfg, now))
    if use_youtube:
        signals += youtube(cfg, now)
    try:
        rups, rsig = roundups(cfg, now)
    except Exception as e:   # a broken page must never stop the radar
        rups, rsig = {"_error": str(e)[:200]}, []
    signals += rsig
    signals = merge_world(signals)
    topics = decide(signals, cfg)
    errors = sorted({s["source"] for s in signals if s["level"] == "error"})
    patterns = next((s["patterns"] for s in signals if s["level"] == "pattern"), [])
    ig_seen = next((s["posts_seen"] for s in signals if s["level"] == "info"), None)
    ig_err = [s.get("note") for s in signals if s["source"] == "instagram" and s["level"] == "error" and s.get("note")]
    ig_err += next((s.get("errors") or [] for s in signals if s["level"] == "info"), [])
    return {"at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "fire": [t["topic"] for t in topics if t["state"] == "fire"],
            "hot": [t["topic"] for t in topics if t["state"] == "hot"], "topics": topics, "patterns": patterns, "instagram_posts_seen": ig_seen, "instagram_errors": ig_err,
            "instagram_roundups": rups,
            "source_errors": errors,
            "source_notes": [s["note"] for s in signals if s["level"] == "note"],
            "_about": "Trend radar (reelmaker/trends.py, docs/16-trends.md). fire = worth a special batch; the trend "
                      "chat proposes it to the owner first. Nothing here starts a batch by itself."}


def summary(r: dict) -> str:
    lines = [f"trend radar {r['at']}: fire {r['fire'] or '-'}  hot {r['hot'] or '-'}  IG posts seen {r.get('instagram_posts_seen')}"
             + (f"  (sources failing: {', '.join(r['source_errors'])})" if r["source_errors"] else "")]
    for t in r["topics"]:
        bits = []
        for s in t["signals"]:
            if s["source"] == "calendar":
                bits.append(f"{s['date']} in {s['days_left']} d, last-year peak {s.get('peak_last_year') or '?'}/day")
            elif s["source"] == "wiki":
                bits.append(f"wiki {s['article']} {s['yesterday']}/day x{s['ratio']}")
            elif s["source"] == "wikitop":
                bits.append(f"wiki top #{s['rank']} {s['article']} {s['views']}")
            elif s["source"] == "gtrends":
                bits.append(f"Google {s['geo']} '{s['query']}' {s['traffic']}+")
            elif s["source"] == "youtube":
                bits.append(f"YT {s['views_per_hour']}/h '{s['title'][:40]}'")
            elif s["source"] == "instagram":
                bits.append(f"IG {s['via']} {s['likes']} likes in {s['hours']} h")
            elif s["source"] == "wikitop_in":
                bits.append(f"India wiki #{s['rank']} {s['article']} {s['views']}")
            elif s["source"] == "news":
                bits.append(f"news ({s['feed']}) '{s['title'][:50]}'")
            elif s["source"] == "roundup":
                bits.append(f"IG roundup ({s['via']}) '{s['item'][:40]}'")
            elif s["source"] == "owner":
                bits.append(f"owner tip '{s['tip'][:50]}'" + (f" {s['link']}" if s.get("link") else ""))
        lines.append(f"  {t['state']:5} {t['name']}: " + "; ".join(bits))
    if r.get("instagram_errors"):
        lines.append("  instagram errors: " + " | ".join(dict.fromkeys(r["instagram_errors"]))[:900])
    ru = r.get("instagram_roundups") or {}
    got = {k: len(v.get("items", [])) for k, v in ru.items() if not k.startswith("_")}
    if got:
        lines.append("  Instagram roundups: " + ", ".join(f"{k} {n}" for k, n in got.items())
                     + ("; on 2+ lists: " + ", ".join(c["name"] for c in ru.get("_consensus", [])[:6]) if ru.get("_consensus") else ""))
    if r.get("patterns"):
        lines.append("  patterns (IG hashtags spreading across 3+ watched tags): "
                     + ", ".join("#" + p["hashtag"] for p in r["patterns"][:8]))
    return "\n".join(lines)


def publish(repo: str) -> None:
    """Write status/trends.json to main through the contents API when fire/hot change or the file is a day old."""
    import base64
    new = json.loads(OUT.read_text())
    path = f"repos/{repo}/contents/status/trends.json"
    got = subprocess.run(["gh", "api", path + "?ref=main"], capture_output=True, text=True)
    sha, old = None, {}
    if got.returncode == 0:
        meta = json.loads(got.stdout)
        sha = meta["sha"]
        old = json.loads(base64.b64decode(meta["content"]))
    stale = not old.get("at") or (datetime.fromisoformat(new["at"].replace("Z", "+00:00"))
                                  - datetime.fromisoformat(old["at"].replace("Z", "+00:00"))) > timedelta(hours=23)
    if old and (old.get("fire"), old.get("hot")) == (new["fire"], new["hot"]) and not stale:
        print("trends.json unchanged; not written"); return
    args = ["gh", "api", "-X", "PUT", path, "-f", f"message=trends: fire {','.join(new['fire']) or '-'} [skip ci]",
            "-f", "content=" + base64.b64encode(OUT.read_bytes()).decode(), "-f", "branch=main"]
    if sha:
        args += ["-f", f"sha={sha}"]
    subprocess.run(args, check=True, capture_output=True)
    print("trends.json written")


def crowding(query: str, days: int = 30) -> dict:
    """How crowded a topic is on YouTube Shorts: Shorts published in the last `days` days for the query, and the
    views of the top ones (breakout checklist A4, docs/20). Costs 1 search + 1 videos call (search bucket: 100/day)."""
    tok = _yt_token()
    if not tok:
        return {"error": "needs YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN"}
    after = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = _yt("search", tok, part="id", q=query, type="video", videoDuration="short", publishedAfter=after,
            order="viewCount", maxResults=25, relevanceLanguage="en")
    if not r:
        return {"error": "search failed"}
    ids = [i["id"]["videoId"] for i in r.get("items", [])]
    v = _yt("videos", tok, part="statistics,snippet", id=",".join(ids)) if ids else {"items": []}
    rows = sorted(({"title": i["snippet"]["title"][:80], "channel": i["snippet"]["channelTitle"],
                    "views": int(i["statistics"].get("viewCount", 0))} for i in (v or {}).get("items", [])),
                  key=lambda x: -x["views"])
    total = r.get("pageInfo", {}).get("totalResults", 0)
    big = sum(1 for x in rows if x["views"] >= 100_000)
    verdict = "crowded" if big >= 5 else "busy" if big >= 2 or len(rows) >= 20 else "open"
    return {"query": query, "days": days, "results_estimate": total, "top": rows[:5], "over_100k": big, "verdict": verdict}


def calendar_peaks() -> None:
    """Fill peak_last_year in calendar.yaml: max daily en-Wiki views within +-20 days of the date a year earlier."""
    text = CALENDAR.read_text()
    for e in load_calendar():
        if not e.get("wiki") or e.get("peak_last_year"):
            continue
        d = _d(e["date"]) - timedelta(days=365)
        raw = get("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
                  f"{urllib.parse.quote(e['wiki'], safe='')}/daily/{d - timedelta(days=20):%Y%m%d}/{d + timedelta(days=20):%Y%m%d}", tries=3)
        time.sleep(1)
        if not raw:
            print("  no data:", e["id"]); continue
        peak = max(i["views"] for i in json.loads(raw)["items"])
        w = e["wiki"]
        pat = re.compile(r"(\{id: %s,.*?wiki: (?:\"%s\"|%s),)" % (re.escape(e["id"]), re.escape(w), re.escape(w)), re.S)
        text, n = pat.subn(lambda m: m.group(1) + f" peak_last_year: {peak},", text, count=1)
        print(f"  {e['id']}: {peak:,}" + ("" if n else "  (not written: pattern)"))
    CALENDAR.write_text(text)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--crowding"]:
        print(json.dumps(crowding(" ".join(sys.argv[2:])), indent=1, ensure_ascii=False))
        sys.exit(0)
    if sys.argv[1:2] == ["--calendar-peaks"]:
        calendar_peaks()
        sys.exit(0)
    if sys.argv[1:2] == ["publish"]:
        publish(sys.argv[2])
        sys.exit(0)
    r = run(use_youtube="--no-youtube" not in sys.argv)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
    print(summary(r))
