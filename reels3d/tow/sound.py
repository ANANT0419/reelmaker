"""Mix for "Tow me home": voice, wind, engines and rope, all made here, and a little of the project's own synthesised music.
The rule: engines are what the story lacks, so they are heard only when they matter. Two real silences: after the rope goes
tight, and when the sea stops getting closer.   python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter,butter,sosfilt
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts']+[J['dur']];T=J['dur']
bare=lambda q:re.sub(r'[^a-z0-9]','',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
cut=lambda t:min(range(len(C)-1),key=lambda k:abs(C[k]-t))          # the shot that starts nearest to t
N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
rng=np.random.default_rng(5);P=S.place
def noise(n,a,b):x=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),rng.normal(0,1,n));return x/np.abs(x).max()
def tim(d):return np.arange(int(d*SR))/SR
def env(a,b,i=.06,o=.1):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
def ramp(*p):return np.interp(tt,[q[0] for q in p],[q[1] for q in p])
def clunk(f=190,d=.5):t=tim(d);return (sum(k*np.sin(2*np.pi*f*q*t)*np.exp(-t*a) for q,k,a in((1,.8,14),(2.31,.5,18),(3.9,.4,26),(6.2,.25,34)))+noise(len(t),400,5000)*np.exp(-t*60)*.8)*.6
def twang(d=1.3):                                   # a long rope pulled straight
    t=tim(d);f=62*(1+.35*np.exp(-t*9));p=2*np.pi*np.cumsum(f)/SR
    return (sum(np.sin(p*k)/k**.8*np.exp(-t*(3+k*1.1)) for k in range(1,10))*.35+noise(len(t),700,5000)*np.exp(-t*38)*.7)*np.clip(t/.002,0,1)
def whoosh(d=.7,a=250,b=2600):t=tim(d);return noise(len(t),a,b)*np.sin(np.pi*t/d)**2
def flap(d=.5):t=tim(d);return noise(len(t),250,2200)*np.maximum(0,np.sin(2*np.pi*11*t))**4*np.sin(np.pi*t/d)
def chirp():t=tim(.5);return (np.sign(np.sin(2*np.pi*np.cumsum(1050-900*t)/SR))*.12+noise(len(t),900,5200))*np.exp(-t*11)*np.clip(t/.004,0,1)
def tap(f=900):t=tim(.1);return np.sin(2*np.pi*f*t)*np.exp(-t*70)*.7
fx=np.zeros(N);bed=np.zeros(N)
tight=w(12,'tight')+.03;still=w(13);stop=w(27,'stops')+.12;fly=w(28)
gust=.72+.2*np.sin(2*np.pi*.23*tt)+.12*np.sin(2*np.pi*.61*tt+1)
wind=noise(N,260,1500)*gust;low=S.lowpass(noise(N,90,520),330);low/=np.abs(low).max();hiss=noise(N,1800,6500)*gust
INSIDE={cut(w(0,'dead')),cut(w(1,'with')),cut(w(4)),cut(w(4,'another')),cut(w(7)),cut(w(13)),cut(w(19)),cut(w(20)),cut(w(27)),cut(w(33)),cut(w(36))}
MAP=cut(w(2));PHOTO={cut(w(31)),cut(w(31,'fighter'))};HAND=cut(w(11))
lvl=ramp((0,.7),(tight,.7),(still,.8),(w(22),1),(w(23),1.35),(w(26),1.45),(stop,1.2),(stop+.25,.12),(fly,.16),(fly+.5,.6),(w(34),.6),(T,.5))   # the fall is heard in the wind
for k in range(len(C)-1):
    e=env(C[k]-.02,C[k+1]+.02,.05,.05)
    if k==MAP:continue
    if k in INSIDE:bed+=e*low*.075
    elif k in PHOTO:bed+=e*wind*.012
    elif k==HAND:bed+=e*wind*.016
    else:bed+=e*(wind*.042+hiss*.008)
bed*=lvl
# hush: after the rope snaps tight there is one breath of nothing
hush=1-.95*env(tight+.55,still+.02,.18,.05);
# engines. ours run down in the first second; the other plane's are thin up high and full at ten thousand feet
def turbine(f,amp):
    p=2*np.pi*np.cumsum(f)/SR;return amp*(np.sin(p)*.35+.22*np.sin(p*2.02)+.12*np.sin(p*3.01)+S.lowpass(noise(N,60,900),420)*2.2)
f0=ramp((0,520),(1.6,90),(T,90));bed+=turbine(f0,.10*np.exp(-tt/.55)*env(0,2.4,.01,.6))
eng=ramp((C[cut(w(15))],0),(C[cut(w(15))]+.15,.35),(w(18)-.1,.35),(w(18),0),(w(24)-.05,0),(w(24)+.1,.45),(w(25),.5),(w(25,'harder'),1),(w(26),.8),(stop,.3),(stop+.2,0),(w(29)-.1,0),(w(29)+.15,.55),(w(30)-.05,.5),(w(30)+.1,0),(T,0))
ef=ramp((0,300),(w(18),300),(w(24),330),(w(25),350),(w(25,'harder')+.2,500),(T,500));bed+=turbine(ef,.042*eng)
q=w(4,'another');P(fx,S.lowpass(noise(int(1.9*SR),60,1400),700)*np.sin(np.pi*tim(1.9)/1.9)**1.5*1.6,q-.2,-13)   # it slides in over us
for i in range(4):P(fx,tap(650+60*i),w(0,'dead')+.02+i*.06,-15)
P(fx,clunk(140,.3),w(0,'dead')+.28,-15)
P(fx,S.thud(.3),w(2,'minutes')+.33,-11)
P(fx,flap(.9),w(5,'trailing'),-17);c=w(6,'catch')+.04;P(fx,clunk(),c,-5);P(fx,S.thud(.25),c,-11)
P(fx,twang(),tight,-3);P(fx,S.thud(.4),tight,-8)
P(fx,whoosh(1.3,200,3000),w(23)-.30,-9)
P(fx,S.thud(.3),stop,-15)
for i in range(3):P(fx,flap(.42),C[cut(w(33))]+.1+i*.5,-14)
g=w(34,'let')+.08;P(fx,clunk(230,.4),g,-6);P(fx,flap(.6),g+.1,-16)
td=w(36,'try')+.30;P(fx,chirp(),td,-9);P(fx,chirp(),td+.09,-13);P(fx,S.thud(.4),td+.02,-7);bed+=S.lowpass(noise(N,50,500),220)*1.1*env(td,T,.06,.3)*.10
# music: one low held note for the fall, gone at the stop; then a warm chord
drone=(np.sin(2*np.pi*73.4*tt)+.5*np.sin(2*np.pi*110*tt+.5*np.sin(2*np.pi*.2*tt))+.3*np.sin(2*np.pi*146.8*tt))*.045
m=drone*ramp((0,0),(still,0),(still+1.5,.6),(w(22),.7),(w(26),1.25),(stop-.05,1.25),(stop+.1,0),(T,0))
p=S.pad(T);m+=p*.075*(env(fly-.1,w(30)+.2,.9,.8)+.55*env(w(34),T,1,.4)+.45*env(w(4)-.2,w(7),.8,.8))
sp=np.abs(v);sp=lfilter([.0008],[1,-.9992],sp);k=np.clip(sp/.12,0,1);hp=butter(2,75,'high',fs=SR,output='sos');fx=sosfilt(hp,fx);m=sosfilt(hp,m)
x=v+(m+bed)*hush*(1-.45*k)+fx*(1-.45*k)
f=int(.10*SR);x[-f:]*=np.linspace(1,0,f);sf.write(sys.argv[1],np.tanh(x),SR);print(round(T,2),'s')
