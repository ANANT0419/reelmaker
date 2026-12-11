import sys,json,re,statistics,time
sys.path.insert(0,'/home/user/reelmaker/research/growth/tools')
from yt import get,initial,walk
M={'thousand':1e3,'million':1e6,'billion':1e9,'':1}
def channel(h):
    html=get(f"https://www.youtube.com/{h}/shorts"); d=initial(html) or {}
    items=[]
    for it in walk(d,'shortsLockupViewModel',[]):
        e=walk(it,'reelWatchEndpoint',[]); a=it.get('accessibilityText','')
        m=re.search(r'^(.*), ([\d.,]+)\s*(thousand|million|billion)? views',a)
        if m: items.append({'id':e[0].get('videoId') if e else None,'title':m.group(1),'v':float(m.group(2).replace(',',''))*M[m.group(3) or '']})
    subs=re.findall(r'([0-9.,]+[KM]? subscribers)',html)
    return {'handle':h,'subs':subs[0] if subs else None,'items':items}
out=open('chans.jsonl','a')
for h in sys.argv[1:]:
    try: c=channel(h)
    except Exception as e: print(h,'ERR',e); continue
    vs=[i['v'] for i in c['items']]; med=statistics.median(vs) if vs else 0
    c['median']=med; out.write(json.dumps(c)+'\n')
    print(f"{h:24} {c['subs']} n={len(vs)} median={med:,.0f}")
    for i in sorted(c['items'],key=lambda i:-i['v'])[:7]:
        print(f"   {i['v']/med if med else 0:5.1f}x {i['v']:>12,.0f} | {i['title'][:90]}")
    time.sleep(1)
