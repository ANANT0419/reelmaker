import sys, json, time, urllib.parse
sys.path.insert(0, sys.argv[0].rsplit('/',1)[0])
from yt import get, initial, walk, short
qs=["ancient temple history shorts","indian temple history shorts","temple carved from one rock shorts","hindu temple facts shorts","oldest temple shorts","history older than you think shorts","ancient wonders shorts","mythology temple story shorts","angkor wat history shorts","jagannath puri temple shorts","konark sun temple shorts","brihadeeswarar temple shorts","egypt temple history shorts","cathedral history shorts"]
seen=set(); out=open(sys.argv[1],'a')
for q in qs:
    try: d=initial(get("https://www.youtube.com/results?search_query="+urllib.parse.quote(q))) or {}
    except Exception as e: print('ERR',q,e,file=sys.stderr); continue
    ids=[]
    for it in walk(d,'shortsLockupViewModel',[]):
        e=walk(it,'reelWatchEndpoint',[])
        if e and e[0].get('videoId') not in seen: ids.append(e[0]['videoId']); seen.add(e[0]['videoId'])
    for vid in ids[:18]:
        try: r=short(vid); r['q']=q; out.write(json.dumps(r)+'\n'); out.flush()
        except Exception as e: print('ERR',vid,e,file=sys.stderr)
        time.sleep(1.2)
