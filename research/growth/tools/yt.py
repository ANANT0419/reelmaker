import re, json, sys, urllib.request, time
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36","Accept-Language":"en-US,en;q=0.9"}
def get(url):
    req=urllib.request.Request(url,headers=UA)
    return urllib.request.urlopen(req,timeout=30).read().decode('utf-8','replace')
def initial(h):
    m=re.search(r'var ytInitialData = (\{.*?\});</script>',h,re.S)
    return json.loads(m.group(1)) if m else None
def walk(o,key,out):
    if isinstance(o,dict):
        for k,v in o.items():
            if k==key: out.append(v)
            walk(v,key,out)
    elif isinstance(o,list):
        for v in o: walk(v,key,out)
    return out
def txt(o):
    if o is None: return None
    if isinstance(o,str): return o
    if 'simpleText' in o: return o['simpleText']
    if 'runs' in o: return ''.join(r.get('text','') for r in o['runs'])
    if 'content' in o: return o['content']
    return json.dumps(o)[:100]
def short(vid):
    h=get(f"https://www.youtube.com/shorts/{vid}")
    d=initial(h); r={'id':vid}
    if not d: return r
    v=walk(d,'viewCountFactoidRenderer',[])
    if v:
        f=v[0].get('factoid',{}).get('factoidRenderer',{})
        r['views']=txt(f.get('value')); 
    u=walk(d,'uploadTimeFactoidRenderer',[])
    if u:
        f=u[0].get('factoid',{}).get('factoidRenderer',{})
        r['date']=(txt(f.get('value')) or '')+' '+(txt(f.get('label')) or '')
    fs=walk(d,'factoidRenderer',[])
    r['factoids']=[(txt(f.get('value')),txt(f.get('label'))) for f in fs]
    hd=walk(d,'reelPlayerHeaderRenderer',[])
    if hd:
        lab=hd[0].get('accessibility',{}).get('accessibilityData',{}).get('label','')
        r['age']=txt(hd[0].get('timestampText'))
        m=re.match(r'(.*) (@\S+) (.*)$',lab)
        if m: r['title'],r['channel']=m.group(1),m.group(2)
    
    lk=re.findall(r'"accessibilityText":"([0-9,.KM]+) likes',h); r['likes']=lk[0] if lk else None
    ev=re.findall(r"\"([0-9,]+) views\"",h); r["views_exact"]=ev[0] if ev else None
    cm=re.findall(r'"([0-9,.KM]+) comments?"',h); r['comments']=cm[0] if cm else None
    return r
if __name__=='__main__':
    for vid in sys.argv[1:]:
        try: print(json.dumps(short(vid)))
        except Exception as e: print(json.dumps({'id':vid,'err':str(e)}))
        time.sleep(1.5)
