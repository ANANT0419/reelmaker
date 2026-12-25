"""Mix: voice + the project's own synthesised music and effects (reelmaker/score.py). python sound.py out.wav voice.wav"""
import sys,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/reelmaker')
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
T=15.45;v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,int(T*SR)-len(v))))[:int(T*SR)]
v=v/np.abs(v).max()*.82
m=S.pulse(T,[2.66,11.28],bpm=112)*.13+S.pad(T)*.045
env=np.abs(v);env=lfilter([.0006],[1,-.9994],env);m*=1-.45*np.clip(env/.12,0,1)
fx=np.zeros(len(v));P=S.place
P(fx,S.boom(1.6),0,-13)
for c in(2.5,5.66,11.28):P(fx,S.whoosh(.5),c-.22,-15)
for c in(3.5,4.6,7.3,9.4,13.66):P(fx,S.whoosh(.34),c-.15,-21)
P(fx,S.thud(),.38,-15)
n=np.random.default_rng(1).normal(0,1,int(2.3*SR));P(fx,S.lowpass(n,160)*np.hanning(len(n)),.1,2)      # low rumble as it turns
def clank():
    t=np.arange(int(.22*SR))/SR;return sum(a*np.sin(2*np.pi*f*t) for f,a in((410,.5),(873,.35),(1610,.2)))*np.exp(-t*26)+np.random.default_rng(4).normal(0,1,len(t))*np.exp(-t*140)*.25
for c in(5.85,6.63,.9,1.68):P(fx,clank(),c,-17 if c>3 else -26)
for i in range(3):P(fx,clank(),7.3+.25+i*.62+.2,-13);P(fx,S.thud(.3),7.3+.25+i*.62+.22,-16)
P(fx,S.pop(),7.68,-16)
for i in range(3):P(fx,S.pop(),9.4+.25+i*.28,-17)
for i in range(18):P(fx,S.tick(.05),11.42+1.7*(i/18)**.9,-27)
P(fx,S.pop(),13.05,-17)
t=np.arange(int(1.25*SR))/SR;ring=(np.sin(2*np.pi*1318*t)+.8*np.sin(2*np.pi*1661*t)+.3*np.sin(2*np.pi*2990*t))*(.55+.45*np.sign(np.sin(2*np.pi*21*t)))*np.minimum(1,t*60)*np.minimum(1,(1.25-t)*9)
P(fx,ring,13.68,-29)
x=v+m+fx;f=int(.25*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*1.05)/1.02;sf.write(sys.argv[1],x,SR)
