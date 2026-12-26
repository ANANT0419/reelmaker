"""Mix for "You're Losing 400 Containers" (the rolling ship, version 2): voice, a little of the project's own synthesised music, and
storm, steel, water and crockery sounds made here. The storm is loud outside and muffled inside, and it stops when the story needs quiet.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter,butter,sosfilt
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts']+[J['dur']];T=J['dur']
bare=lambda q:re.sub(r'[^a-z0-9]','',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
rng=np.random.default_rng(3);P=S.place
def noise(n,a,b):x=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),rng.normal(0,1,n));return x/np.abs(x).max()
def tim(d):return np.arange(int(d*SR))/SR
def env(a,b,i=.06,o=.1):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
def creak(d=.9,f=70):                              # a big steel hull working
    t=tim(d);return S.lowpass(np.sign(np.sin(2*np.pi*np.cumsum(f+22*np.sin(2*np.pi*.7*t)+9*np.sin(2*np.pi*5*t))/SR)),900)*np.sin(np.pi*t/d)*.8
def clang(f,d=.8,a=6):                             # one steel box against another
    t=tim(d);x=sum(k*np.sin(2*np.pi*f*q*t+q)*np.exp(-t*a*(1+q*.12)) for q,k in((1,.7),(1.62,.8),(2.41,.6),(3.77,.5),(5.9,.3)))
    return x*.4+noise(len(t),300,3500)*np.exp(-t*26)*.7
def wash(d=1.4,at=.12,a=3.2):                      # a sea breaking on steel
    t=tim(d);return noise(len(t),220,4200)*np.exp(-np.maximum(0,t-at)*a)*np.clip(t/at,0,1)**2
def slosh(d=1.5):t=tim(d);return noise(len(t),160,1100)*np.sin(np.pi*t/d)**2
def slide(d=.45):t=tim(d);return noise(len(t),900,3800)*np.sin(np.pi*t/d)**.7*(.6+.4*np.sin(2*np.pi*31*t))*.7   # a mug on a paper chart
def tap(f=1500):t=tim(.12);return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.3*t))*np.exp(-t*60)*.6
def smash():
    t=tim(.9);x=noise(len(t),1500,9000)*np.exp(-t*30)
    for i in range(16):
        a=.0 if i<5 else rng.random()**1.6*.5;k=np.maximum(0,t-a);x+=(t>=a)*np.sin(2*np.pi*(1700+rng.random()*4800)*k)*np.exp(-k*(28+rng.random()*30))*(.5 if i<5 else .22)
    return x/np.abs(x).max()
def lever():                                       # ratchet, stop, and the bell that rings the engine room
    x=np.zeros(int(1.5*SR))
    for i in range(6):P(x,tap(700+40*i),.05+i*.085,-12)
    P(x,S.thud(.2),.6,-12);t=tim(.8)
    for q in(.66,.86):P(x,(np.sin(2*np.pi*1870*t)+.5*np.sin(2*np.pi*4310*t))*np.exp(-t*8)*.5,q,-13)
    return x
fx=np.zeros(N);bed=np.zeros(N)
IN={1,4,5,8,9,11,22,24,26,28,29,31,35,36,41};CUTAWAY=set(range(12,21));DAWN={33,34}
wind=noise(N,300,1300)*(.65+.35*np.sin(2*np.pi*.19*tt)+.2*np.sin(2*np.pi*.47*tt+1));rain=noise(N,2600,9500);sea=noise(N,120,700)*(.6+.4*np.sin(2*np.pi*.31*tt+2))
muf=S.lowpass(noise(N,150,900),420);muf/=np.abs(muf).max();gurg=S.lowpass(noise(N,120,600),260);gurg/=np.abs(gurg).max()
hush=[(w(11)-.55,w(11)-.02),(C[30]-.45,C[30]-.02)]   # after the mug breaks, and before the worst roll, everything stops
quiet=np.ones(N)
for a,b in hush:quiet*=1-.93*env(a,b,.05,.04)
for k in range(42):
    e=env(C[k]-.02,C[k+1]+.02,.05,.05)
    if k in DAWN:bed+=e*(sea*.035+wind*.006)
    elif k in IN:bed+=e*(muf*.06+rain*.004)*(.6 if k==41 else 1)
    elif k in CUTAWAY:bed+=e*gurg*.045
    else:bed+=e*(wind*.05+rain*.022+sea*.05)*(.4 if k in(23,25) else .65 if k==2 or k>=38 else 1)   # low under the one-word lines
bed*=quiet
hum=(np.sin(2*np.pi*98*tt)+.5*np.sin(2*np.pi*147*tt+.7*np.sin(2*np.pi*.9*tt)))*.02*(env(C[4],C[6])+env(C[28],C[30])+env(C[36],C[37]));bed+=hum
p=S.pad(T)*.05*(env(C[11],C[17],.8,.4)+env(C[29],hush[1][0],.5,.1)+env(C[33],T,1.2,.5));m=p
m+=S.pulse(T,[C[21]],bpm=112)*.075*env(C[21],hush[1][0],.4,.06)*(1-.6*env(C[22],C[26]))   # the only drums: the waves finding their rhythm
def boxes(a,n,step,g):
    for i in range(n):P(fx,clang(105+rng.random()**2*330),a+i*step*(.6+.8*rng.random()),g-rng.random()*9)
# the hook: steel already falling
boxes(.0,20,.11,-10);P(fx,wash(1.6),.55,-14);P(fx,creak(1.6,60),.2,-15)
P(fx,creak(1.3,84),C[1]+.1,-17)
P(fx,S.boom(2.2),w(2,'night')+.6,-15)                       # thunder, far off
P(fx,slosh(1.6),C[3]+.5,-13);P(fx,wash(1.3),w(3,'building')-.15,-15)
P(fx,lever(),C[5]+.28,-5);P(fx,slosh(1.8),C[6]+.1,-15)
P(fx,wash(1.8),w(6,'front')+.12,-8);P(fx,S.thud(.4),w(6,'front')+.15,-13)
# the coffee, close and small
q=w(8,'left');P(fx,slide(.5),q+.1,-20);P(fx,tap(),q+.55,-20);q=w(9,'right');P(fx,slide(.55),q+.08,-18);P(fx,tap(1350),q+.58,-19)
fall=w(10,'off')+.07;P(fx,slide(.32),fall-.3,-12);P(fx,smash(),fall+.445,-6)
P(fx,creak(1.6,66),C[11]+.1,-16)
P(fx,slosh(1.1),C[12]+.35,-11);P(fx,slosh(1.8),w(16,'lifts')-.2,-14);P(fx,creak(1.3,58),w(16,'hangs')-.1,-14)
P(fx,creak(1.6,52),w(18)-.2,-12);P(fx,slosh(1.4),w(18,'tip')-.1,-13)
P(fx,slosh(1.6),w(19),-15);P(fx,wash(1.7),w(20,'drops')+.02,-8);P(fx,S.thud(.6),w(20,'drops')+.08,-11);P(fx,S.whoosh(.7),w(20,'shoves')-.12,-14);P(fx,creak(1.8,48),w(21,'swing')-.3,-12);P(fx,slosh(1.5),w(21,'other')-.2,-13)
# tip, shove, tip, shove: a groan, a hit, louder each time
for i,(k,g) in enumerate(((22,-16),(24,-14))):P(fx,creak(.42,62-6*i),C[k]+.02,g)
for i,(k,g) in enumerate(((23,-12),(25,-10))):P(fx,wash(1.2,.09),C[k]+.44,g-1);P(fx,S.thud(.5),C[k]+.42,g-3);P(fx,clang(130+20*i),C[k]+.46,g-10)
P(fx,creak(1.6,50),C[26]+.1,-15)
P(fx,wash(1.1),C[27]+.35,-13);P(fx,wash(1.0),C[27]+1.2,-14);P(fx,lever(),w(29,'slowed')+.02,-10)
# nearly forty
q=w(31,'forty');P(fx,creak(2.2,40),q-.75,-10);P(fx,wash(1.8),q+.1,-10);P(fx,S.boom(1.8),q+.2,-15);P(fx,creak(1.5,46),C[31]+.1,-12)
for i in range(5):P(fx,tap(500+200*i),C[31]+.45+i*.13,-16)
boxes(C[32]+.02,24,.10,-11);P(fx,wash(1.6),C[32]+.9,-14)
# morning: almost nothing
P(fx,slosh(2.2),C[33]+.4,-21);P(fx,clang(170,1.6,3),w(34,'gone')+.25,-23)
P(fx,lever(),w(36,'change')+.02,-6);P(fx,slosh(1.7),C[37],-14);P(fx,creak(1.0,80),C[38]+.2,-18);P(fx,wash(1.3),C[40]+.25,-12)
P(fx,tap(1200),w(40,'table')+.12,-17)
sp=np.abs(v);sp=lfilter([.0008],[1,-.9992],sp);k=np.clip(sp/.12,0,1);hp=butter(2,85,'high',fs=SR,output='sos');fx=sosfilt(hp,fx*quiet);m=sosfilt(hp,m)   # no rumble under the voice
x=v+(m*quiet+bed)*(1-.45*k)+fx*(1-.5*k)
f=int(.12*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x)/1.0;sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
