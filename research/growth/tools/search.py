import sys, json, urllib.parse
sys.path.insert(0, sys.argv[0].rsplit('/',1)[0])
from yt import get, initial, walk, txt
q=sys.argv[1]
h=get("https://www.youtube.com/results?search_query="+urllib.parse.quote(q))
d=initial(h) or {}
for v in walk(d,'videoRenderer',[]):
    ch=walk(v.get('ownerText',{}),'canonicalBaseUrl',[])
    print(json.dumps({'id':v.get('videoId'),'title':txt(v.get('title')),'ch':ch[0] if ch else txt(v.get('ownerText')),'views':txt(v.get('viewCountText')),'age':txt(v.get('publishedTimeText')),'len':txt(v.get('lengthText'))}))
for it in walk(d,'shortsLockupViewModel',[]):
    e=walk(it,'reelWatchEndpoint',[]); om=it.get('overlayMetadata',{})
    print(json.dumps({'id':e[0].get('videoId') if e else None,'title':om.get('primaryText',{}).get('content'),'views':om.get('secondaryText',{}).get('content'),'short':1}))
