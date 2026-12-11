import sys, json, subprocess, time
sys.path.insert(0, sys.argv[0].rsplit('/',1)[0])
from yt import short
h=sys.argv[1]; cap=int(sys.argv[2])
lst=subprocess.run(['yt-dlp','--flat-playlist','--print','%(id)s|%(title)s',f'https://www.youtube.com/{h}/shorts'],capture_output=True,text=True).stdout.splitlines()
ids=[l.split('|',1) for l in lst if '|' in l]
if len(ids)>cap: ids=ids[-(cap//2):]+ids[:cap//2]
for vid,title in ids:
    try: s=short(vid)
    except Exception as e: s={'err':str(e)}
    f=dict((b,a) for a,b in s.get('factoids',[]) if b)
    yr=[b for a,b in s.get('factoids',[]) if b and b.isdigit()]
    md=[a for a,b in s.get('factoids',[]) if b and b.isdigit()]
    print(json.dumps({'id':vid,'title':title,'ch':h,'n_total':len(lst),'views':(s.get('views_exact') or 'NA').replace(',',''),'likes':(s.get('likes') or 'NA').replace(',',''),'date':(md[0]+' '+yr[0]) if yr else s.get('age'),'age':s.get('age')}),flush=True)
    time.sleep(1.2)
