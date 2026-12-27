"""Mix for "Two cups and a string": the narrator, two children, and only the sounds of what is on screen. The voice on the
line has one sound of its own (a warm hum): loud at first, thinner after every pole, gone at "Nothing", back at full strength in glass.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=S.SR
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts']+[J['dur']];T=J['dur'];E=J['ev']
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
room=noise(int(1.8*SR),150,3800)*np.exp(-tim(1.8)*3.4)
def wet(x,g=.25):y=fftconvolve(np.concatenate([x,np.zeros(len(room))]),room)[:len(x)+len(room)];y/=np.abs(y).max()+1e-9;return np.concatenate([x,np.zeros(len(room))])+g*np.abs(x).max()*y
fx=np.zeros(N)
def P(x,at,db):
    i=int(at*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];fx[i:i+len(x)]+=x*10**(db/20)
def hit(f=52,d=1.1,snap=.5):t=tim(d);ph=2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t*28)))/SR;return np.sin(ph)*np.exp(-t*5.2)+.55*lp(rng.normal(0,1,len(t)),240)*np.exp(-t*9)+snap*noise(len(t),500,5200)*np.exp(-t*46)
def pluck(f=196,d=1.6,b=1.):t=tim(d);return sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t+k)/k**(1.1/b)*np.exp(-t*(2.0+k*1.1)) for k in range(1,16))*.4+noise(len(t),900,5000)*np.exp(-t*90)*.25
def hum(d,f=196,a=.05,o=.3,trem=5.5,bright=1.):   # the voice in the wire
    t=tim(d);x=sum(q*np.sin(2*np.pi*f*k*t+.5*np.sin(2*np.pi*trem*t+k)) for k,q in((1,.6),(2,.34*bright),(3,.22*bright),(4,.12*bright),(6,.07*bright)));return x*np.clip(t/a,0,1)*np.clip((d-t)/o,0,1)*(.75+.25*np.sin(2*np.pi*trem*t))
def whoosh(d,a=300,b=3000):t=tim(d);return noise(len(t),a,b)*np.sin(np.pi*t/d)**2
def click(f=1900,d=.08):t=tim(d);return np.sin(2*np.pi*f*t)*np.exp(-t*130)+.7*noise(len(t),1200,7000)*np.exp(-t*170)+.5*np.sin(2*np.pi*210*t)*np.exp(-t*70)
def chime(f=784,d=2.2):t=tim(d);return sum(q*np.sin(2*np.pi*f*k*t)*np.exp(-t*a) for k,q,a in((1,.6,2.2),(2,.3,3.4),(2.99,.18,5),(4.1,.08,8)))*np.clip(t/.004,0,1)
def tear(d):t=tim(d);n=len(t);return (lp(rng.normal(0,1,n),160)*2.4+noise(n,200,1700)*.6*(rng.random(n//600+1).repeat(600)[:n]))*np.clip(t/.05,0,1)*np.exp(-t*2.2)
def thud(b=1):t=tim(.3);return np.sin(2*np.pi*np.cumsum(70*(1+.7*np.exp(-t*40)))/SR)*np.exp(-t*17)*b+lp(rng.normal(0,1,len(t)),500)*np.exp(-t*50)*.9
# children: the boy a touch roomy; the girl's answer comes through a paper cup
def through(a,b,mixv):
    i,j=int(a*SR),int(b*SR);x=v[i:j].copy();y=bp(x,420,2900,2);y=y+.8*bp(x,900,1500,2);y*=np.sqrt((x**2).mean()/((y**2).mean()+1e-9));v[i:j]=x*(1-mixv)+y*mixv
through(w(34)-.05,end(34)+.12,.55)
# places
day=noise(N,250,1400)*(.7+.3*np.sin(2*np.pi*.17*tt));city=lp(rng.normal(0,1,N),260);city/=np.abs(city).max();wind=noise(N,160,700)*(.6+.4*np.sin(2*np.pi*.21*tt+1));sea=noise(N,120,1500)*(.45+.55*np.sin(2*np.pi*.16*tt)**2);night=np.zeros(N)
cr=noise(N,3900,4700)*(.5+.5*np.sign(np.sin(2*np.pi*17*tt)))*(np.sin(2*np.pi*.9*tt)>-.2);low=np.sin(2*np.pi*41*tt)*(.7+.3*np.sin(2*np.pi*.5*tt))
gc=np.zeros(N);gw=np.zeros(N);gs=np.zeros(N);gn=np.zeros(N);gl=np.zeros(N)
cut=lambda t:max(i for i,c in enumerate(C[:-1]) if c<=t+.06)
def seg(g,a,b,x,i=.06,o=.08):np.maximum(g,x*env(a-.02,b+.02,i,o),out=g)
at=lambda i:C[cut(w(i))];nx=lambda i:C[cut(w(i))+1]
seg(gc,0,at(2),1);seg(gw,at(6),at(8),1);seg(gw,E['race']-.4,at(9)-.4,1);seg(gc,at(9)-.4,at(10),.9);seg(gw,E['ride'],at(12),1.5)
seg(gs,at(13),at(15),1.);seg(gw,at(15),at(16),.8);seg(gl,at(16),at(17),1);seg(gw,at(19),at(20),.8);seg(gc,at(21),at(22),.7)
seg(gl,at(22),E['out'],.8,.8);seg(gn,at(26),at(32)-.3,.8);seg(gn,C[cut(w(32))],E['fly'],1);seg(gs,E['arr'],at(35),.7);seg(gl,at(37),T-.3,.5,1)
bed=city*.05*gc+day*.018*gc+wind*.085*gw+sea*.10*gs+cr*.012*gn+wind*.03*gn+low*.045*gl
# the wait: the sea drops away, then nothing at all
W0=E['wait'];q0=w(14)-.42;bed*=1-.9*env(q0,at(15),.35,.05)
pad=S.pad(T)*.045;pg=env(0,at(9)-.5,.8,.6)*.8+env(at(10),at(13),.6,.8)*.8+env(at(17),at(21),1,.8)*.9+env(at(24),E['fly'],1.5,.5)*1.05+env(E['arr'],T,.25,.7)*1.35;pad*=pg
# ---- on screen
P(pluck(196,1.6),.03,-12);P(whoosh(1.7,250,2200),C[1]+.2,-15)
P(click(1500),w(2,'delhi')-.05,-20);P(click(1300),w(2,'mumbai')-.05,-20);P(whoosh(.8,500,3000),w(2,'moves')-.1,-22)
P(pluck(147,1.4),E['pull']-.1,-12);P(tear(1.3),E['pull']+.05,-7);P(wet(hit(44,1.2,.2),.2),E['pull']+.42,-5)
P(hit(40,1.3,.05),w(5,'twenty')-.02,-7)
for i in range(22):P(thud(1),C[cut(w(6))]+.40+i*.075,-9-i*.85)
P(pluck(330,.9,1.3),w(8,'steel')+.25,-13);P(whoosh(.8,1200,7000),w(8,'swap'),-20)
P(hum(1.1,220,.01,.9,7),E['race'],-12);P(whoosh(1.0,900,6000),E['race'],-16)
h=E['hello'];P(hum(1.3,196,.03,.7),h+.12,-13);d=E['ride']-C[cut(w(10))]
P(hum(d+.1,196,.25,.1,5.5,.8),C[cut(w(10))],-20);L=C[cut(w(12))]-E['ride'];P(hum(L,233,.02,.15,9,1.2),E['ride'],-15)
for i in range(1,8):
    x=E['ride']+(i*40-52)/150
    if E['ride']<x<C[cut(w(12))]:P(whoosh(.22,300,2600),x-.11,-13)
P(hum(at(13)-at(12)+.2,196,.2,.2,5.5,.7),at(12),-23)
x=at(12)
while x<q0:P(click(1050,.05),x,-25);x+=.5
P(hum(max(.4,W0-at(13)),196,.6,.3,5.5,.4),at(13),-29)
g=0
for i,x in enumerate(E['post']):
    if x<at(16)-.1:P(hum(.55,196-6*i,.01,.45,5.5,1-.2*i),x-.30,-13-6*i);P(thud(.7),x,-12-3*i)
L=at(17)-at(16);t=tim(L);P(hum(L,160,.05,.1,5,.3)*np.exp(-t*2.4),at(16),-19)
P(whoosh(.35,1500,7000),at(17)-.05,-22);P(pluck(110,1.8,1.4),w(18,'wire')-.02,-6)
# the train
a,b=at(19),at(20);L=b-a+.2;t=tim(L);beat=(t*7.2)%1;tr=(lp(rng.normal(0,1,len(t)),900)*2.2*np.exp(-beat*7)+lp(rng.normal(0,1,len(t)),130)*4)*(.12+.88*np.clip(t/(L*.62),0,1)**2)*np.clip((L-t)/.12,0,1);P(tr,a,-11)
t=tim(1.0);P(sum(np.sin(2*np.pi*f*t) for f in(523,622,740))*.2*np.clip(t/.05,0,1)*np.clip((1-t)/.35,0,1)+noise(len(t),2000,5000)*.05*np.clip((1-t)/.3,0,1),a+.12,-23)
P(pluck(98,1.2,.7),E['drop']+.05,-13);P(whoosh(.7,200,1400),E['drop']+.35,-19)
L=at(23)-at(22);t=tim(L+.9);P(hum(L+.9,196,.03,.5,5.5,.8)*np.exp(-np.clip(t-L*.35,0,9)*2.3),at(22),-13)
P(click(700,.1),E['box'],-13)
o=E['out'];P(wet(hit(46,1.5,.4),.3),o,-2);P(hum(1.1,196,.01,.7,5.5,1.4),o,-9);P(wet(chime(784),.3),o,-17)
P(whoosh(.7,1500,8000),w(24,'steel'),-22);P(wet(chime(988,1.6),.3),w(24,'glass')+.1,-18);P(hum(1.0,392,.05,.6,8,1),w(25,'swapped')+.05,-19)
L=E['hutin']-at(26);t=tim(L);P(hum(L,196,.1,.2,5.5,.7)*np.exp(-t*.75),at(26),-15)
P(click(700,.1),E['hutin'],-14);o=E['hutout'];P(wet(hit(46,1.4,.3),.3),o,-4);P(hum(1.4,196,.01,.9,5.5,1.4),o,-12)
for k,(x,f) in enumerate(((E['h1'],220),(E['h2'],247),(w(31,'way'),294))):P(wet(hit(46+4*k,1.4,.3),.3),x,-4+k);P(hum(1.2,f,.01,.8,5.5+k,1.5),x,-12);P(wet(chime(f*4,1.6),.3),x,-20)
L=max(.6,C[cut(w(32))]-w(31,'way')-.1);P(whoosh(L*1.1,250,4500),w(31,'way')+.1,-12)
# hello, again
f=E['fly'];P(hum(.4,196,.02,.1,5.5),w(33)+.10,-15);P(whoosh(.34,1500,9000),f-.02,-9);P(hum(.32,392,.02,.05,12,1.5),f,-12)
a=E['arr'];P(wet(chime(784,2.4),.35),a,-11);P(wet(chime(988,2.4),.35),a+.07,-14);P(wet(chime(1175,2.6),.35),a+.15,-15);P(hit(50,1.4,.05),a,-7)
x=at(35);P(hum(.6,392,.01,.4,10,1.4),x+.08,-15);P(chime(1175,1.2),x+.42,-19)
P(hum(at(37)-at(36),196,.2,.3,5.5,.8),at(36),-24);P(whoosh(1.6,200,2600),at(37),-18)
x=E['phone'];P(hum(x-at(38),233,.3,.05,6,1),at(38),-20);P(click(900,.1),x,-15);P(chime(784,1.8),x,-17);P(whoosh(1.1,300,3200),end(38)+.1,-17);P(pluck(196,1.0),T-.55,-16)
sp=lp(np.abs(v),9);k=np.clip(sp/.10,0,1);fx=sosfilt(butter(2,28,'high',fs=SR,output='sos'),fx)
still=1-.97*env(q0,at(15)-.03,.3,.03);pad*=still
x=v+(pad+bed)*(1-.5*k)+fx*.60*(1-.48*k)
f=int(.12*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*.98);sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
