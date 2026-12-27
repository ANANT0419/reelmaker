"""Mix for "Let the air out": voice, fire, air and a few heavy hits, all made here. The rule: weight comes from what is around a hit,
so each big one has a gap before it, and four moments are left empty: the dead fire, the two seats, the shut box, and "the box holds".
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter,butter,sosfilt
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts']+[J['dur']];T=J['dur']
bare=lambda q:re.sub(r'[^a-z0-9]','',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
cut=lambda t:min(range(len(C)-1),key=lambda k:abs(C[k]-t))
N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
rng=np.random.default_rng(11);P=S.place
def noise(n,a,b):x=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),rng.normal(0,1,n));return x/np.abs(x).max()
def tim(d):return np.arange(int(d*SR))/SR
def env(a,b,i=.06,o=.1):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
def ramp(*p):return np.interp(tt,[q[0] for q in p],[q[1] for q in p])
def slam(d=2.6,f0=95,f1=34,body=1.):            # something of many tons: a short crack, a falling low note, a long tail
    t=tim(d);f=f1+(f0-f1)*np.exp(-t*13);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.6)*1.0
    x+=np.sin(2*np.pi*np.cumsum(f*2.02)/SR)*np.exp(-t*5)*.35+S.lowpass(noise(len(t),50,900),380)*np.exp(-t*4.5)*2.2*body+noise(len(t),900,5200)*np.exp(-t*34)*.35*body
    return np.tanh(x*1.5)*.8
def iron(f=88,d=2.2,a=2.4):                      # steel plate ringing
    t=tim(d);return sum(k*np.sin(2*np.pi*f*q*t+q)*np.exp(-t*a*(1+q*.22)) for q,k in((1,.8),(1.73,.6),(2.41,.5),(3.62,.35),(5.1,.2)))*.45
def breath(out=False,d=1.15):                    # through a mask
    t=tim(d);x=noise(len(t),*((260,1100) if out else (700,2700)))*np.sin(np.pi*np.clip(t/d,0,1)**(.7 if out else 1.25))**1.6
    return x*(.8 if out else 1)+(S.lowpass(noise(len(t),80,500),240)*np.sin(np.pi*t/d)**2*.9 if out else 0)
def click(f=1500,d=.12):t=tim(d);return np.sin(2*np.pi*f*t)*np.exp(-t*60)*.6+noise(len(t),900,6500)*np.exp(-t*95)
def flare(d=1.6):                                # fire taking a breath in, then roaring
    t=tim(d);return S.lowpass(noise(len(t),50,1500),700)*(np.clip(t/.16,0,1)**2*np.exp(-np.clip(t-.16,0,9)*2.0))*2.6
fx=np.zeros(N);bed=np.zeros(N)
FI=w(0,'fire')-.06;VT=w(6,'air')-.10;VS=w(6,'let')-.02;STR=w(18)-.05;TH=w(23,'kill')-.06;SL=w(25,'box')+.10;EE=w(33)-.05;HO=w(34,'holds');Q0=w(20)-.17;Q1=w(21)-.05
# the fire: a low roar, a hiss and crackles; g = how loud, over time
roar=S.lowpass(noise(N,35,420),300);roar/=np.abs(roar).max();roar*=.72+.2*np.sin(2*np.pi*.9*tt)+.12*np.sin(2*np.pi*2.3*tt+1)
hiss=noise(N,1400,6000)*(.6+.4*np.sin(2*np.pi*1.7*tt+2))
cr=np.zeros(N)
for t0 in np.cumsum(rng.exponential(.085,int(T/.085*1.1))):
    if t0<T-.1:t=tim(.03);P(cr,noise(len(t),700+1500*rng.random(),4500+3000*rng.random())*np.exp(-t*160),t0,-4-20*rng.random())
cut_=lambda i,s=None:cut(w(i,s)-.05)
def seg(k):return C[k],C[k+1]
g=np.zeros(N)
def on(a,b,p,q=None,i=.02,o=.05):
    global g;q=p if q is None else q;g+=env(a,b,i,o)*np.interp(tt,[a,b],[p,q])
on(0,FI,.16,.24);on(FI,w(1)-.05,1.0)
on(w(2)-.05,w(3)-.05,.13);on(w(3)-.05,w(4)-.05,.62,.45);on(w(7)-.05,w(8)-.05,.35)
a=w(9)-.05;b=w(10)-.05;d=w(9,'flames')-.1;g+=env(a,b,.03,.1)*ramp((0,.75),(d,.75),(b-.35,.05),(T,.05))
on(w(15,'feeds')-.08,w(16)-.05,.12,.9)
on(w(16)-.05,w(17)-.05,.10);on(w(17)-.05,STR,.10,.45);on(STR,w(19)-.05,1.15,1.0,.01,.05)
on(w(22)-.05,w(23)-.05,.42);on(w(23)-.05,w(24)-.05,.5);on(w(24)-.05,w(25)-.05,.85);on(w(25)-.05,SL,.75,.7,.02,.012);on(SL,w(26)-.05,.05)
on(w(26)-.05,w(27)-.05,.16)
on(w(32)-.05,EE,.05,.35);on(EE,w(34)-.05,1.2,1.1,.01,.02);g+=env(w(34)-.05,T,.02,.3)*ramp((0,.34),(HO-.2,.30),(HO,.10),(HO+1.4,0),(T,0))
bed+=roar*.40*g+hiss*.030*g+cr*.20*np.clip(g*1.6,0,1)
ember=env(w(10)-.05,w(12)-.05,.3,.05);bed+=cr*.13*ember
# outside air, and the hum of the cockpit
gust=.75+.2*np.sin(2*np.pi*.23*tt)+.1*np.sin(2*np.pi*.61*tt+1);wind=noise(N,200,1300)*gust;low=S.lowpass(noise(N,60,420),260);low/=np.abs(low).max()
for i,k in((1,.05),(8,.035),(13,.035),(15,.075),(19,.05),(32,.05)):a,b=seg(cut_(i));bed+=wind*k*env(a-.02,b+.02,.05,.05)+low*k*1.2*env(a-.02,b+.02,.05,.05)
for i,k in((2,.05),(5,.06),(12,.06),(14,.09),(31,.10)):a,b=seg(cut_(i));bed+=low*k*env(a-.02,b+.02,.05,.05)
a,b=seg(cut_(4));bed+=low*.05*env(a,b,.05,.05);a,b=seg(cut_(6));bed+=low*.05*env(a,VS,.05,.05)
bed+=low*.05*env(w(26)-.05,w(30)-.05,.05,.03)
# the vent: a blast, then a long hiss that runs out while half the air leaves
P(fx,slam(1.6,120,45,.8),VT+.05,-5);bed+=(noise(N,500,5200)*.26+roar*.35)*env(VT+.05,w(7)-.05,.015,.05)*np.exp(-np.clip(tt-VT,0,9)*.55)
a,b=seg(cut_(8));bed+=noise(N,700,4200)*.055*env(a,b,.1,.2)*np.interp(tt,[a,b],[1,.25])
# hits
P(fx,slam(2.4,105,36),FI,-1);P(fx,flare(1.7),FI,-6)
P(fx,click(1100),w(4,'one')-.05,-10);P(fx,click(700),w(4,'one')+.16,-13)
P(fx,click(500,.2),w(5)-.03,-9)
P(fx,click(900,.2),VS+.09,-3);P(fx,S.thud(.3),VS+.09,-9)
P(fx,flare(1.5),w(15,'fire')-.05,-9)
P(fx,slam(2.8,110,33),STR,0);P(fx,flare(1.9),STR,-3)
P(fx,slam(.9,150,58,1.3),TH,-4);P(fx,iron(310,1.3,4),TH,-15)
P(fx,slam(3.4,120,30,1.2),SL,2);P(fx,iron(82,2.8,1.9),SL,-7);P(fx,click(260,.3),SL,-6)
for n,i in enumerate((27,28,29)):P(fx,slam(1.9,82,36,.45),w(i)-.06,-6+2*n);P(fx,click(1900,.1),w(i)-.06,-16)
P(fx,slam(2.6,110,33),EE,-1);P(fx,flare(1.9),EE,-4)
# the box under load: slow knocks from inside, fewer and fewer
for q,k in((.10,-8),(.50,-9)):P(fx,slam(1.0,90,48,.5),w(34)-.05+q,k-3);P(fx,iron(120,.9,5),w(34)-.05+q,k-12)
for q,k in((1.15,-14),(1.9,-20)):P(fx,slam(.8,80,46,.4),HO+q,k)
# cells letting go, one after another
b0=w(21,'batteries')-.12
for n in range(14):
    x=b0+.22*n+.15*rng.random()
    if x<w(22)-.3:t=tim(.5);P(fx,noise(len(t),1500,8000)*np.exp(-t*8)*np.clip(t/.004,0,1),x,-15+min(n,6)*.6);P(fx,click(420,.08),x,-14)
bed+=noise(N,1800,7500)*.06*env(b0,w(22)-.05,.1,.04)*np.interp(tt,[b0,w(22)],[.3,1])
# breath through the mask
for i,o in((5,((.30,0),)),(12,((-.1,0),(1.05,1))),(14,((.15,0),(1.1,1))),(31,((.10,0),(1.25,1)))):
    for q,e in o:
        x=w(i)+q
        if x>0:P(fx,breath(bool(e)),x,-15 if i!=5 else -12)
# music: one low chord that tightens towards the slam, nothing in the empty moments, a warm chord at the end
dr=(np.sin(2*np.pi*55*tt)+.55*np.sin(2*np.pi*82.4*tt+.6*np.sin(2*np.pi*.13*tt))+.30*np.sin(2*np.pi*110*tt+1)+.16*np.sin(2*np.pi*130.8*tt+.8*np.sin(2*np.pi*.19*tt)))*.05
m=dr*ramp((0,0),(w(1)-.05,0),(w(1)+.6,.7),(w(4),.6),(VS,.9),(VS+.1,0),(w(7),0),(w(7)+.4,.6),(w(9),.5),(w(10)-.3,0),(w(12)-.05,0),(w(12)+1,.7),(w(15),1.0),(STR-.05,1.35),(STR,0),(w(19)-.05,0),(w(19)+.8,.6),(Q0-.02,.6),(Q0+.05,0),(w(22),0),(w(22)+1.2,.8),(SL-.06,1.7),(SL-.01,0),(w(26),0),(w(26)+.4,.7),(w(30)-.1,1.1),(w(30)-.02,0),(w(31),0),(w(31)+.8,.8),(EE,1.4),(HO-.1,.9),(HO+.3,.7),(HO+.9,0),(T,0))
m+=S.pad(T)*.085*env(w(35)-.5,T,1.3,.9)
hp=butter(2,28,'high',fs=SR,output='sos')
sp=np.abs(v);sp=lfilter([.0008],[1,-.9992],sp);k=np.clip(sp/.12,0,1)
hush=1-env(Q0,Q1,.05,.04)                                        # two seats: nothing at all
hush*=1-.93*env(w(30)-.02,w(31)-.05,.03,.05)                      # the shut box
bed*=1-.75*env(HO+1.3,w(35)-.3,.4,.3)
outdoor=wind*.02*env(w(35)-.1,T,.8,.8)
x=v+(m+bed)*hush*(1-.50*k)+sosfilt(hp,fx)*(1-.42*k)*hush+outdoor
x=x*(1-.9*env(SL-.20,SL-.005,.05,.004)*(np.abs(v)<.02))           # the air goes out of the room just before the door lands
f=int(.35*SR);x[-f:]*=np.linspace(1,0,f);sf.write(sys.argv[1],np.tanh(x),SR);print(round(T,2),'s')
