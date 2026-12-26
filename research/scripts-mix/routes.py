"""Route finder: mixes physical parts (not story styles), so the mix itself is the idea.

mix = a thing people know x a job it cannot do x a place that fights back x a trick borrowed from another machine.
Physics gate: the place or job must break the thing in some way, and the trick must cure exactly that failure.
Borrowed score: the trick's home must be a different machine. That is where the unusual routes come from.
Run: python3 routes.py [N]     All tags are our judgement; edit them when results disagree.
"""
import itertools, sys

# thing: (what it relies on, which failures can hurt it, pull 0-3 from the Dec 25 view list)
THINGS = {
 "passenger jet":  ({"air"},          {"cannot hover", "cannot stop in time", "too heavy for the ground", "needs a runway", "no engines"}, 3),
 "bullet train":   ({"rail"},         {"ground moves", "cannot stop in time", "blocked path", "sinks in", "gap", "water coming in"}, 3),
 "cruise ship":    ({"water"},        {"rocks", "blocked path", "gap", "cannot stop in time", "no engines", "water coming in"}, 3),
 "submarine":      ({"water"},        {"crushed", "blocked path", "cannot stop in time", "water coming in"}, 2),
 "lift":           ({"rope"},         {"rope too heavy", "crushed", "rocks", "falling"}, 2),
 "car":            ({"road"},         {"sinks in", "gap", "cannot stop in time", "blocked path"}, 2),
 "helicopter":     ({"air"},          {"cannot stay in the air", "rocks"}, 2),
 "skyscraper":     ({"ground"},       {"ground moves", "rocks", "sinks in"}, 1),
 "bridge":         ({"ground"},       {"ground moves", "rocks", "gap"}, 1),
}
JOBS = {  # job: failure it adds (None = the place supplies it)
 "carry you safely across": None, "stay perfectly still": "rocks", "pick someone up without stopping": "cannot hover",
 "stop with no brakes": "cannot stop in time", "get past another one head-on": "blocked path",
 "go to the bottom": "rope too heavy", "work with no runway": "needs a runway",
 "get home with every engine dead": "no engines", "survive when every rope snaps": "falling", "survive when the wall breaks": "water coming in",
}
PLACES = {  # place: (failure it causes, where it is possible: what the thing relies on)
 "a fault line that jumps sideways": ("ground moves", {"rail", "ground", "road"}),
 "a sliding glacier": ("ground moves", {"rail", "ground", "road"}),
 "bottomless mud": ("sinks in", {"rail", "road", "ground"}),
 "a hurricane at sea": ("rocks", {"water", "air", "rope"}),
 "the deep sea floor": ("crushed", {"water", "rope"}),
 "a deep ocean, end to end": ("rope too heavy", {"rope"}),
 "a mountain top": ("cannot hover", {"air"}),
 "a single narrow track or channel": ("blocked path", {"rail", "water", "road"}),
 "a canyon": ("gap", {"rail", "road", "water"}),
 "a city with no airport": ("needs a runway", {"air"}),
 "the middle of the ocean": ("no engines", {"air", "water"}),
 "a tall shaft": ("falling", {"rope"}),
 "a tunnel under the sea": ("water coming in", {"rail"}),
 "a long downhill": ("cannot stop in time", {"rail", "road"}),
}
TRICKS = {  # trick: (home machine, failures it cures, relies-on it can work with)
 "sit loose and slide on purpose": ("pipeline", {"ground moves"}, {"rail", "ground", "road"}),
 "carry your own road on your back": ("tank", {"sinks in", "blocked path", "gap"}, {"rail", "road"}),
 "fly in circles on a very long rope": ("mission plane", {"cannot hover"}, {"air"}),
 "half sink yourself so waves miss you": ("oil rig", {"rocks"}, {"water"}),
 "stand on your end": ("research ship", {"rocks"}, {"water"}),
 "use a rope that weighs nothing in water": ("deep-sea winch", {"rope too heavy"}, {"rope"}),
 "hang a giant weight inside": ("skyscraper", {"rocks"}, {"ground", "water", "rope", "air"}),
 "make the floor crumble": ("runway end", {"cannot stop in time"}, {"rail", "road", "air"}),
 "grab a wire": ("aircraft carrier", {"cannot stop in time", "needs a runway"}, {"air", "road", "rail"}),
 "freeze the ground solid": ("tunnel digger", {"sinks in"}, {"rail", "road", "ground"}),
 "match speed with something moving": ("refuelling plane", {"needs a runway", "cannot hover", "cannot stop in time"}, {"air", "rail"}),
 "lift it in a bath of water": ("canal", {"gap", "blocked path"}, {"water"}),
 "ride on a skin of bubbles": ("torpedo", {"blocked path"}, {"water"}),
 "get towed like a glider": ("glider", {"no engines"}, {"air"}),
 "hang a kite": ("kite surfer", {"no engines"}, {"water"}),
 "trap the air under you": ("bicycle pump", {"falling"}, {"rope"}),
 "blow up a giant balloon": ("airbag", {"water coming in", "cannot stop in time"}, {"rail", "road"}),
 "make the shell a ball": ("deep-sea sub", {"crushed"}, {"water", "rope"}),
}
HOME_IS = {("skyscraper", "skyscraper"), ("passenger jet", "runway end"), ("submarine", "deep-sea sub"), ("submarine", "torpedo"), ("cruise ship", "canal"), ("cruise ship", "research ship")}

def routes():
    total, out = 0, []
    for t, j, p, k in itertools.product(THINGS, JOBS, PLACES, TRICKS):
        total += 1
        relies, hurts, pull = THINGS[t]; fail, ok = PLACES[p]; home, cures, works = TRICKS[k]
        needs = {fail} | ({JOBS[j]} if JOBS[j] else set())
        if not (relies & ok and relies & works): continue          # cannot be there / trick cannot attach
        if not needs <= hurts or not needs <= cures: continue      # wrong failure, or trick leaves one uncured
        out.append((2 * pull + (0 if (t, home) in HOME_IS else 3) + (1 if JOBS[j] else 0), t, j, p, k, home))
    return total, sorted(out, reverse=True)

if __name__ == "__main__":
    total, r = routes()
    print(f"{total} mixes, {len(r)} pass the physics gate")
    seen, n = set(), int(sys.argv[1]) if len(sys.argv) > 1 else 60
    for s, t, j, p, k, h in r:
        if (t, p, k) in seen: continue
        seen.add((t, p, k)); print(s, "|", t, "|", j, "|", p, "|", k, f"(from: {h})")
        if len(seen) >= n: break
