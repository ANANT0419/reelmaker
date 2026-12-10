# list a channel's shorts from the public /shorts page (first page only), plus subscriber text
import re, json, sys
sys.path.insert(0, sys.argv[0].rsplit('/',1)[0])
from yt import get, initial, walk, txt
def channel(handle):
    h=get(f"https://www.youtube.com/{handle}/shorts")
    d=initial(h) or {}
    items=[]
    for it in walk(d,'shortsLockupViewModel',[]):
        e=walk(it,'reelWatchEndpoint',[])
        om=it.get('overlayMetadata',{})
        items.append({'id':e[0].get('videoId') if e else None,'title':om.get('primaryText',{}).get('content'),'views':om.get('secondaryText',{}).get('content')})
    subs=re.findall(r'([0-9.,]+[KM]? subscribers)',h)
    vids=re.findall(r'([0-9.,]+[KM]? videos)',h)
    return {'handle':handle,'subs':subs[0] if subs else None,'videos':vids[0] if vids else None,'items':items}
if __name__=='__main__':
    print(json.dumps(channel(sys.argv[1])))
