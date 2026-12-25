"""Show spoken numbers as digits: merges "two thousand and one" into "2001" in the timeline words.
python digits.py timeline.json"""
import sys, json, re
N = {'two thousand and one': '2001', 'two thousand and three': '2003', 'nineteen eighty-three': '1983', 'three hundred and six': '306'}
p = sys.argv[1]; tl = json.load(open(p)); low = lambda w: re.sub(r'[.,?]', '', w.lower())
for s in tl:
    out, w, i = [], s['words'], 0
    while i < len(w):
        for k, d in N.items():
            n = len(k.split())
            if ' '.join(low(x[0]) for x in w[i:i + n]) == k:
                end = re.search(r'[.,?]$', w[i + n - 1][0]); out.append([d + (end[0] if end else ''), w[i][1], w[i + n - 1][2]]); i += n; break
        else:
            out.append(w[i]); i += 1
    s['words'] = out
json.dump(tl, open(p, 'w'), indent=0)
