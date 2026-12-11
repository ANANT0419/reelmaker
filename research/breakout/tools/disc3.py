import sys, json, time, re, urllib.parse
sys.path.insert(0, sys.argv[0].rsplit('/',1)[0])
from yt import get, initial, walk
qs=[l.strip() for l in open(sys.argv[1]) if l.strip()]
out=open(sys.argv[2],'w'); seen=set()
M={'thousand':1e3,'million':1e6,'billion':1e9}
for q in qs:
    for sp in ["", "&sp=EgIIBA%253D%253D"]:
        try: d=initial(get("https://www.youtube.com/results?search_query="+urllib.parse.quote(q)+sp)) or {}
        except Exception as e: print('ERR',q,e,file=sys.stderr); continue
        for it in walk(d,'shortsLockupViewModel',[]):
            e=walk(it,'reelWatchEndpoint',[]); vid=e[0].get('videoId') if e else None
            a=it.get('accessibilityText','')
            if not vid or vid in seen: continue
            seen.add(vid)
            m=re.search(r', ([\d.,]+)\s*(thousand|million|billion)? views?, (.*?) - play Short',a)
            v=None; age=None
            if m:
                v=float(m.group(1).replace(',',''))*M.get(m.group(2),1); age=m.group(3)
            out.write(json.dumps({'id':vid,'q':q,'recent':bool(sp),'title':a.split(', ')[0] if m is None else a[:m.start()],'views':v,'age':age})+'\n')
        out.flush(); time.sleep(1)
