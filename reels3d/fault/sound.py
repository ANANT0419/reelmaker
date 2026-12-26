"""Mix for "Give It Room": voice, a quiet pad, wind, and only the sounds of what is on screen. Before each jump and at "Nothing" it goes still.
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
f0=w(21,'shake');v*=1+.5*np.clip((tt-f0+.08)/.05,0,1)*np.clip((w(21,'sets')-.02-tt)/.05,0,1)   # lift one soft word
rng=np.random.default_rng(3);P=S.place
def noise(n,a,b):x=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),rng.normal(0,1,n));return x/np.abs(x).max()
def tim(d):return np.arange(int(d*SR))/SR
def env(a,b,i=.06,o=.1):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
def quake(d=2.2):                                  # the ground letting go: a crack, then a deep roll
    t=tim(d);x=S.lowpass(noise(len(t),45,420),260);x/=np.abs(x).max();return x*np.exp(-t*1.7)*(.7+.3*np.sin(2*np.pi*11*t))+noise(len(t),700,5000)*np.exp(-t*22)*.6+noise(len(t),250,2200)*np.exp(-t*3)*.25
def clang(f,d=.8,a=6):
    t=tim(d);return sum(k*np.sin(2*np.pi*f*q*t+q)*np.exp(-t*a*(1+q*.12)) for q,k in((1,.7),(1.62,.8),(2.41,.6),(3.77,.5),(5.9,.3)))*.4+noise(len(t),300,3500)*np.exp(-t*26)*.6
def groan(d=1.1,f=95):                             # rail steel bending
    t=tim(d);return S.lowpass(np.sign(np.sin(2*np.pi*np.cumsum(f+40*t/d+12*np.sin(2*np.pi*6*t))/SR)),1300)*np.sin(np.pi*t/d)*.7
def stones(d=1.0,n=90):                            # many small stones
    x=np.zeros(int((d+.2)*SR))
    for _ in range(n):
        t=tim(.05);P(x,noise(len(t),900+rng.random()*1500,3500+rng.random()*4500)*np.exp(-t*90),rng.random()**1.2*d,-8-rng.random()*14)
    return x+noise(len(x),500,3800)*np.sin(np.pi*np.linspace(0,1,len(x)))**1.5*.14
def slab():t=tim(.5);return S.thud(.5)[:len(t)]*.9+noise(len(t),200,1800)*np.exp(-t*24)*.45
def ratchet(n=6,gap=.05):
    x=np.zeros(int((n*gap+.3)*SR))
    for i in range(n):t=tim(.05);P(x,(np.sin(2*np.pi*1750*t)+noise(len(t),1500,6000))*np.exp(-t*110)*.6,i*gap,-6)
    return x
fx=np.zeros(N);bed=np.zeros(N)
wind=noise(N,220,1000)*(.65+.35*np.sin(2*np.pi*.17*tt)+.2*np.sin(2*np.pi*.41*tt+1))
J0,J1,J2=w(1,'jump')-.03,w(10,'slips')+.3,w(16,'jumps')-.05
hush=[(J1-.35,J1-.01),(C[21],C[22]-.05),(C[23]-.15,C[24]-.02)]   # before the slip, while time stands still, and "Nothing."
quiet=np.ones(N)
for a,b in hush:quiet*=1-.96*env(a,b,.06,.05)
bed+=wind*.035*env(0,C[2])+wind*.03*env(C[3],C[15])+wind*.03*env(C[22],T,.3,.5)
rum=S.lowpass(noise(N,30,200),110);rum/=np.abs(rum).max();bed+=rum*.13*env(w(3,'together'),C[3],.8,.05)            # strain, building
# the train: air, wheels and a low hum
air=noise(N,350,3200);hum=np.sin(2*np.pi*118*tt)+.6*np.sin(2*np.pi*177*tt)+.4*np.sin(2*np.pi*236*tt+.5*np.sin(2*np.pi*3*tt))
off=w(23,'off')-.05
def run(a,b,g,i=.05,o=.06):
    e=env(a,b,i,o)*g;return air*.17*e+hum*.018*e+rum*.2*e
bed+=run(C[15],C[16],.35,.9)+run(C[16],C[17],1.)+run(C[17],C[18],.4)+run(C[18],w(21,'sets')-.05,.08)+run(w(21,'sets')-.05,C[19],.5)+run(C[19],C[20],.22,.05,1.)+run(C[20],off,1.,.2)
g0,g1=C[26],w(31,'stay')+.15;sl=np.clip(1-(tt-g0)/(g1-g0),0,1)*env(g0,g1+.3,.06,.4);grav=noise(N,260,3600)*(.7+.3*np.sin(2*np.pi*(9*tt)))
bed+=(grav*.2+rum*.3)*sl+(grav*.22+rum*.3)*env(off,C[21],.03,.04)
bed*=quiet
p=S.pad(T)*.045*(env(0,J0-.1,.6,.3)+env(C[3],C[7],.6,.3)+env(C[10],J2-.1,.6,.2)+env(C[14],C[15],.4,.3)+env(C[22],C[23]-.2,.4,.2)+env(C[28],T,1.,.5))
P(fx,S.whoosh(1.1),w(0,'bullet')-.35,-10)
P(fx,quake(),J0,-3);P(fx,slab(),C[2]+.5,-6)
t0=w(6)-.05+.05;sp=(w(8)-t0-.25)/15
for i in range(15):P(fx,slab(),t0+i*sp+.24,-5-i*.75)
P(fx,clang(330,1.4,4),w(8)+.28,-11);P(fx,S.whoosh(.5),w(8)-.14,-14)
a0=w(9)-.03
P(fx,ratchet(12,.06),a0,-12);P(fx,clang(230,.6,10),a0+.85,-13)
P(fx,quake(2.6),J1,0);P(fx,clang(120,1.6,3.5),J1+.2,-8);P(fx,slab(),J1+.12,-5)
for i in range(4):P(fx,ratchet(1),w(11,'bolted')-.1+i*.07,-18)
tn=w(12,'torn')-.1;P(fx,groan(1.0),tn-.55,-12);P(fx,clang(155,1.7,3),tn+.42,-6);P(fx,quake(1.5),tn+.05,-9);P(fx,stones(.7,40),tn+.45,-10)
rl=w(14,'stop')+.02;P(fx,clang(1450,.7,8),rl+.68,-19)
P(fx,stones(1.0,130),C[12]-.02,-6);d=w(15,'loose')-.35;P(fx,clang(260,.8,8),d+.75,-15);P(fx,slab(),d+.55,-10)
P(fx,quake(2.2),J2,-3);P(fx,stones(1.5,170),J2+.1,-4)
P(fx,groan(.9,80),C[14]-.1,-18)
sq=C[19]-(w(21,'sets')-.05)+.5;t=tim(sq);P(fx,(np.sin(2*np.pi*np.cumsum(2150-260*t/sq+30*np.sin(2*np.pi*23*t))/SR)*.3+noise(len(t),1800,5200)*.35)*np.clip(t/.1,0,1)*np.clip((sq-t)/.5,0,1),w(21,'sets')+.02,-18)
P(fx,clang(110,.9,6),off,-7);P(fx,stones(.6,60),off+.02,-6)
for i,(k,s) in enumerate(((27,'walls'),(28,'poles'),(29,'bridge'))):P(fx,slab(),w(k,s)+.3,-7+i)
a=C[29]+.37;b=(tl[33]['e']-.35-a)/2
for i in range(3):t=tim(.16);P(fx,noise(len(t),1800,6500)*np.sin(np.pi*t/.16)**.6*.6,a+i*b,-17)
sp=np.abs(v);sp=lfilter([.0008],[1,-.9992],sp);k=np.clip(sp/.12,0,1);hp=butter(2,55,'high',fs=SR,output='sos');fx=sosfilt(hp,fx)
fx*=1-.97*env(C[23]-.1,C[24]-.02,.08,.04)
x=v+(p*quiet+bed)*(1-.45*k)+fx*(1-.55*k)
f=int(.4*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x);sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
