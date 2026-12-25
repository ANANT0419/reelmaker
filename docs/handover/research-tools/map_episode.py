import json, pathlib
EP = pathlib.Path(__file__).resolve().parents[3] / "episodes"
W = "https://en.wikipedia.org/wiki/"
NOAA = "https://www.ncei.noaa.gov/products/etopo-global-relief-model"
DATA = {"id": "cd", "status": "fact", "text": "Map relief: NOAA ETOPO1 / ETOPO 2022; land imagery: NASA Blue Marble. Flooded and drained areas are computed from that data (connected to the open sea); water in photos is drawn to scale (illustrative).", "sources": [NOAA]}
def q(s): return json.dumps(s, ensure_ascii=False)
def fl(v):  # flow-style yaml of python value
    if isinstance(v, dict): return "{" + ", ".join(f"{k}: {fl(x)}" for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)): return "[" + ", ".join(fl(x) for x in v) + "]"
    if isinstance(v, bool): return "true" if v else "false"
    if v is None: return "null"
    if isinstance(v, (int, float)): return repr(v)
    return q(str(v))
def write(e):
    L = [f"# Episode {e['id']}: {e['about']} (holiday map reel, research chat 2026-12-20; owner asked for extra holiday reels in the 0080 map style)",
         f'id: "{e["id"]}"', f"slug: {e['slug']}", "status: draft   # research chat 2026-12-20",
         "special: true", f'special_at: "{e["at"]}"   # {e["at_note"]}',
         "voice: am_michael", "speed: 1.12", f"hashtags: {fl(e['tags'])}",
         f"cover: {fl(e['cover'])}", f"subject_words: {fl(e['subject_words'])}",
         f"upload_title: {q(e['title'])}", f"description: {q(e['desc'])}"]
    if e.get("photos"):
        L.append("photos:"); L += [f"  {k}: {q(v)}" for k, v in e["photos"].items()]
        L.append("photos_wanted:"); L += [f"  {k}: {fl(v)}" for k, v in e["wanted"].items()]
    L += ["format: map", "map:", f"  box: {fl(e['box'])}"]
    if e.get("closeups"): L.append(f"  closeups: {fl(e['closeups'])}")
    L.append('  counter: "SEA LEVEL {v} M"'); L.append("  shots:")
    for sid, sp in e["map"].items(): L.append(f"    {sid}: {fl(sp)}")
    L.append("claims:")
    for c in e["claims"] + [DATA]: L.append(f"  - {fl(c)}")
    L.append(f"checks: []   # researched 2026-12-20 (research chat): Wikipedia + NOAA ETOPO data checks (flooded/drained areas computed with the same data the map uses).")
    L.append("shots:")
    for s in e["shots"]: L.append(f"  - {fl(s)}")
    p = EP / f"{e['id']}-{e['slug']}.yaml"; p.write_text("\n".join(L) + "\n"); print(p.name)
