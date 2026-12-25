import re,json,urllib.request,urllib.parse,sys,time
Q=sys.argv[1:]
for q in Q:
  # EgIQCQ%3D%3D = shorts filter
  u="https://www.youtube.com/results?hl=en&gl=US&search_query="+urllib.parse.quote(q+" #shorts")
  h=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/140 Safari/537.36','Cookie':'SOCS=CAI'}),timeout=40).read().decode()
  m=re.search(r'var ytInitialData = (\{.*?\});</script>',h,re.S); d=json.loads(m[1]); out={}
  def walk(o):
    if isinstance(o,dict):
      if 'shortsLockupViewModel' in o:
        s=o['shortsLockupViewModel'];a=s.get('accessibilityText','');out[s.get('entityId')]=('S',a[:110])
      if 'videoRenderer' in o:
        v=o['videoRenderer'];out[v.get('videoId')]=('L',v['title']['runs'][0]['text'][:75]+' | '+v.get('viewCountText',{}).get('simpleText','')+' '+v.get('lengthText',{}).get('simpleText',''))
      for v in o.values(): walk(v)
    elif isinstance(o,list):
      for v in o: walk(v)
  walk(d); print('\n##',q)
  for k,(a,b) in list(out.items())[:9]: print(a,b)
  pass
