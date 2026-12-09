"""Fetch freely-licensed images from Wikimedia Commons, with attribution metadata.

Real photos keep factual episodes honest. AI images are used only for things
nobody can photograph, and they are labelled as illustrations.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

import time

import os

import requests

API = "https://commons.wikimedia.org/w/api.php"
# Wikimedia's User-Agent policy asks for a way to contact the operator; unidentified
# clients (especially from cloud IPs) get 429s. Set WIKIMEDIA_CONTACT (repo variable)
# to a URL or email the owner is happy to share.
_contact = os.environ.get("WIKIMEDIA_CONTACT", "").strip() or "https://github.com/ANANT0419"   # owner approved, Dec 2026
UA = {"User-Agent": f"reelmaker/0.2 ({_contact + '; ' if _contact else ''}short-video research tool) python-requests"}
OK_LICENSES = re.compile(r"^(cc0|cc[ -]by([ -]sa)?|public domain|pd)", re.I)


def _strip(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def _get(params: dict, tries: int = 4) -> dict:
    for i in range(tries):
        r = requests.get(API, params=params, headers=UA, timeout=30)
        if r.status_code != 429:
            r.raise_for_status()
            return r.json()
        time.sleep(5 * (i + 1))
    r.raise_for_status()
    return {}


def _thumb(url: str, width: int, want: int = 1920) -> str:
    """Commons serves resized copies at /thumb/<hash>/<name>/<W>px-<name>."""
    url = url.split("?", 1)[0]
    if width <= want or "/commons/" not in url:
        return url
    head, name = url.rsplit("/", 1)
    return f"{head.replace('/commons/', '/commons/thumb/')}/{name}/{want}px-{name}"


STEPS = (960, 1280, 1920, 3840)   # Wikimedia's standard thumbnail widths (pre-rendered, cheapest to serve)


def sized_url(url: str, width: int, height: int, frame_h: int = 2200) -> str:
    """Smallest standard thumbnail that still fills a 1080x1920 frame (plus ~15% for push-ins).

    The frame is portrait, so a landscape photo needs its *height* >= frame_h:
    asking by width alone (old 960/1920) left wide photos upscaled 1.5-2x."""
    if not width or not height:
        return _thumb(url, width, 1920)
    need = max(1080 * 1.15, frame_h * width / height)
    for w in STEPS:
        if need <= w < width:
            return _thumb(url, width, w)
    # The photo is smaller than what we'd like: take the largest standard size below it.
    # Wikimedia throttles requests for originals and non-standard sizes (w.wiki/GHai).
    below = [w for w in STEPS if w < width]
    return _thumb(url, width, below[-1]) if below else url.split("?", 1)[0]


def search(query: str, limit: int = 20, min_width: int = 1200) -> list[dict]:
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}", "gsrnamespace": 6, "gsrlimit": limit,
        "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime",
    }
    pages = (_get(params).get("query") or {}).get("pages", {})
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = _strip(meta.get("LicenseShortName", {}).get("value", ""))
        if ii.get("width", 0) < min_width or not OK_LICENSES.match(lic):
            continue
        if ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        out.append({
            "title": p["title"],
            "url": _thumb(ii["url"], ii.get("width", 0)),
            "orig": ii["url"],
            "width": ii.get("width", 0), "height": ii.get("height", 0),
            "page": ii.get("descriptionurl"),
            "author": _strip(meta.get("Artist", {}).get("value", "unknown")),
            "license": lic,
            "description": _strip(meta.get("ImageDescription", {}).get("value", ""))[:200],
        })
    return out


def download(item: dict, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Prefer a standard-size thumbnail (cached at the edge, cheap for Wikimedia), then the original.
    urls = [item.get("fallback_url") or item["url"]]   # never fall back to the original: it is throttled hardest
    for u in dict.fromkeys(urls):
        for i in range(5):
            r = requests.get(u, headers=UA, timeout=120)
            if r.status_code != 429:
                break
            wait = r.headers.get("Retry-After", "")
            time.sleep(int(wait) if wait.isdigit() and int(wait) < 600 else min(30 * 2 ** i, 300))
        if r.ok:
            break
    r.raise_for_status()
    dest.write_bytes(r.content)
    dest.with_suffix(".json").write_text(json.dumps(item, indent=2))
    return dest


def by_title(title: str) -> dict:
    """Look up one exact Commons file title (e.g. 'File:Foo.jpg')."""
    params = {"action": "query", "format": "json", "titles": title,
              "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime"}
    pages = (_get(params).get("query") or {}).get("pages", {})
    p = next(iter(pages.values()))
    if "imageinfo" not in p:
        raise LookupError(f"No such Commons file: {title}")
    ii = p["imageinfo"][0]
    meta = ii.get("extmetadata", {})
    lic = _strip(meta.get("LicenseShortName", {}).get("value", ""))
    if not OK_LICENSES.match(lic):
        raise ValueError(f"{title}: licence '{lic}' is not on the allowed list")
    return {
        "title": p["title"],
        "url": ii["url"].split("?", 1)[0],
        "fallback_url": sized_url(ii["url"], ii.get("width", 0), ii.get("height", 0)),
        "bytes": ii.get("size", 0),
        "page": ii.get("descriptionurl"),
        "author": _strip(meta.get("Artist", {}).get("value", "unknown")),
        "license": lic,
        "description": _strip(meta.get("ImageDescription", {}).get("value", ""))[:200],
    }


if __name__ == "__main__":
    import sys
    for it in search(" ".join(sys.argv[1:]) or "Kailasa temple Ellora"):
        print(f"{it['license']:<14} {it['title']}  — {it['description'][:80]}")
