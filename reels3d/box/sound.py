"""Mix for "The box that moves itself": voice, a warm room, then a place with no air, then the inside of a body.
The rule: a slow scrape and a hard stop is the sound of the trick, and it comes back in all three places. On the asteroid there
is no air, so everything there is low and dull, as if felt through the box. Real silences: before the box answers the arm,
and after "seventeen".
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter,butter,sosfilt
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));T=J['dur'];C=J['cuts']+[T];E=J['ev']
bare=lambda q:re.sub(r"[^a-z0-9]",'',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
e=lambda i:tl[i]['e']
N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
rng=np.random.default_rng(8);P=S.place
def noise(n,a,b):x=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),rng.normal(0,1,n));return x/np.abs(x).max()
def tim(d):return np.arange(int(d*SR))/SR
def env(a,b,i=.06,o=.1):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
def ramp(*p):return np.interp(tt,[q[0] for q in p],[q[1] for q in p])
def boom(d=1.6,f=92):t=tim(d);p=2*np.pi*np.cumsum(f*(.55+.45*np.exp(-t*7)))/SR;return (np.tanh((np.sin(p)+.55*np.sin(2*p+.4)+.28*np.sin(3*p))*2.6*np.exp(-t*3.4))*.62+noise(len(t),60,1400)*np.exp(-t*13)*.75)*np.clip(t/.003,0,1)
def thud(d=.5,f=120):t=tim(d);return (np.sin(2*np.pi*f*t*(1-.25*t))*np.exp(-t*16)+.5*noise(len(t),180,1500)*np.exp(-t*38))*np.clip(t/.002,0,1)
def scrape(d,a=500,b=4200):t=tim(d);return noise(len(t),a,b)*(1-t/d)**.8*np.clip(t/.006,0,1)*(.7+.3*noise(len(t),18,70))      # card sliding on wood
def creak(d):t=tim(d);return noise(len(t),700,2600)*np.sin(np.pi*t/d)*(.4+.6*(noise(len(t),6,22)>.12))*.8
def motor(d,f0,f1,k=1.):t=tim(d);p=2*np.pi*np.cumsum(f0+(f1-f0)*(t/d)**2)/SR;return (np.sin(p)+.5*np.sin(2*p)+.3*np.sin(3.01*p)+.15*noise(len(t),300,2200))*np.clip(t/.05,0,1)*np.clip((d-t)/.012,0,1)*(.35+.65*(t/d))*k
def metal(f=140,d=1.4,b=1.):t=tim(d);return sum(k*np.sin(2*np.pi*f*q*t+q)*np.exp(-t*a) for q,k,a in((1,.9,4.5),(1.51,.6,5.5),(2.32,.55,7),(3.17,.4,9),(4.6,.3*b,13),(6.9,.2*b,18)))*.45+noise(len(t),500,5200)*np.exp(-t*55)*.8*b
def click(f=1500):t=tim(.09);return np.sin(2*np.pi*f*t)*np.exp(-t*80)*.5+noise(len(t),1500,6000)*np.exp(-t*120)*.6
def beep(f,d=.12):t=tim(d);return np.sin(2*np.pi*f*t)*np.clip(t/.005,0,1)*np.clip((d-t)/.03,0,1)
def squelch(d=.34):t=tim(d);return S.lowpass(noise(len(t),150,1500),900)*np.clip(t/.02,0,1)*np.exp(-t*11)*2
fx=np.zeros(N);bed=np.zeros(N)
def snap(t,g=0):P(fx,thud(.45,115),t-.004,-7+g);P(fx,scrape(.42),t,-13+g)
room=S.lowpass(noise(N,60,900),420);space=S.lowpass(noise(N,40,260),120);space/=np.abs(space).max();air=noise(N,300,5000)
dep=w(16)-.05;sky=w(28);ctl=w(30)-.05;key=w(31)-.15;sig=w(32)-.05;bat=w(33)-.05;swg,stop,spin,land,eg,sg=(E[k] for k in('swg','stop','spin','land','eg','sg'));spn=w(41)-.05;gut=w(42)-.05;home=w(44)-.05;you=w(45)-.05
bed+=room*.030*(env(0,E['car'])+env(w(7)-.05,dep)+env(home,you))+air*.0045*env(E['car'],w(7)-.05)+S.lowpass(air,500)*.05*env(E['car'],w(7)-.05)
bed+=space*.20*(env(dep,ctl,.6)+env(sig,swg)+env(swg,stop,.05,.02)*1.1+env(stop+.5,eg,.8)+env(w(39)-.05,e(40)+.9,.2,.6))
bed+=(np.sin(2*np.pi*100*tt)*.006+room*.020)*(env(ctl,sig)+env(eg,w(39)-.05))+room*.026*env(spn,gut)
bt=(tt-gut)%.92;beat=(np.sin(2*np.pi*58*tt)*np.exp(-bt*13)+.7*np.sin(2*np.pi*52*tt)*np.exp(-((bt-.25)%.92)*15))
bed+=(S.lowpass(noise(N,60,600),260)*.10+beat*.10)*(env(gut,home,.15)+.8*env(you,T,.2,.8))
# the child
cut=lambda t:next(i for i in range(len(C)-1) if C[i]<=t+1e-6<C[i+1])
S2=lambda i,k:C[cut(w(i))]+k
hk=[x for x in E['HK'] if x<w(2)-.05]+[x for x in [*E['HK'],w(2,'moves')+.05] if w(2)-.05<=x<w(3)-.05]+[w(3)-.05+x for x in(.55,1.6,2.6,3.7) if w(3)-.05+x<E['car']-.1]
for x in hk:snap(x,-1)
P(fx,creak(1.0),w(5,'push')+.1,-24);P(fx,creak(.8),w(6)+.3,-24)
snap(w(7)+.90,-4);snap(E['fs']+.55,-2)
d=E['dead'];rp=E['rip'];P(fx,creak(w(9,'still')-w(9,'lean')),w(9,'lean'),-22);P(fx,boom(1.0,96),d,-7);P(fx,thud(.5,105),d-.004,-5);P(fx,scrape(.80,380,3600),rp,-7);P(fx,thud(.4,90),rp,-9)
for x in E['SS']:snap(x,2)
P(fx,creak(.45),w(12),-19);P(fx,creak(.45),w(14),-19)
# the lander
P(fx,boom(2.4,62),dep+.05,-6)
P(fx,motor(1.5,70,150,.5),w(20,'heavy')+.05,-17)
P(fx,boom(2.2,56),w(21),-11);P(fx,metal(170,.7,.3),C[cut(w(21,'million')+.4)]+.05,-16)
for i in range(16):P(fx,click(1100+20*i),w(22)+i*.04,-20)
P(fx,boom(1.4,74),E['hx'],-1);P(fx,metal(110,.9,.25),E['hx'],-8);m=(E['hx']+w(26)-.05)/2;P(fx,boom(.9,84),m,-6);P(fx,boom(.6,80),w(26)-.08,-10)
P(fx,motor(.42,90,260,.8),E['up1']-.42,-14);P(fx,thud(.4,96),E['up1'],-5);P(fx,boom(1.8,60),E['l1'],-2)
P(fx,beep(1150),E.get('sees',w(28,'sees')-.1),-22)
P(fx,click(1300),E['prs'],-6);P(fx,thud(.2,170),E['prs'],-10);P(fx,beep(880,.10),E['prs']+.18,-20);P(fx,beep(1320,.16),E['prs']+.30,-20)
D=e(32)-w(32)
for i in range(4):P(fx,beep(1320,.10)*.8,w(32)+.1+i*D/3.4,-23-1.5*i)
for i in range(6):P(fx,click(620),w(33)+.05+i*(e(33)-w(33)-.1)/6,-12)
# the arm: a slow wind, a rising spin, a stop you feel, then nothing
P(fx,motor(max(.3,stop-spin-swg-.3),46,62,.55),swg+.15,-19);P(fx,motor(spin,62,300,1.),stop-spin,-10)
P(fx,boom(2.0,66),stop,3);P(fx,metal(92,1.1,.5),stop,-3)
P(fx,boom(1.6,58),land,-4);P(fx,thud(.4,90),land+.22,-14)
P(fx,beep(1150),sg,-20);P(fx,creak(.5),eg+.5,-26)
for i in range(16):P(fx,click(900-12*i),w(39)+.1+i*(e(39)-w(39))/16,-19)
P(fx,boom(1.8,64),w(40,'seventeen')-.03,-7)
# the capsule
P(fx,metal(620,.6,.5),spn+.15,-20)
for x in [*E['KN'],*E['K3']]:
    if gut<=x<home:P(fx,thud(.3,170),x,-5);P(fx,squelch(),x+.03,-9)
snap(w(44)+.50,-2);snap(w(44)+1.40,-3)
for x in E['EK']:
    if x<T-.3:P(fx,thud(.35,140),x,-6);P(fx,boom(.6,80),x,-14)
# music: a held low note while the lander is stuck, cut dead when the arm stops; warmth when it can see the ground, and at the end
dr=(np.sin(2*np.pi*73.4*tt)+.6*np.sin(2*np.pi*110*tt+.5*np.sin(2*np.pi*.2*tt))+.35*np.sin(2*np.pi*146.8*tt)+.2*np.sin(2*np.pi*155.6*tt))*.045
mu=dr*ramp((0,0),(dep,0),(dep+.8,.55),(w(24)-.2,.75),(E['hx'],.2),(e(27),.3),(w(28),.7),(ctl,.6),(sig,.9),(swg,1.0),(stop-.03,1.8),(stop,0),(T,0))
p=S.pad(T);mu+=p*.085*(.40*env(0,E['car'],.1,.5)+1.15*env(land-.4,w(39)+.6,1.4,1.0)+.45*env(w(39),e(40)+.6,.5,.5)+.35*env(spn,gut,.5,.5)+1.0*env(home-.2,T+1,1.0,.4))
hush=1-(1-.10)*env(stop+.28,w(36)-.05,.10,.35)
sp=np.abs(v);sp=lfilter([.0008],[1,-.9992],sp);k=np.clip(sp/.12,0,1);hp=butter(2,45,'high',fs=SR,output='sos');fx=sosfilt(hp,fx);mu=sosfilt(hp,mu)
x=v*.86+(mu+bed)*hush*(1-.45*k)+fx*(1-.50*k)
f=int(.5*SR);x[-f:]*=np.linspace(1,0,f);sf.write(sys.argv[1],np.tanh(x),SR);print(round(T,2),'s')
