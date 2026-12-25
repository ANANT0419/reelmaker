"""Mix-and-match script finder: every option in each part x every option in the others.

The fit numbers are our judgement (0 clash, 1 works, 2 sparks); change them when a reel's results say otherwise.
Run: python3 mix.py [N]   -> top N mixes, no two sharing more than 3 of 6 parts.
"""
import heapq, itertools, sys

PARTS = {
 "thing":  ["plane", "train", "ship or sub", "rocket", "lift", "tunnel", "bridge", "tower", "harbour or dam", "oil rig"],
 "you are": ["a watcher", "riding it", "building it", "the enemy (sea, lava, sand, wind)", "one small part", "the detective"],
 "problem": ["it sounds impossible", "it loses pieces", "it can never stop", "it is made to break", "it grows until it fails",
             "the enemy must do the work", "nobody knows the cause", "a deadline"],
 "engine": ["one true story, start to end", "each fix causes the next problem", "take one thing away each step",
            "break in, layer by layer", "suspects ruled out one by one", "a number that keeps climbing", "a countdown"],
 "turn":   ["it worked", "the obvious fix makes it worse", "the flaw is the design", "it already happened for real",
            "the attack helped", "the limit is somewhere silly"],
 "proof":  ["one event", "several real events joined up", "a real physical limit"],
}
# How much each thing pulls viewers: Explorix's own Shorts (things you ride: middle 684K; fixed structures: 89K).
PULL = dict(zip(PARTS["thing"], [2, 2, 2, 2, 2, 1, 1, 1, 1, 1]))
# How worn out a choice is in the ~48 YouTube searches of Dec 25 (0 = everybody does it, 2 = we hardly found it).
FRESH = {"a watcher": 0, "riding it": 1, "building it": 1, "the enemy (sea, lava, sand, wind)": 2, "one small part": 2, "the detective": 2,
 "one true story, start to end": 0, "each fix causes the next problem": 1, "take one thing away each step": 2, "break in, layer by layer": 2,
 "suspects ruled out one by one": 2, "a number that keeps climbing": 1, "a countdown": 1,
 "it worked": 0, "it sounds impossible": 0, "one event": 0, "several real events joined up": 2, "a real physical limit": 1}
E = "the enemy (sea, lava, sand, wind)"
SPARK = {frozenset(p) for p in [
 ("riding it", "it loses pieces"), ("riding it", "a deadline"), ("riding it", "it grows until it fails"), ("riding it", "a number that keeps climbing"),
 ("building it", "each fix causes the next problem"), ("building it", "it grows until it fails"), ("building it", "the enemy must do the work"),
 (E, "break in, layer by layer"), (E, "the attack helped"), (E, "it can never stop"), (E, "tunnel"), (E, "harbour or dam"), (E, "the flaw is the design"),
 ("one small part", "it is made to break"), ("one small part", "a countdown"), ("one small part", "rocket"), ("one small part", "the flaw is the design"),
 ("the detective", "nobody knows the cause"), ("the detective", "suspects ruled out one by one"), ("the detective", "tower"), ("the detective", "the limit is somewhere silly"),
 ("it loses pieces", "take one thing away each step"), ("it loses pieces", "it already happened for real"), ("it loses pieces", "plane"),
 ("it can never stop", "break in, layer by layer"), ("it can never stop", "the flaw is the design"), ("it can never stop", "tunnel"),
 ("it is made to break", "a countdown"), ("it is made to break", "the flaw is the design"), ("it is made to break", "rocket"),
 ("it grows until it fails", "a number that keeps climbing"), ("it grows until it fails", "the limit is somewhere silly"), ("it grows until it fails", "lift"),
 ("it grows until it fails", "a real physical limit"), ("the enemy must do the work", "bridge"), ("the enemy must do the work", "a countdown"),
 ("nobody knows the cause", "suspects ruled out one by one"), ("nobody knows the cause", "tower"), ("a deadline", "a countdown"),
 ("take one thing away each step", "it already happened for real"), ("it already happened for real", "several real events joined up"),
 ("take one thing away each step", "several real events joined up"), ("the limit is somewhere silly", "a real physical limit"),
 ("the attack helped", "harbour or dam"), ("the obvious fix makes it worse", "each fix causes the next problem")]}
CLASH = {frozenset(p) for p in [
 ("nobody knows the cause", "take one thing away each step"), ("the detective", "break in, layer by layer"), ("the detective", "the enemy must do the work"),
 ("nobody knows the cause", E), ("nobody knows the cause", "building it"), ("suspects ruled out one by one", "it can never stop"),
 ("suspects ruled out one by one", "the enemy must do the work"), ("suspects ruled out one by one", "it grows until it fails"), ("suspects ruled out one by one", "a deadline"),
 ("break in, layer by layer", "riding it"), ("break in, layer by layer", "building it"), ("the attack helped", "a watcher"), ("the attack helped", "the detective"),
 ("the attack helped", "nobody knows the cause"), ("the attack helped", "riding it"), ("the attack helped", "one small part"), ("the attack helped", "building it"),
 ("lift", E), ("rocket", E), ("one small part", "the enemy must do the work"), ("one small part", "nobody knows the cause"),
 ("one event", "it already happened for real"), ("one event", "take one thing away each step"), ("lift", "the enemy must do the work"),
 ("rocket", "the enemy must do the work"), ("plane", "the enemy must do the work"), ("train", "the enemy must do the work"),
 ("a real physical limit", "nobody knows the cause"), ("a real physical limit", "one true story, start to end"), ("break in, layer by layer", "it loses pieces")]}

def score(mix):
    s = 0
    for a, b in itertools.combinations(mix, 2):
        p = frozenset((a, b))
        if p in CLASH: return None
        s += 2 if p in SPARK else 1
    return s + PULL[mix[0]] + sum(FRESH.get(x, 1) for x in mix[1:])

def ranked():
    out, total = [], 0
    for mix in itertools.product(*PARTS.values()):
        total += 1
        s = score(mix)
        if s is not None: out.append((s, mix))
    return total, sorted(out, key=lambda x: -x[0])

if __name__ == "__main__":
    total, r = ranked()
    print(f"{total} mixes, {len(r)} left after clashes; scores {r[-1][0]} to {r[0][0]}")
    picks = []
    for s, m in r:
        if all(sum(a == b for a, b in zip(m, q)) <= 3 for _, q in picks): picks.append((s, m))
        if len(picks) >= int(sys.argv[1] if len(sys.argv) > 1 else 15): break
    for s, m in picks: print(s, " | ".join(m))
    T = {
     "plane pieces": ("plane","riding it","it loses pieces","take one thing away each step","it already happened for real","several real events joined up"),
     "sea v tunnel": ("tunnel",E,"it can never stop","break in, layer by layer","the flaw is the design","one event"),
     "bolt": ("rocket","one small part","it is made to break","a countdown","the flaw is the design","several real events joined up"),
     "lift": ("lift","building it","it grows until it fails","a number that keeps climbing","the limit is somewhere silly","a real physical limit"),
     "volcano": ("harbour or dam",E,"it sounds impossible","break in, layer by layer","the attack helped","one event"),
     "windows": ("tower","the detective","nobody knows the cause","suspects ruled out one by one","the limit is somewhere silly","one event"),
     "moon bridge": ("bridge","building it","the enemy must do the work","a countdown","it worked","one event"),
     "runway": ("plane","riding it","it is made to break","suspects ruled out one by one","the flaw is the design","several real events joined up"),
     "plain retelling": ("tunnel","a watcher","it sounds impossible","one true story, start to end","it worked","one event")}
    allscores = [s for s, _ in r]
    for n, m in T.items():
        s = score(m); print(n, s, "better than", None if s is None else f"{100*sum(x < s for x in allscores)/len(allscores):.1f}%")
