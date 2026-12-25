"""Mix for "You Are The Bolt": voice, the project's own synthesised music, and engine, metal, spring and sand sounds made here.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter,butter,sosfilt
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts'];T=J['dur']
bare=lambda q:re.sub(r'[^a-z0-9]','',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
rng=np.random.default_rng(3)
def band(n,a,b):x=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),rng.normal(0,1,n));return x/np.abs(x).max()
def env(a,b,i=.1,o=.2):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
op,hold,prob,jam,nut,fall,spring,snap,nutc,half,bars,stuck,link,twelve,back,out,lift=C
steps=(prob,spring,nutc,link)                      # each new step of the story starts here
m=S.pulse(T,[prob,nut,spring,snap,nutc,stuck,link,out],bpm=112)*.115+S.pad(T)*.05
fx=np.zeros(N);P=S.place
def ring(f,d=.9,a=5):                              # struck steel
    t=np.arange(int(d*SR))/SR;return sum(k*np.sin(2*np.pi*f*q*t) for q,k in((1,1),(2.76,.6),(5.4,.35),(8.9,.18)))*np.exp(-t*a)*.5
def boing(d=.8):                                   # a big spring letting go
    t=np.arange(int(d*SR))/SR;f=150+240*np.exp(-t*5)+26*np.sin(2*np.pi*17*t)*np.exp(-t*3);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.5)
def creak(d=.7):
    t=np.arange(int(d*SR))/SR;return S.lowpass(np.sign(np.sin(2*np.pi*np.cumsum(58+34*np.sin(2*np.pi*.8*t)+9*np.sin(2*np.pi*6*t))/SR)),700)*np.sin(np.pi*t/d)
def sandfx(d=.6):
    n=int(d*SR);t=np.arange(n)/SR;return band(n,900,7000)*np.exp(-t*7)
def stamp(a):P(fx,S.boom(.9),a,-9);P(fx,S.thud(.35),a,-7)
rum=S.lowpass(rng.normal(0,1,N),150);rum/=np.abs(rum).max();jet=band(N,120,2600)*(.85+.15*np.sin(2*np.pi*13*tt))
lit=w(2)-.05+.12;bl=w(6,'blown')-.02
fx+=rum*(.22*env(lit,prob,.4,.3)+.2*env(w(5,'boosters')-.05,bl,.9,.05)+.6*env(lift-.02,T,.05,.5)+.2*env(w(22,'drag')-.1,link,.2)+.14*env(back,out,.4))
fx+=jet*(.05*env(lit,prob,.3)+.2*env(lift-.02,T,.04,.5))
fx+=band(N,300,900)*.02*env(0,lit)
def blast(a,g=0):P(fx,S.boom(2.0),a,-6+g);P(fx,S.thud(.6),a,-6+g);P(fx,ring(260,1.3,4),a+.01,-13+g)
for c in steps:P(fx,S.whoosh(.5),max(0,c-.2),-14);P(fx,S.boom(1.2),c+.02,-10)
P(fx,S.whoosh(1.6),w(1,'seven')-.3,-14);P(fx,ring(420,.8),.02,-20);P(fx,S.boom(1.6),w(1,'space'),-13)
for i in range(8):P(fx,ring(300+30*i,.35,11),w(1,'seven')-.1+i*.09,-18)
P(fx,S.boom(1.8),lit,-14);P(fx,creak(1.0),w(2,'leans')-.3,-16);P(fx,creak(.8),w(2,'hold')+.05,-19);stamp(w(2,'hold')-.02)
for q in(w(4)+.05,w(4,'foot')-.35,w(4,'foot')+.05):P(fx,S.pop(),q,-15)
j=w(5,'boosters')-.05;P(fx,creak(1.1),j+.75,-20);P(fx,S.thud(.5),w(5,'fire')+.35,-13);stamp(w(5,'fifth')-.02)
P(fx,S.pop(),w(6,'nut')-.05,-15);P(fx,S.riser(.9),bl-.9,-20);blast(bl);P(fx,ring(520,.6),bl+.1,-15);P(fx,S.whoosh(.5),w(6,'drop')-.35,-18);stamp(w(6,'drop')-.08)
P(fx,S.whoosh(.4),w(6,'lifts')-.25,-18)
f0,f1=w(7)+.05,w(8,'barely')+.12
for i in range(7):P(fx,S.tick(.06),f0+(f1-f0)*i/7,-12)
P(fx,S.whoosh(max(.4,f1-f0)),f0,-19);P(fx,S.pop(),f1,-14);stamp(f1+.22)
P(fx,creak(1.0),w(10,'stretch')-.1,-14);stamp(w(11,'only')-.03);g=w(12,'giant')-.1;P(fx,boing(.8),g,-12);stamp(g+.12)
nb,sn=w(13,'breaks')-.05,w(13,'snap')-.05;blast(nb,-3);P(fx,boing(1.0),sn,-8);stamp(sn);P(fx,S.whoosh(.6),w(13,'shoot')-.1,-12);sb=w(13,'sand')-.12;P(fx,S.thud(.7),sb,-5);P(fx,sandfx(.8),sb,-11);P(fx,S.pop(),w(14),-15)
c1=w(16,'two')-.1
for q in(c1,c1+.18,w(16,'each')-.35):P(fx,S.pop(),q,-14)
L1=w(17,'fires')+.02;blast(L1,-4);stamp(w(17,'late')-.02);P(fx,creak(.9),half+.1,-14)
t=np.arange(int(1.1*SR))/SR;P(fx,np.sin(2*np.pi*np.cumsum(420*np.exp(-t*1.7))/SR)*np.exp(-t*1.2)*.5,half+.4,-17);stamp(w(17,'wasted')-.08)
L2=w(19,'thousandth')
for i in range(1,8):P(fx,S.tick(.06),w(19)+(L2-w(19))*i/8,-13)
blast(L2+.35,-8);P(fx,S.whoosh(.6),w(20,'whole')-.25,-15)
stamp(w(21,'twenty')-.03);pi=w(22)+.05;P(fx,ring(210,.7,7),pi,-11);dr=w(22,'drag')-.1
fx+=band(N,1500,6500)*(.5+.5*np.sign(np.sin(2*np.pi*31*tt)))*.10*env(dr,dr+1.0,.08,.35);P(fx,creak(1.0),dr,-14)
P(fx,S.whoosh(.5),w(24,'link'),-15);P(fx,S.pop(),w(24,'link')+.45,-14);bo=w(24,'break')-.03;blast(bo,-2);stamp(bo)
d=(w(26,'stuck')-twelve-.02)/12.5
for i in range(12):P(fx,S.pop(),twelve+.08+i*d,-14);P(fx,S.whoosh(.3),twelve+.02+i*d,-22)
stamp(w(26,'stuck')-.1);stamp(w(28,'hold')-.03);P(fx,S.pop(),w(27),-15)
g0=w(29)+.07;blast(g0);P(fx,boing(.7),g0,-13);P(fx,S.thud(.7),g0+.42,-6);P(fx,sandfx(.7),g0+.42,-12);stamp(g0+.43)
P(fx,S.boom(2.4),lift,-5)
for c in(hold,jam,nut,fall,snap,half,bars,stuck,twelve,back,out):P(fx,S.whoosh(.35),max(0,c-.16),-20)
sp=np.abs(v);sp=lfilter([.0006],[1,-.9994],sp);duck=1-.55*np.clip(sp/.12,0,1);x=v+(m+fx)*duck
f=int(.25*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*1.05)/1.02;sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
