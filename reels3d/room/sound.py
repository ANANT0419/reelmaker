"""Mix for "The room you can't leave": voice, sea, steel and air, all made here, and a little of the project's own pad.
The rule: weight comes from quiet before a hit, so there are few hits and each has room. Real silences: after "Instantly",
after the ship is gone, after "Five men were killed", and from "Zero" until the clamp opens.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter,butter,sosfilt
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts']+[J['dur']];T=J['dur']
bare=lambda q:re.sub(r"[^a-z0-9]",'',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
e=lambda i:tl[i]['e']
cut=lambda t:min(range(len(C)-1),key=lambda k:abs(C[k]-t))
N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
rng=np.random.default_rng(5);P=S.place
def noise(n,a,b):x=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),rng.normal(0,1,n));return x/np.abs(x).max()
def tim(d):return np.arange(int(d*SR))/SR
def env(a,b,i=.06,o=.1):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
def ramp(*p):return np.interp(tt,[q[0] for q in p],[q[1] for q in p])
# a heavy blow: the low note drops as it dies, and enough of it sits high enough for a phone speaker
def boom(d=1.6,f=92):t=tim(d);p=2*np.pi*np.cumsum(f*(.55+.45*np.exp(-t*7)))/SR;return (np.tanh((np.sin(p)+.55*np.sin(2*p+.4)+.28*np.sin(3*p))*2.6*np.exp(-t*3.4))*.62+noise(len(t),60,1400)*np.exp(-t*13)*.75)*np.clip(t/.003,0,1)
def metal(f=140,d=1.4,b=1.):t=tim(d);return sum(k*np.sin(2*np.pi*f*q*t+q)*np.exp(-t*a) for q,k,a in((1,.9,4.5),(1.51,.6,5.5),(2.32,.55,7),(3.17,.4,9),(4.6,.3*b,13),(6.9,.2*b,18)))*.45+noise(len(t),500,5200)*np.exp(-t*55)*.8*b
def slam():a=boom(1.5,88);b=metal(118,1.5,.8);n=max(len(a),len(b));return np.pad(a,(0,n-len(a)))+.8*np.pad(b,(0,n-len(b)))
def groan(d=2.2,f=74):                       # a long hull bending
    t=tim(d);q=f*(1+.10*np.sin(2*np.pi*.7*t)+.05*np.sin(2*np.pi*2.3*t+1));p=2*np.pi*np.cumsum(q)/SR;s=sum(np.sin(p*k+k)/k**.7 for k in range(1,12));return np.tanh(s*.5)*(.6+.4*noise(len(t),3,22))*np.sin(np.pi*t/d)**1.4*.6
def splash(d=2.8):t=tim(d);return noise(len(t),120,3800)*np.exp(-t*1.7)*np.clip(t/.03,0,1)*(.75+.25*noise(len(t),4,20))+S.lowpass(noise(len(t),40,500),240)*np.exp(-t*2.1)*2.6
def hiss(d):t=tim(d);return noise(len(t),2400,8500)*np.clip(t/.05,0,1)*np.clip((d-t)/.15,0,1)
def whoosh(d=1.,a=160,b=1500):t=tim(d);return noise(len(t),a,b)*np.clip(t/d,0,1)**2.2*np.clip((d-t)/.04,0,1)
def step():t=tim(.13);return (np.sin(2*np.pi*150*t)*np.exp(-t*42)+noise(len(t),300,2400)*np.exp(-t*60)*.7)
def click(f=1500):t=tim(.09);return np.sin(2*np.pi*f*t)*np.exp(-t*80)*.5+noise(len(t),1500,6000)*np.exp(-t*120)*.6
fx=np.zeros(N);bed=np.zeros(N)
tR=e(30)+.32;tF=tR+1.05;tS=tF+1.02;jC=tS+.62;gr=e(29)+.42;zero=w(29)
gust=.7+.22*np.sin(2*np.pi*.17*tt)+.14*np.sin(2*np.pi*.43*tt+1)
wind=noise(N,220,1300)*gust;rain=noise(N,2200,7600);roar=S.lowpass(noise(N,40,480),260);roar/=np.abs(roar).max()
hum=np.sin(2*np.pi*98*tt)*.35+np.sin(2*np.pi*147.3*tt)*.2+S.lowpass(noise(N,150,1400),700)*.9
IN={cut(w(i)) for i in(3,4,6,7,8,11,13,14,16,17,18,32,33)}|{cut(jC)};SEC={cut(w(i)) for i in(5,15,20,21)};DAWN={cut(w(i)) for i in(34,35,36,37)}
UNDER=cut(w(12));RIG=cut(w(22));HELM=cut(w(23));DAYS=cut(w(38));END=cut(w(39))
for k in range(len(C)-1):
    a=env(C[k]-.02,C[k+1]+.02,.04,.05)
    if k in IN:bed+=a*(hum*.014+roar*.028)
    elif k in SEC:bed+=a*(roar*.028+wind*.008)
    elif k in DAWN:bed+=a*(roar*.035*(1+.6*np.sin(2*np.pi*.3*tt))+noise(N,400,2200)*.004)
    elif k==UNDER:bed+=a*S.lowpass(roar,140)*.30
    elif k==RIG:bed+=a*(wind*.022+roar*.02)
    elif k==HELM:continue
    elif k==DAYS:bed+=a*hum*.022
    elif k==END:bed+=a*(hum*.012*np.interp(tt,[w(39,'opens'),w(39,'opens')+1],[1,0])+roar*.03*np.interp(tt,[w(39,'opens'),w(39,'opens')+1.5],[0,1]))
    else:bed+=a*(wind*.036+rain*.009+roar*.060)
# quiet where it counts
hush=np.ones(N)
for a,b,g in((w(7)-.05,w(8)-.05,.0),(e(12)+.35,w(13)-.02,.25),(w(23)-.4,w(24)-.03,.0),(zero+.45,w(30)-.02,.22),(w(30)-.02,tR,.30)):hush*=1-(1-g)*env(a,b,.10,.05)
P(fx,groan(2.6,70),.0,-9);P(fx,boom(1.8,80),.55,-9);P(fx,splash(2.0),.6,-15)
k=C[cut(w(1))]
for i in range(9):P(fx,step(),k+.05+i*.16+(i%2)*.03,-13)
P(fx,boom(1.0,96),w(2,'door'),-14)
P(fx,metal(96,1.2,.4),w(6)+.05,-17)
P(fx,boom(1.6,70),w(7)-.02,-8)
j=C[cut(w(9))]+.12;P(fx,boom(2.0,78),j,-2);P(fx,splash(2.4),j,-9);P(fx,groan(2.0,62),j+.2,-10)
P(fx,groan(2.8,55),w(12)+.1,-10);P(fx,boom(2.2,60),e(12)+.10,-10)
q=C[cut(w(13,'has')-.32)];P(fx,boom(1.6,84),q,-9)
P(fx,metal(210,.8,.5),C[cut(w(14))]+.05,-15);P(fx,groan(1.1,120),C[cut(w(14))]+.25,-19)
for i in range(5):P(fx,step(),C[cut(w(16))]+.1+i*.42,-13)
P(fx,click(1300),w(17,'strap')+.18,-6);P(fx,metal(380,.4,1),w(17,'strap')+.18,-14)
P(fx,slam(),w(18,'shut')+.10,-2)
P(fx,metal(82,1.6,.5),C[cut(w(19))]+.02,-11)
P(fx,groan(e(21)-w(21,'pushing')+.5,66),w(21,'pushing')-.05,-11)
o=w(22,'opened')+.12;P(fx,metal(130,.5,1),o,-7);P(fx,noise(int(.18*SR),200,6500),o+.02,-4)      # and then nothing at all
# the wait: air leaving, and one slow low beat that stops at zero
a=w(24)+.1;h=hiss(zero+.30-a);h*=np.interp(np.arange(len(h))/SR+a,[a,w(27),w(29)-.2,zero+.3],[.35,1,.7,.0]);P(fx,h,a,-21)
b=w(26);st=.98
while b<zero-.1:P(fx,boom(.7,74),b,-13);b+=st
P(fx,boom(.6,66),zero+.28,-9);P(fx,groan(2.2,58),w(26)+.2,-11);P(fx,splash(1.8),w(26)+.6,-15)
P(fx,click(900),gr+.28,-5);P(fx,metal(240,.6,.8),gr+.28,-12)
P(fx,click(700),w(30,'lets')+.5,-8)
P(fx,slam(),tR,1);P(fx,metal(74,2.4,.9),tR+.01,-3);P(fx,hiss(.5)*np.exp(-tim(.5)*7),tR+.02,-10)
P(fx,groan(1.3,96),tR+.35,-11);P(fx,whoosh(1.05),tF-.03,-8)
P(fx,boom(2.6,72),tS,2);P(fx,splash(3.4)*np.interp(tim(3.4),[0,.60,.66,3.4],[1,1,.12,.05]),tS,-1);P(fx,metal(88,1.2,.2),jC,-9)
P(fx,boom(1.2,84),w(33,'shut'),-12)
P(fx,boom(1.4,88),C[cut(w(35))]+.02,-17)
P(fx,step(),w(36)+.45,-9);P(fx,groan(1.8,84),w(37),-15);P(fx,splash(2.6),w(37)+.1,-17)
x0=C[DAYS];D=C[DAYS+1]-x0-.25
for i in range(4):P(fx,click(1000),x0+i*D/4,-11)
op=w(39,'opens')-.02;P(fx,metal(170,.9,.5),w(39)+.15,-15);P(fx,slam(),op,-11);P(fx,groan(1.6,92),op+.1,-15)
# music: one low held note under the wait, cut dead at zero; a warm chord for the morning and the open door
dr=(np.sin(2*np.pi*73.4*tt)+.6*np.sin(2*np.pi*110*tt+.5*np.sin(2*np.pi*.2*tt))+.35*np.sin(2*np.pi*146.8*tt)+.2*np.sin(2*np.pi*155.6*tt))*.045
m=dr*ramp((0,.5),(w(3),.25),(w(6),.7),(w(7)-.05,.8),(w(7),0),(w(10),0),(w(10)+1,.55),(e(12),.7),(e(12)+.5,0),(w(19),0),(w(19)+1,.7),(w(21),.9),(w(22),.35),(o,.5),(o+.05,0),(w(24),0),(w(25),.6),(w(27),1.1),(zero-.05,1.7),(zero+.30,1.7),(zero+.36,0),(T,0))
p=S.pad(T);m+=p*.080*(.42*env(w(34)-.3,w(38),1.2,.8)+1.25*env(op-.1,T+1,1.2,.4))
sp=np.abs(v);sp=lfilter([.0008],[1,-.9992],sp);k=np.clip(sp/.12,0,1);hp=butter(2,45,'high',fs=SR,output='sos');fx=sosfilt(hp,fx);m=sosfilt(hp,m)
x=v*.86+(m+bed)*hush*(1-.45*k)+fx*(1-.50*k)
f=int(.35*SR);x[-f:]*=np.linspace(1,0,f);sf.write(sys.argv[1],np.tanh(x),SR);print(round(T,2),'s')
