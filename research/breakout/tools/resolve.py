import sys, json, time, statistics
sys.path.insert(0, sys.argv[0].rsplit('/',1)[0])
from yt import short
from chan import channel
def n(v):
    if not v: return None
    v=v.split()[0].replace(',','');m={'K':1e3,'M':1e6,'B':1e9}
    try: return float(v[:-1])*m[v[-1]] if v[-1] in m else float(v)
    except: return None
r=[json.loads(l) for l in open('found3.jsonl')]
r=[x for x in r if x['views'] and x['views']>=100000]
r.sort(key=lambda x:-x['views'])
chans={}
out=open('chans.jsonl','w')
for x in r[:140]:
    try: s=short(x['id'])
    except Exception as e: continue
    h=s.get('channel'); time.sleep(1)
    if not h or h in chans: continue
    try: c=channel(h)
    except Exception as e: continue
    vs=[n(i['views']) for i in c['items'] if n(i['views'])]
    chans[h]=1
    rec={'handle':h,'hit':x['id'],'hit_title':x['title'],'hit_views':x['views'],'hit_age':x['age'],'subs':c['subs'],'videos':c['videos'],'n_page':len(vs),'median':statistics.median(vs) if vs else None,'items':c['items']}
    out.write(json.dumps(rec)+'\n'); out.flush()
    print(h,c['subs'],c['videos'],len(vs),rec['median'],x['views'],file=sys.stderr); time.sleep(1)
