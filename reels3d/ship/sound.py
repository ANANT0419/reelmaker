"""Mix for "Why Is This Ship Falling Over?": voice, the project's own synthesised music, and storm, wave, metal and rope sounds made here.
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
op,side,why,turn,roll,boxes,shape,slices,floats,lift,sink,kid,same,slow,test,trap,split,fix,change,calm=C
steps=(shape,kid,trap,fix)                         # each new step of the story starts here
m=S.pulse(T,[why,roll,shape,lift,kid,slow,test,trap,fix,calm],bpm=108)*.115+S.pad(T)*.05
fx=np.zeros(N);P=S.place
def creak(d=.9,f=52):                              # a big steel hull working
    t=np.arange(int(d*SR))/SR;return S.lowpass(np.sign(np.sin(2*np.pi*np.cumsum(f+22*np.sin(2*np.pi*.7*t)+8*np.sin(2*np.pi*5*t))/SR)),620)*np.sin(np.pi*t/d)
def ring(f,d=.6,a=8):
    t=np.arange(int(d*SR))/SR;return sum(k*np.sin(2*np.pi*f*q*t) for q,k in((1,1),(2.76,.6),(5.4,.35)))*np.exp(-t*a)*.5
def splash(d=1.1):
    n=int(d*SR);t=np.arange(n)/SR;return band(n,300,5200)*np.exp(-t*3.6)*np.clip(t/.04,0,1)
def slosh(d=1.6):
    n=int(d*SR);t=np.arange(n)/SR;return band(n,140,1500)*np.sin(np.pi*t/d)**2
def stamp(a):P(fx,S.boom(.9),a,-9);P(fx,S.thud(.35),a,-7)
rum=S.lowpass(rng.normal(0,1,N),130);rum/=np.abs(rum).max();wind=band(N,260,1100)*(.7+.3*np.sin(2*np.pi*.21*tt)+.2*np.sin(2*np.pi*.53*tt+1));rainy=band(N,2500,9000)
for a,b,g in((op,shape,1),(trap,split,.9),(split,fix,.8),(fix,change,.9),(change,calm,.7),(calm,T,.45)):
    e=env(a,b,.08,.15)*g;fx+=rum*.2*e+wind*.045*e+rainy*.016*e
under=S.lowpass(rng.normal(0,1,N),260);under/=np.abs(under).max()
fx+=under*.10*(env(shape,slices)+env(floats,kid)+env(same,trap))
n=int(.09*SR);bird=lambda f:np.sin(2*np.pi*np.cumsum(f+500*np.sin(np.linspace(0,np.pi*2,n)))/SR)*np.hanning(n)*.4
for i,q in enumerate((.3,.45,1.9,2.05,2.2,3.6,3.75,5.0)):
    if kid+q<same-.3:P(fx,bird(3100+200*(i%3)),kid+q,-24)
for c in steps:P(fx,S.whoosh(.5),max(0,c-.2),-14);P(fx,S.boom(1.2),c+.02,-10)
P(fx,S.boom(1.8),.02,-10);P(fx,splash(1.4),.25,-13);P(fx,creak(1.3),.7,-15)
P(fx,S.pop(),w(1,'nothing'),-14)
for i in range(4):P(fx,S.tick(.07),w(1,'nothing')+.12+i*.07,-10)
P(fx,creak(1.6,44),w(2),-10);P(fx,S.riser(1.0),w(2,'falling')-1.0,-20);stamp(w(2,'falling')+.03);P(fx,slosh(1.5),w(2,'falling'),-12)
P(fx,S.pop(),turn+.05,-15);stamp(w(4,'safe')-.03);P(fx,S.pop(),w(5,'slow')-.03,-13);P(fx,S.pop(),w(5,'face')-.08,-13);P(fx,slosh(1.8),w(5,'face'),-13)
a,b=w(7,'forty')+.05,w(7,'other')+.1
P(fx,creak(1.4,48),a-.7,-9);P(fx,slosh(1.4),a-.5,-11);stamp(a+.02);P(fx,creak(1.5,40),b-.8,-8);P(fx,splash(1.4),b-.1,-10)
for i in range(26):P(fx,ring(140+rng.random()*260,.5,9),boxes+.12+i*.075+rng.random()*.05,-15-rng.random()*6)
for i in range(7):P(fx,splash(1.0),boxes+1.0+i*.17,-13)
stamp(w(8,'containers')-.02);P(fx,S.boom(2.0),boxes+.35,-8)
P(fx,splash(1.6),shape+.4,-13);P(fx,S.whoosh(1.2),shape+.35,-15);q=w(9,'its')-.08;P(fx,S.pop(),q,-13);P(fx,S.pop(),q+.12,-13)
for q in(slices+.02,w(10,'back')-.12):P(fx,S.whoosh(.45),q,-14);P(fx,S.thud(.4),q+.3,-12)
for q in(w(10,'wide')-.06,w(10,'skinny')-.06):P(fx,S.pop(),q,-11);P(fx,S.pop(),q+.06,-14)
for q,g in((w(11,'wide')+.12,-10),(w(12,'skinny')+.05,-10)):P(fx,S.thud(.4),q,g);P(fx,slosh(1.3),q+.05,-13)
P(fx,slosh(1.4),w(12,'skinny')+1.0,-14);stamp(w(11,'steady')-.03);stamp(w(12,'wobbly')-.03)
P(fx,slosh(2.2),lift+.1,-11);P(fx,S.whoosh(.9),w(14,'middle')-.7,-15);P(fx,S.pop(),w(14,'middle')-.1,-13);q=w(14,'wide')-.08;P(fx,S.whoosh(.35),q-.15,-14);P(fx,S.pop(),q,-12);P(fx,creak(1.2),q+.3,-15);P(fx,S.pop(),w(15),-11)
P(fx,slosh(2.0),sink+.05,-10);P(fx,splash(1.2),w(16,'ends')-.05,-14);P(fx,S.pop(),w(17),-11)
stamp(w(19)-.02);b0=w(20,'right');k=-6
while b0+k*.81<same:                               # the rope creaks and the air rushes at every pass through the bottom
    q=b0+k*.81
    if q>kid+.2:
        P(fx,S.whoosh(.5),q-.25,-15);P(fx,ring(700,.12,40),q-.35,-24)
        if q>w(20,'move')-.1:P(fx,S.pop(),q,-9)
    k+=1
P(fx,slosh(2.4),same+.1,-11);stamp(w(22,'roll')-.03);P(fx,creak(1.3),w(22)-.2,-15)
P(fx,creak(1.6,46),w(23,'tips')-.1,-10);stamp(w(23,'wobbly')-.08);P(fx,S.whoosh(.9),w(23,'thrown')-.15,-10);P(fx,slosh(1.3),w(23,'thrown')-.05,-10);stamp(w(23,'steady')-.33);P(fx,creak(1.6,42),w(23,'further')-.6,-9);stamp(w(23,'further')-.03)
s0,s1=w(24,'nudge')-.1,w(24,'five')+.45;P(fx,S.thud(.3),s0-.05,-12)
for i in range(5):q=s0+.05+(s1-s0)*(i+.35)/5;P(fx,slosh(.9),q,-15+1.2*i);P(fx,S.pop(),q,-13)
P(fx,S.riser(1.2),s1-1.2,-18);stamp(s1+.02);P(fx,creak(1.0),s1-.3,-12)
P(fx,creak(1.6,42),trap+.1,-9);P(fx,splash(1.3),trap+.5,-13)
P(fx,S.pop(),split+.05,-13);q=split+.2
while q<w(27)-.1:P(fx,S.tick(.07),q,-13);q+=.42    # quick waves, then a slow matching beat
P(fx,S.pop(),w(26,'match')-.08,-12);q=w(27)
while q<fix-.1:P(fx,S.tick(.09),q,-10);P(fx,S.thud(.25),q,-13);q+=.78
stamp(w(27,'rhythm')-.08);P(fx,creak(1.3),w(27),-10)
P(fx,creak(1.2,44),fix+.2,-11);P(fx,S.whoosh(.3),w(28,'stronger')+.3,-12);P(fx,ring(300,.5),w(28,'stronger')-.03,-14);stamp(w(29,'breaking')-.03)
P(fx,S.pop(),w(30,'change')-.03,-12);P(fx,slosh(1.6),w(30,'change'),-12);P(fx,S.pop(),w(30,'turn')-.06,-12);P(fx,S.whoosh(1.2),w(30,'turn')-.05,-14);stamp(w(30,'before')-.03)
P(fx,S.boom(2.2),calm,-8);P(fx,slosh(1.8),calm+.05,-12)
for c in(side,why,turn,roll,boxes,slices,floats,sink,same,slow,test,split,change,calm):P(fx,S.whoosh(.35),max(0,c-.16),-20)
sp=np.abs(v);sp=lfilter([.0006],[1,-.9994],sp);duck=1-.55*np.clip(sp/.12,0,1);x=v+(m+fx)*duck
f=int(.25*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*1.05)/1.02;sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
