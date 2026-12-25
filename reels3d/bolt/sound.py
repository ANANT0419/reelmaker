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
op,hold,eight,scale,up,bang,fall,spring,snap,stuck,nutc,bars,weak,link,twelve,back,out,lift=C
m=S.pulse(T,[eight,bang,snap,stuck,link,out],bpm=112)*.115+S.pad(T)*.05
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
lit=w(3)-.05+.35
fx+=rum*(.34*env(lit,bang,.25,.05)+.6*env(lift-.02,T,.05,.5)+.2*env(w(19,'dragged')-.1,nutc,.2)+.14*env(back,out,.4))
fx+=jet*(.085*env(lit,eight,.1)+.05*env(eight,scale)+.012*env(scale,up)+.065*env(up,bang,.1,.03)+.2*env(lift-.02,T,.04,.5))
wind=band(N,300,900);fx+=wind*.02*env(0,lit)
P(fx,S.whoosh(1.4),w(0,'holding')-.1,-14);P(fx,ring(420,.8),.02,-20);P(fx,S.boom(1.6),w(0,'space'),-13)
P(fx,S.boom(1.8),lit,-9);stamp(w(1,'fifth')-.02);stamp(w(2,'hold')-.02)
P(fx,creak(1.1),w(3,'leans')-.3,-17);P(fx,creak(.8),w(3,'pulling'),-18)
for i in range(8):P(fx,ring(300+30*i,.35,11),eight+i*.1+.02,-17)
stamp(w(4,'three'));P(fx,creak(.6),scale+.05,-19);P(fx,S.thud(.5),scale+.7,-10)
P(fx,creak(.9),up+.1,-19)
for i in(7,8,9):stamp(w(i))
P(fx,S.riser(1.1),bang-1.1,-20);b=bang+.08
def blast(a,g=0):P(fx,S.boom(2.0),a,-6+g);P(fx,S.thud(.6),a,-6+g);P(fx,ring(260,1.3,4),a+.01,-13+g)
blast(b);P(fx,ring(520,.6),w(11,'split')-.05,-15);P(fx,S.whoosh(.5),w(12)-.1,-18);stamp(w(12,'ten')-.05)
f0,f1=w(13)+.07,w(13,'tie')-.02
for i in range(6):P(fx,S.tick(.06),f0+(f1-f0)*i/6,-12)
P(fx,S.whoosh(max(.4,f1-f0)),f0,-19);stamp(f1)
P(fx,S.whoosh(.6)[::-1],max(0,spring-.15),-14);P(fx,boing(.7),w(14,'spring')-.1,-15);P(fx,creak(.9),w(15)+.1,-17);stamp(w(15,'stretched')-.05)
sn=w(16,'snap')-.02;blast(sn,-2);P(fx,boing(1.0),sn,-9);P(fx,S.whoosh(.6),w(16,'shoot')-.1,-13);sb=w(16,'sand')-.12;P(fx,S.thud(.7),sb,-5);P(fx,sandfx(.8),sb,-11);P(fx,S.pop(),w(17),-15)
stamp(w(18,'didn')-.05);P(fx,ring(180,.5,9),w(18,'bolt'),-13);pi=w(19,'pinched');P(fx,ring(210,.7,7),pi,-11);dr=w(19,'dragged')-.1
fx+=band(N,1500,6500)*(.5+.5*np.sign(np.sin(2*np.pi*31*tt)))*.10*env(dr,dr+1.0,.08,.35);P(fx,creak(1.0),dr,-14)
L1,L2=w(21,'one')+.05,w(22,'thousandth');P(fx,S.pop(),w(20),-15)
blast(L1,-4);stamp(w(21,'late')-.02)
for i in range(1,7):P(fx,S.tick(.06),w(22)+(L2-w(22))*i/7,-13)
blast(L2,-6)
for a in(w(23)+.35,w(23,'that')-.1):P(fx,S.whoosh(.45),a,-16)
P(fx,S.pop(),w(23,'that')+.25,-13);P(fx,creak(.8),weak+.05,-17);stamp(w(24,'kick')-.12)
stamp(w(25,'two'));k=w(25,'nasa')+.05;P(fx,S.whoosh(.5),k,-16);bo=w(25,'charges')+.12;blast(bo,-2)
d=(w(27,'stuck')-twelve-.02)/12.5
for i in range(12):P(fx,S.pop(),twelve+.08+i*d,-14);P(fx,S.whoosh(.3),twelve+.02+i*d,-22)
stamp(w(27,'stuck')-.1);stamp(w(30,'hold')-.03);P(fx,S.pop(),w(29,'you'),-15)
g0=w(31)+.05;blast(g0);P(fx,boing(.7),g0,-13);P(fx,S.thud(.7),g0+.42,-6);P(fx,sandfx(.7),g0+.42,-12);stamp(g0+.43)
P(fx,S.boom(2.4),lift,-5)
for c in(eight,scale,up,fall,stuck,nutc,bars,weak,link,twelve,back,out):P(fx,S.whoosh(.35),max(0,c-.16),-20)
sp=np.abs(v);sp=lfilter([.0006],[1,-.9994],sp);duck=1-.55*np.clip(sp/.12,0,1);x=v+(m+fx)*duck
f=int(.25*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*1.05)/1.02;sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
