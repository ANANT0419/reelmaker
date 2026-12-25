"""Mix: voice + the project's own synthesised music and effects (reelmaker/score.py). python sound.py out.wav voice.wav timeline.json"""
import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/reelmaker')
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
tl=json.load(open(sys.argv[3]));wd=lambda i,w:next(q[1] for q in tl[i]['words'] if q[0].lower().startswith(w))
C=[0,wd(0,'and')-.16,wd(0,'still')-.3,tl[1]['s'],wd(1,'pushed')-.12,tl[2]['s']-.03,tl[3]['s']-.03,tl[4]['s']-.03,tl[5]['s']-.02,tl[5]['e']+.45]   # same rule as bell.js
T=C[9];PP=min(.66,(C[6]-C[5]-.3)/3)
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,int(T*SR)-len(v))))[:int(T*SR)]
v=v/np.abs(v).max()*.82
m=S.pulse(T,[C[1],C[7]],bpm=112)*.13+S.pad(T)*.045
env=np.abs(v);env=lfilter([.0006],[1,-.9994],env);m*=1-.45*np.clip(env/.12,0,1)
fx=np.zeros(len(v));P=S.place
P(fx,S.boom(1.6),0,-13)
for c in(C[1],C[4],C[7]):P(fx,S.whoosh(.5),c-.22,-15)
for c in(C[2],C[3],C[5],C[6],C[8]):P(fx,S.whoosh(.34),c-.15,-21)
P(fx,S.thud(),.38,-15)
n=np.random.default_rng(1).normal(0,1,int(2.3*SR));P(fx,S.lowpass(n,160)*np.hanning(len(n)),.1,2)      # low rumble as it turns
def clank():
    t=np.arange(int(.22*SR))/SR;return sum(a*np.sin(2*np.pi*f*t) for f,a in((410,.5),(873,.35),(1610,.2)))*np.exp(-t*26)+np.random.default_rng(4).normal(0,1,len(t))*np.exp(-t*140)*.25
for c in(C[4]+.3,C[4]+1.08,C[4]+1.86,.9,1.68):
    if c<3 or c<C[5]:P(fx,clank(),c,-17 if c>3 else -26)
for i in range(3):P(fx,clank(),C[5]+.25+i*PP+.2,-13);P(fx,S.thud(.3),C[5]+.25+i*PP+.22,-16)
P(fx,S.pop(),C[5]+.38,-16)
for i in range(3):P(fx,S.pop(),C[6]+.25+i*.28,-17)
for i in range(18):P(fx,S.tick(.05),C[7]+.12+1.7*(i/18)**.9,-27)
P(fx,S.pop(),C[7]+1.77,-17)
t=np.arange(int(1.25*SR))/SR;ring=(np.sin(2*np.pi*1318*t)+.8*np.sin(2*np.pi*1661*t)+.3*np.sin(2*np.pi*2990*t))*(.55+.45*np.sign(np.sin(2*np.pi*21*t)))*np.minimum(1,t*60)*np.minimum(1,(1.25-t)*9)
P(fx,ring,C[8]+.02,-29)
x=v+m+fx;f=int(.25*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*1.05)/1.02;sf.write(sys.argv[1],x,SR)
