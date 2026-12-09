"""More open photo sources for photos.py: museums, archives and Openverse (module 3, docs/12-modules.md).

Refs these add to an episode's `photos:`
  "met:45372"           The Met Open Access object id, public-domain objects only (CC0; no key)
  "loc:2004001234"      Library of Congress item id, only items marked "no known restrictions" (no key)
  "openverse:<uuid>"    Openverse image id; commercial use + modification allowed only
                        (OPENVERSE_CLIENT_ID / OPENVERSE_CLIENT_SECRET optional: anonymous is throttled)

Each source has search(q) -> candidates (ref, title, width, height, license, author, page, thumb) and
item(id) -> download record (title, url, width, height, page, author, license, source), like photos.py's.
Museum/archive searches don't report pixel sizes: width/height are 0 until the item is fetched.
"""
from __future__ import annotations

import os
import time

import requests

from reelmaker import commons

UA = commons.UA


def _get(url: str, **kw) -> requests.Response:
    headers = {**UA, **kw.pop("headers", {})}
    for i in range(4):
        r = requests.get(url, timeout=kw.pop("timeout", 60), headers=headers, **kw)
        if r.status_code not in (429, 503):
            return r
        time.sleep(15 * 2 ** i)
    return r


# ---------- The Met (CC0) ----------
MET = "https://collectionapi.metmuseum.org/public/collection"


def met_item(oid: str) -> dict:
    o = _get(f"{MET}/v1/objects/{oid}").json()
    if not o.get("isPublicDomain") or not o.get("primaryImage"):
        raise ValueError(f"met:{oid} is not a public-domain object with an image")
    return {"title": o.get("title") or f"Met {oid}", "url": o["primaryImage"], "width": 0, "height": 0,
            "page": o.get("objectURL"), "author": o.get("artistDisplayName") or "The Metropolitan Museum of Art",
            "license": "CC0 (The Met Open Access)", "source": "met"}


def met_search(q: str, n: int = 8) -> list[dict]:
    r = _get(f"{MET}/v1.1/search", params={"q": q, "hasImages": "true"})
    r.raise_for_status()
    out = []
    for oid in (r.json().get("objectIDs") or [])[:n * 2]:
        try:
            o = _get(f"{MET}/v1/objects/{oid}").json()
        except Exception:
            continue
        if o.get("isPublicDomain") and o.get("primaryImageSmall"):
            out.append({"ref": f"met:{oid}", "title": o.get("title", ""), "width": 0, "height": 0,
                        "license": "CC0", "author": o.get("artistDisplayName") or "The Met",
                        "page": o.get("objectURL"), "thumb": o["primaryImageSmall"]})
        if len(out) >= n:
            break
    return out


# ---------- Library of Congress ----------
LOC_OK = "no known restrictions"


def _loc_best(urls: list[str]) -> str:
    """image_url lists sizes smallest first (…#h=…&w=…); the last is the largest."""
    return (urls or [""])[-1].split("#")[0]


def loc_item(lid: str) -> dict:
    d = _get(f"https://www.loc.gov/item/{lid}/", params={"fo": "json"}).json()
    it = d.get("item", {})
    rights = it.get("rights_advisory") or ""
    rights = " ".join(rights) if isinstance(rights, list) else str(rights)
    if LOC_OK not in rights.lower():
        raise ValueError(f"loc:{lid}: rights not clear ({rights[:80]})")
    return {"title": it.get("title") or f"LoC {lid}", "url": _loc_best(d.get("image_url") or it.get("image_url") or []),
            "width": 0, "height": 0, "page": f"https://www.loc.gov/item/{lid}/",
            "author": ", ".join(it.get("contributor_names") or []) or "Library of Congress",
            "license": "No known restrictions (Library of Congress)", "source": "loc"}


def loc_search(q: str, n: int = 10) -> list[dict]:
    r = _get("https://www.loc.gov/photos/", params={"q": q, "fo": "json", "c": n * 2})
    r.raise_for_status()
    out = []
    for x in r.json().get("results", []):
        adv = x.get("rights_advisory") or ""
        adv = " ".join(adv) if isinstance(adv, list) else str(adv)
        if LOC_OK not in adv.lower() or not x.get("image_url"):
            continue
        lid = (x.get("id") or "").rstrip("/").rsplit("/", 1)[-1]
        out.append({"ref": f"loc:{lid}", "title": x.get("title", ""), "width": 0, "height": 0,
                    "license": "No known restrictions", "author": "Library of Congress", "page": x.get("id"),
                    "thumb": x["image_url"][min(1, len(x["image_url"]) - 1)].split("#")[0]})
        if len(out) >= n:
            break
    return out


# ---------- Openverse ----------
OV = "https://api.openverse.org/v1"
_ov_token: dict = {}


def _ov_headers() -> dict:
    cid, sec = os.environ.get("OPENVERSE_CLIENT_ID"), os.environ.get("OPENVERSE_CLIENT_SECRET")
    if not (cid and sec):
        return {}
    if _ov_token.get("exp", 0) < time.time() + 60:
        r = requests.post(f"{OV}/auth_tokens/token/", headers=UA, timeout=30,
                          data={"grant_type": "client_credentials", "client_id": cid, "client_secret": sec})
        r.raise_for_status()
        d = r.json()
        _ov_token.update(tok=d["access_token"], exp=time.time() + int(d.get("expires_in", 3600)))
    return {"Authorization": f"Bearer {_ov_token['tok']}"}


def _ov_license(p: dict) -> str:
    lic = (p.get("license") or "").lower()
    if lic in ("cc0", "pdm"):
        return "CC0" if lic == "cc0" else "Public Domain Mark"
    return f"CC {lic.upper()} {p.get('license_version') or ''}".strip()


def openverse_item(oid: str) -> dict:
    p = _get(f"{OV}/images/{oid}/", headers=_ov_headers()).json()
    if (p.get("license") or "").lower() not in ("by", "by-sa", "cc0", "pdm"):
        raise ValueError(f"openverse:{oid}: licence {p.get('license')} not allowed")
    return {"title": p.get("title") or f"Openverse {oid}", "url": p["url"], "width": p.get("width") or 0,
            "height": p.get("height") or 0, "page": p.get("foreign_landing_url"),
            "author": p.get("creator") or p.get("source", ""), "license": _ov_license(p),
            "source": f"openverse/{p.get('source', '')}"}


def openverse_search(q: str, n: int = 15) -> list[dict]:
    r = _get(f"{OV}/images/", headers=_ov_headers(),
             params={"q": q, "page_size": n, "license": "by,by-sa,cc0,pdm",
                     "excluded_source": "wikimedia"})   # Commons is searched directly
    r.raise_for_status()
    return [{"ref": f"openverse:{p['id']}", "title": p.get("title") or "", "width": p.get("width") or 0,
             "height": p.get("height") or 0, "license": _ov_license(p), "author": p.get("creator") or "",
             "page": p.get("foreign_landing_url"), "thumb": p.get("thumbnail") or p.get("url")}
            for p in r.json().get("results", [])]


# ---------- Wikidata: the exact place's own Commons category ----------
def commons_category(q: str) -> str | None:
    """Find the place named at the start of `q` on Wikidata and return its Commons category (P373).
    Tries the whole query, then drops words from the end ("Konark Sun Temple wheel" -> "Konark Sun Temple")."""
    words = q.split()
    for k in range(len(words), 0, -1):
        name = " ".join(words[:k])
        try:
            s = _get("https://www.wikidata.org/w/api.php", params={
                "action": "wbsearchentities", "search": name, "language": "en", "format": "json", "limit": 3}).json()
        except Exception:
            return None
        for hit in s.get("search", []):
            e = _get("https://www.wikidata.org/w/api.php", params={
                "action": "wbgetclaims", "entity": hit["id"], "property": "P373", "format": "json"}).json()
            for c in e.get("claims", {}).get("P373", []):
                v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
                if v:
                    return v
        if k <= 1:
            break
    return None


SOURCES = {  # name: (env key or None, search, item); same shape as photos.SOURCES
    "openverse": (None, openverse_search, openverse_item),
    "met": (None, met_search, met_item),
    "loc": (None, loc_search, loc_item),
}
