import sys, json, time
sys.path.insert(0, sys.argv[0].rsplit('/',1)[0])
from chan import channel
from yt import short
out=open(sys.argv[1],'a'); N=int(sys.argv[2])
for h in sys.argv[3:]:
    try: c=channel(h)
    except Exception as e: print('ERR',h,e,file=sys.stderr); continue
    meta={'handle':h,'subs':c['subs'],'videos':c['videos']}
    for it in c['items'][:N]:
        try: r=short(it['id'])
        except Exception as e: r={'id':it['id'],'err':str(e)}
        r['title']=r.get('title') or it['title']; r['ch']=h; r['subs']=c['subs']
        out.write(json.dumps(r)+'\n'); out.flush(); time.sleep(1.5)
