"""Mix for "You Are A Bubble": voice, the project's own synthesised music, and water, engine, bubble and metal sounds made here.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter,butter,sosfilt,sosfiltfilt
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts'];T=J['dur']
bare=lambda q:re.sub(r'[^a-z0-9]','',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
rng=np.random.default_rng(5);P=S.place
def band(n,a,b):x=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),rng.normal(0,1,n));return x/np.abs(x).max()
def env(a,b,i=.1,o=.2):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
steps=[w(6),w(12),w(21),w(31)]
m=S.pulse(T,[w(2),w(6),w(12),w(17),w(21),w(28),w(31),w(33)],bpm=110)*.115+S.pad(T)*.05
fx=np.zeros(N)
def bub(f=420,d=.12):t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(f*t+f*2.4*t*t))*np.sin(np.pi*t/d)**1.4
def ring(f,d=.9,a=5):t=np.arange(int(d*SR))/SR;return sum(k*np.sin(2*np.pi*f*q*t) for q,k in((1,1),(2.76,.6),(5.4,.35),(8.9,.18)))*np.exp(-t*a)*.5
def squeak(a,b,d=.4):t=np.arange(int(d*SR))/SR;f=a*(b/a)**(t/d);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**.7*.6
def stamp(a):P(fx,S.boom(.9),a,-9);P(fx,S.thud(.35),a,-7)
def fizz(a,b,n,g=-24):
    for x in np.sort(rng.uniform(a,b,n)):P(fx,bub(rng.uniform(500,1700),rng.uniform(.03,.08)),x,g)
below=S.lowpass(rng.normal(0,1,N),190);below/=np.abs(below).max();sw=.8+.2*np.sin(2*np.pi*.23*tt)
sea=band(N,250,2400)*(.75+.25*np.sin(2*np.pi*.4*tt));thr=np.sign(np.sin(2*np.pi*31*tt))+.6*np.sin(2*np.pi*62*tt);thr=S.lowpass(thr,300)
for a,b in((0,w(2)),(w(6),w(21)),(w(27),w(28)),(w(30),w(33))):fx+=below*sw*.17*env(a,b)
fx+=sea*(.10*env(w(2)-.05,w(4,'brand'))+.12*env(w(28)-.05,w(30))+.09*env(w(35)-.05,w(36)))
on=env(w(4,'brand'),w(6),.3)*.05+env(w(12),w(21),.2)*.05+env(w(19),w(21),.6)*.05+env(w(28),w(30))*.03+env(w(35),w(36))*.035
fx+=thr*on*(.75+.25*np.sin(2*np.pi*9*tt))
rush=band(N,500,3600);fx+=rush*(.05*env(w(5,'grabs'),w(6),.2)+.045*env(w(13),w(14))+.03*env(w(6,'blade')-.4,w(10),.2))
for c in steps:P(fx,S.whoosh(.5),max(0,c-.2),-14);P(fx,S.boom(1.2),c+.02,-10)
for i in(0,1):P(fx,bub(300+180*i,.22),w(i)+.02,-12)
P(fx,S.riser(1.5),max(0,w(2)-1.5),-20);stamp(w(2,'stop'))
t=np.arange(int(.9*SR))/SR;horn=S.lowpass(sum(np.sign(np.sin(2*np.pi*f*t)) for f in(233,294)),1100)*np.minimum(1,t*20)*np.minimum(1,(.9-t)*6)
P(fx,horn,w(2)-.05,-27);P(fx,horn,w(29)+.05,-28);stamp(w(3,'eighteen'));P(fx,S.pop(),w(4,'turbinia')-.15,-18)
P(fx,S.whoosh(.7),w(4,'brand')-.2,-15);P(fx,ring(520,.6,7),w(4,'engine')-.35,-19)
P(fx,S.pop(),w(5,'propeller')-.25,-14);P(fx,S.whoosh(.6),w(5,'grabs'),-15);P(fx,S.whoosh(.7),w(5,'backwards')-.35,-12);P(fx,S.whoosh(.8),w(5,'drives')-.1,-12);stamp(w(5,'drives')+.05)
b=w(6,'blade')-.45;P(fx,ring(700,.5,9),b,-17);P(fx,S.pop(),b+.35,-15);P(fx,S.whoosh(.5),w(6,'pull')-.15,-14);P(fx,S.pop(),w(6,'pull')-.1,-13)
bo=w(7,'boils')-.08;P(fx,S.riser(max(.6,bo-w(7))),w(7),-17);stamp(bo);fizz(bo,w(10),70);fizz(bo,bo+.5,24,-20)
P(fx,S.pop(),w(8),-14);stamp(w(8,'hot')-.05);P(fx,S.pop(),w(9),-14);P(fx,squeak(520,130,.5),w(9,'pressure'),-17);stamp(w(9,'drops')-.1)
y=w(10,'you')-.12;P(fx,squeak(240,900,.3),y-.12,-12);P(fx,ring(880,.8,5),y+.05,-19);stamp(y+.1);P(fx,S.pop(),w(11,'steam')-.05,-14);P(fx,S.pop(),w(11,'cold')-.05,-14)
fizz(w(12),w(13),20);stamp(w(13,'grab')-.1);fizz(w(14),w(16),60);stamp(w(14,'grab')-.12)
P(fx,S.whoosh(.8),w(15),-13);P(fx,squeak(700,220,.45),w(15,'slips')-.12,-15);stamp(w(15,'slips')-.1)
a,b=w(16)+.05,w(16,'third')-.1
for i in range(8):P(fx,S.tick(.06),a+(b-a)*i/8,-14)
stamp(b+.05)
n=(w(18)-w(17)-.1)/7
for i in range(7):x=w(17)-.05+i*n;P(fx,ring(420+45*i,.3,12),x+.05,-15);P(fx,squeak(260,150,.14),x+n*.45,-15)
stamp(w(18,'twenty')-.1);P(fx,S.whoosh(.4),w(18)-.05,-15);P(fx,S.riser(1.0),w(19)-.05,-16)
for i in range(9):P(fx,squeak(260+50*i,620+70*i,.12),w(20)+i*(w(20,'you')-w(20))/8,-14)
stamp(w(20,'more'));fizz(w(20),w(21),40)
P(fx,S.pop(),w(21)+.7,-15);P(fx,S.pop(),w(21,'tank')-.05,-14)
f=w(21,'watch')+.05;c=band(int(.25*SR),1500,8000)*np.exp(-np.arange(int(.25*SR))/SR*22);P(fx,c,f,-10);P(fx,S.thud(.4),f,-10);stamp(f+.05);t=np.arange(int(1.2*SR))/SR;P(fx,np.sin(2*np.pi*(2600+900*t)*t)*np.exp(-t*2.4)*.35,f+.1,-26)
stamp(w(22,'problem')-.1);P(fx,S.pop(),w(23,'few')-.12,-14);stamp(w(23,'pulling')-.08)
stamp(w(25,'pull'));a,b=w(26,'nine')-.1,w(26,'work')+.1
for i in range(9):P(fx,ring(440*2**(i/12*1.4),.4,9),a+(b-a)*i/9,-15)
stamp(w(26,'share')-.05);P(fx,squeak(620,200,.9),w(27,'pulls'),-18);stamp(w(27,'hardly')-.1)
P(fx,S.riser(1.0),w(28)-1.05,-18);stamp(w(28,'knots')+.3);P(fx,S.boom(2),w(28,'knots')+.3,-9);stamp(w(29,'fastest'))
P(fx,S.whoosh(.9),w(30)-.15,-12);stamp(w(30,'lost')-.12);P(fx,squeak(420,130,.6),w(30,'lost'),-14)
P(fx,squeak(180,520,.3),w(31,'finished')-.2,-13)
cr,pp=w(32,'crushes')-.45,w(32,'tenthousandth')+.28;P(fx,S.whoosh(.5),cr,-14);P(fx,S.riser(max(.8,pp-cr)),cr,-13);P(fx,squeak(260,1500,max(.6,pp-cr)),cr,-19)
def bang(a,g=0):P(fx,S.boom(1.6),a,-6+g);P(fx,S.thud(.5),a,-6+g);P(fx,ring(310,1.0,5),a+.01,-10+g)
P(fx,band(int(.12*SR),1200,9000)*np.exp(-np.arange(int(.12*SR))/SR*40),pp,-6);P(fx,S.boom(2),pp,-6);stamp(pp)
P(fx,S.pop(),w(33,'metal')-.1,-14);P(fx,squeak(500,160,.6),w(33,'metal')+.35,-17);bang(w(33,'tiny')-.02)
ho=w(34,'hole')-.12;a=w(34)+.07;d=.42;k=0
while a<ho-.1:bang(a,-7+min(4,k));a+=d;d=max(.13,d*.8);k+=1
bang(ho,1);stamp(ho);e=w(36,'eat')-.08;stamp(e)
for i in range(3):P(fx,band(int(.09*SR),700,5000)*np.exp(-np.arange(int(.09*SR))/SR*45),e+.05+i*.26,-10);P(fx,ring(900,.2,20),e+.05+i*.26,-18)
P(fx,S.pop(),tl[36]['e']+.25,-12);P(fx,ring(1200,.6,7),T-1.0,-20)
for c in C[1:]:P(fx,S.whoosh(.35),max(0,c-.16),-21)
# Under speech everything else dips, and the 300-5000 Hz part where words live dips most. The key runs forwards and backwards, so the dip starts before the word.
key=lambda x:lfilter([.0006],[1,-.9994],x)
sp=np.maximum(key(np.abs(v)),key(np.abs(v)[::-1])[::-1]);sp=np.clip(sp/.07,0,1);bed=m+fx
mid=sosfiltfilt(butter(2,[300,5000],'band',fs=SR,output='sos'),bed);x=v+(bed-mid)*(1-.55*sp)+mid*(1-.8*sp)
f=int(.25*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*1.05)/1.02;sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
