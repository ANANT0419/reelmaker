import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/reelmaker')
from reelmaker import voice
from pathlib import Path
L=["This eleven-thousand-ton building is turning, and everyone inside is still working.","It sits on rollers, pushed by hand-pumped jacks.","Each pump moves it three-eighths of an inch.","The pipes and phone lines bend with it.","A month later, it had turned ninety degrees.","And the phones never stopped."]
gaps=[.08,.08,.1,.1,.08,.4]
out=[np.zeros(int(.1*24000),dtype='float32')];t=.1;tl=[]
for i,(s,g) in enumerate(zip(L,gaps)):
    d,w=voice.speak(s,Path(f'/tmp/t3/v{i}.wav'),speed=1.25)
    a,sr=sf.read(f'/tmp/t3/v{i}.wav',dtype='float32'); a=a[:len(a)-int(.18*sr)]
    tl.append(dict(s=round(t,3),e=round(t+len(a)/sr,3),text=s,words=[[x,round(t+b,3),round(t+c,3)] for x,b,c in w])); out+=[a,np.zeros(int(g*sr),dtype='float32')]; t+=len(a)/sr+g
sf.write('/tmp/t3/voice.wav',np.concatenate(out),24000); json.dump(tl,open('/tmp/t3/tl.json','w'))
for x in tl: print(x['s'],x['e'],x['text'])
print('total',t)
# energy gaps for word alignment check
