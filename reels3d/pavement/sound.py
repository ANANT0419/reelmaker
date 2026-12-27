"""Mix for "A pavement at 60 km/h": voice, belts, wind and only the sounds of what is on screen. The belts have a pitch that
follows their real speed, so the 17 second stop can be heard: everything winds down together, then nothing.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=S.SR
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts']+[J['dur']];T=J['dur'];E=J['ev'];assert len(C)==32,len(C)
bare=lambda q:re.sub(r'[^a-z0-9]','',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
end=lambda i:tl[i]['e'];N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
_g=np.ones(N);_m=lambda q:np.sqrt((v[int(q['s']*SR):int(q['e']*SR)]**2).mean());_r=np.median([_m(q) for q in tl])
for i,q in enumerate(tl):a=int(((tl[i-1]['e']+q['s'])/2 if i else 0)*SR);b=int(((q['e']+tl[i+1]['s'])/2 if i+1<len(tl) else T)*SR);_g[a:b]=np.clip((_r/_m(q))**.6,.6,1.7)
_k=int(.06*SR);v=v*np.convolve(np.pad(_g,_k,'edge'),np.ones(_k)/_k,'same')[_k:-_k]
rng=np.random.default_rng(4)
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,c):return sosfilt(butter(2,c,'low',fs=SR,output='sos'),x)
def noise(n,a,b):x=bp(rng.normal(0,1,n),a,b);return x/np.abs(x).max()
def tim(d):return np.arange(int(d*SR))/SR
def env(a,b,i=.06,o=.1):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
room=noise(int(1.4*SR),150,3800)*np.exp(-tim(1.4)*4.5)
def wet(x,g=.25):y=fftconvolve(np.concatenate([x,np.zeros(len(room))]),room)[:len(x)+len(room)];y/=np.abs(y).max()+1e-9;return np.concatenate([x,np.zeros(len(room))])+g*np.abs(x).max()*y
fx=np.zeros(N)
def P(x,at,db):
    i=int(at*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];fx[i:i+len(x)]+=x*10**(db/20)
def hit(f=52,d=1.1,snap=.5):t=tim(d);ph=2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t*28)))/SR;return np.sin(ph)*np.exp(-t*5.2)+.55*lp(rng.normal(0,1,len(t)),240)*np.exp(-t*9)+snap*noise(len(t),500,5200)*np.exp(-t*46)
def clang(f,d=.9,a=6):t=tim(d);return sum(k*np.sin(2*np.pi*f*q*t+q)*np.exp(-t*a*(1+q*.14)) for q,k in((1,.7),(1.62,.8),(2.41,.6),(3.77,.5)))*.4+noise(len(t),400,4200)*np.exp(-t*34)*.4
def step(b=1):t=tim(.2);return lp(rng.normal(0,1,len(t)),260)*2.4*np.exp(-t*36)*b+noise(len(t),700,3800)*np.exp(-t*60)*.35
def note(f,d=1.4):t=tim(d);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*9)+.18*np.sin(2*np.pi*f*2*t))*np.exp(-t*4.2)*np.clip(t/.004,0,1)
def whoosh(d=.5,a=300,b=2600):t=tim(d);return noise(len(t),a,b)*np.sin(np.pi*t/d)**2
def tick(f=2100):t=tim(.05);return np.sin(2*np.pi*f*t)*np.exp(-t*120)+.5*noise(len(t),2000,8000)*np.exp(-t*170)
# the belts: a motor note that follows the speed (km/h), with a roller rattle at the same rate
sp=np.zeros(N);gb=np.zeros(N);gw=np.zeros(N);gc=np.zeros(N);old=np.zeros(N);hall=np.zeros(N)
def seg(g,k,x,k2=None):a,b=C[k],C[(k2 or k)+1];g[(tt>=a)&(tt<b)]=x
#      shot: speed, belt level, wind, city
L=[(60,.5,.95,.5),(60,.75,.8,.4),(32,.35,.05,.8),(20,.3,0,.3),(30,.45,0,.35),(10,.5,.1,.8),(28,.6,.25,.6),(30,.5,.2,.5),(30,.5,.15,.35),(60,.6,1.,.5),(60,.45,.9,.4),(60,.45,1.,.3),(0,0,0,.0),(0,0,0,0),(0,0,0,0),(0,0,0,0),(60,.4,.08,.25),(35,.5,.1,.4),(35,.45,.05,.3),(35,.8,0,.12),(40,.8,.25,.1),(40,.8,.3,.08),(60,.75,.3,.1),(32,.35,0,.12),(35,.7,.0,.12),(35,.75,.05,.08),(60,.8,.25,.06),(35,.85,.1,.05),(35,.8,.1,.05),(0,0,0,.14),(0,0,0,.34)]
for k,(a,b,c,d) in enumerate(L):seg(sp,k,a);seg(gb,k,b);seg(gw,k,c);seg(gc,k,d)
seg(old,12,1,14);seg(hall,15,1)
BR,RS=E['brake'],E['rest'];fall=np.clip(1-(tt-BR)/(RS-BR),0,1);m=(tt>=C[24])&(tt<=C[29]);base=np.where(m,48,sp);sp=np.where(m,48*fall,sp)
s1=E['stop1'];q=(tt>=C[19])&(tt<C[20]);sp=np.where(q,35*np.clip(1-(tt-s1)/1.5,0,1),sp);gb=np.where(q,gb*np.clip(sp/12,0,1)**.5,gb)
wq=(tt>=E['glass'])&(tt<C[12]);gw=np.where(wq,1-.93*np.clip((tt-E['glass']-.35)/.45,0,1),gw)
gb=np.where(m,gb*np.clip(sp/9,0,1)**.6,gb);gw=np.where(m,gw*fall,gw)
def smooth(x,d=.035):n=int(d*SR);return np.convolve(np.pad(x,n,'edge'),np.ones(n)/n,'same')[n:-n]
gb,gw,gc,old,hall=[smooth(x) for x in(gb,gw,gc,old,hall)];spd=smooth(sp,.02)
ph=2*np.pi*np.cumsum(28+spd*1.55)/SR;mot=sum(np.sin(ph*k+k)/k**1.15 for k in(1,2,3,4,6,8));mot/=np.abs(mot).max()
rat=np.exp(-((np.cumsum(spd/3.6/.5)/SR)%1)*6);rb=noise(N,140,1500);belt=mot*.55+rb*(.25+.5*rat)*np.clip(spd/30,0,1.4)+noise(N,45,150)*.5
g1=.62+.38*np.sin(2*np.pi*.31*tt)*np.sin(2*np.pi*.13*tt+1);wind=noise(N,180,1100)*g1+.5*noise(N,900,3600)*g1**2+.1*np.sin(2*np.pi*9*tt)*noise(N,120,500)
murm=noise(N,220,900)*(.6+.4*lp(rng.normal(0,1,N),5)/.02*.05);birds=np.zeros(N)
for _ in range(int(T*.8)):
    a=rng.random()*T;d=.09+.1*rng.random();t=tim(d);f=2900+1600*rng.random();x=np.sin(2*np.pi*(f*t+900*np.sin(2*np.pi*14*t)/14/6.28))*np.sin(np.pi*t/d)**2
    for j in range(rng.integers(1,4)):
        i=int((a+j*.16)*SR);birds[i:i+len(x)]+=x[:max(0,N-i)]*.25*rng.random()
city=murm*.55+birds*.5
wood=noise(N,90,600)*(.5+.5*np.exp(-((tt*2.4)%1)*9))+.4*noise(N,300,1300)*np.exp(-((tt*2.4+.35)%1)*22)
hm=np.sin(2*np.pi*50*tt)*.4+np.sin(2*np.pi*100*tt)*.3+noise(N,120,900)*.6
bed=belt*.15*gb+wind*.22*gw+city*.10*gc+(wood*.16+murm*.16)*old+hm*.11*hall
pad=S.pad(T)*.045;pg=env(C[2],C[5],.8,.4)*.7+env(C[12],C[15],.6,.4)*.8+env(C[29]+.6,T,2.2,.8)*1.25+env(C[23],C[24],.6,.3)*.5;pad*=pg
# events
P(whoosh(1.0,200,1800),-.35,-12)
P(wet(note(196),.4),w(4,'what')-.05,-15)
a,b=w(6,'twelve')-.1,end(6)-.15
for n in range(12):P(tick(900+110*n),a+(b-a)*n/12,-20)
for i,f in((9,261.6),(10,329.6),(11,392)):P(wet(note(f),.35),w(i)-.03,-13)
for i,s in enumerate(E['steps']):P(step(.9+.2*rng.random()),s,-13 if s<C[8] else -9)
sp0=E['split'];t=tim(1.0);P(noise(len(t),600,3000)*(t/1.0)**1.5*.7,sp0,-16);P(wet(hit(70,.6,.5),.2),sp0+1.0,-12)
g=E['glass'];P(whoosh(.8,500,5000),g-.05,-14);P(clang(1250,.7,8),g+.72,-19)
P(wet(clang(520,1.4,3),.5),w(19,'paris')-.05,-20)
fe=E['fell'];P(whoosh(.5),fe+.1,-15);P(wet(hit(58,.9,.6),.5),fe+.62,-4);P(wet(clang(330,.5,11),.4),fe+.70,-14);P(wet(step(1.2),.5),fe+1.0,-12)
fa=E['fall'];P(whoosh(.4,400,2400),fa-.40,-17);P(wet(hit(62,.8,.6),.2),fa+.13,-4);P(step(1.2),fa+.30,-10)
P(clang(140,.9,6),s1,-10);t=tim(1.5);P(noise(len(t),900,3800)*(1-t/1.5)**.7*.6,s1,-14)
for k in range(9):                                 # people going past him at 40
    a=C[20]+.1+k*.37
    if a<C[21]-.3:P(whoosh(.42,250,1900),a,-10-(k%3)*2)
P(whoosh(end(30)-w(30,'car')+.5,300,3000),w(30,'stepping'),-13)
P(hit(40,1.4,.1),C[22]+.02,-9)
P(wet(hit(46,1.5,.25),.3),w(32,'one')-.03,-9)
t2=w(34,'falls')+.0;P(hit(62,.6,.5),t2,-12);P(wet(clang(110,1.6,3),.3),BR,-11);P(hit(38,1.6,.1),BR,-7)
for i,f in((36,392),(37,329.6),(38,261.6)):P(wet(note(f),.35),w(i)-.03,-13)
P(wet(hit(36,1.6,.12),.4),RS+.05,-11);P(clang(95,.8,7),RS+.03,-20)
P(step(.8),C[30]+.25,-14)
lv=np.abs(v);lv=lp(lv,9);k=np.clip(lv/.10,0,1);hp=butter(2,28,'high',fs=SR,output='sos');fx=sosfilt(hp,fx)
bed*=smooth(np.where(m,.8,.55)*(1-.6*(tt>RS)),.2)
hush=1-.9*env(E['fall']+.45,C[19],.2,.05)
x=v+(pad+bed*hush)*(1-.55*k)+fx*.62*(1-.5*k)
f=int(.9*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*.98);sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
