"""Count visual events (anything that visibly changes: cut, pop-in, move start) per 10 s.
Usage: python -I research/editing/events.py motion-*.csv ...  (from analyse.py)
An event = a 0.1 s step whose frame diff is >= 3.0 and is a local peak (2 steps each side),
at least 0.4 s after the previous event. Also reports the longest gap with no event."""
import csv, sys
for f in sys.argv[1:]:
    rows = [(float(t), float(d)) for t, d in list(csv.reader(open(f)))[1:]]
    ev = []
    for i in range(2, len(rows) - 2):
        t, d = rows[i]
        if d >= 3.0 and d == max(r[1] for r in rows[i - 2:i + 3]) and (not ev or t - ev[-1] >= 0.4):
            ev.append(t)
    dur = rows[-1][0]
    gaps = [b - a for a, b in zip([0] + ev, ev + [dur])]
    first = ev[0] if ev else dur
    print(f"{f.split('motion-')[-1][:-4]:12s} events/10s {10*len(ev)/dur:4.1f}  longest_gap {max(gaps):4.1f}s  first_event {first:.1f}s")
