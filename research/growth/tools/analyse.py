import json, sys, statistics, re, collections
def n(v):
    if not v: return None
    v=v.replace(',','');m={'K':1e3,'M':1e6,'B':1e9}
    try: return float(v[:-1])*m[v[-1]] if v[-1] in m else float(v)
    except: return None
rows=[json.loads(l) for l in open(sys.argv[1])]
by=collections.defaultdict(list)
for r in rows:
    r['v']=n(r.get('views_exact') or r.get('views'))
    if r['v'] is not None: by[r['ch']].append(r)
for ch,rs in by.items():
    vs=[r['v'] for r in rs]; med=statistics.median(vs)
    print(f"\n## {ch} subs={rs[0].get('subs')} n={len(rs)} median={med:,.0f} max={max(vs):,.0f}")
    for r in sorted(rs,key=lambda r:-r['v']):
        t=(r.get('title') or '').replace('\n',' ')
        print(f"  {r['v']:>11,.0f} x{r['v']/med if med else 0:5.1f} | {r.get('age') or r.get('date')} | {len(t.split())}w | {t[:95]}")
