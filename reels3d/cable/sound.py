"""Mix for "The Button": voice, rotor, wind and rain, and only the sounds of what is on screen. The weight comes from
contrast: everything stops when the button is pressed, and the blade, the falling cable and the deck are alone.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=S.SR
# cut 8 only splits one line in two (the hook catches, then pulls), so it is dropped from the list of scenes
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts']+[J['dur']];C.pop(8);T=J['dur'];E=J.get('ev',{})
bare=lambda q:re.sub(r'[^a-z0-9]','',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
end=lambda i:tl[i]['e'];N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
# even out the sentences (60% of the way), so a soft line is not lost under the rotor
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
fx=np.zeros(N);dry=np.zeros(N)
def P(x,at,db,tr=None):
    tr=fx if tr is None else tr;i=int(at*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];tr[i:i+len(x)]+=x*10**(db/20)
# sounds
def hit(f=52,d=1.1,snap=.5):                      # a heavy mass landing: a falling low note, and a short crack
    t=tim(d);ph=2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t*28)))/SR;return np.sin(ph)*np.exp(-t*5.2)+.55*lp(rng.normal(0,1,len(t)),240)*np.exp(-t*9)+snap*noise(len(t),500,5200)*np.exp(-t*46)
def clang(f,d=.9,a=6):t=tim(d);return sum(k*np.sin(2*np.pi*f*q*t+q)*np.exp(-t*a*(1+q*.14)) for q,k in((1,.7),(1.62,.8),(2.41,.6),(3.77,.5),(5.9,.3)))*.4+noise(len(t),400,4200)*np.exp(-t*34)*.5
def twang(f=74,d=1.3):t=tim(d);return sum(np.sin(2*np.pi*f*k*(1+.05*np.exp(-t*9))*t+k)/k**.8*np.exp(-t*(2.4+k*.8)) for k in range(1,14))*.33+noise(len(t),900,6000)*np.exp(-t*50)*.4
def creak(d,f0=70,f1=150):                         # steel under rising load: a slow rasp of small slips
    n=int(d*SR);u=np.linspace(0,1,n);ph=np.cumsum(f0/8+(f1-f0)/8*u+3*np.sin(2*np.pi*1.7*u*d))/SR;x=np.zeros(n);k=np.flatnonzero(np.diff(np.floor(ph))>0);g=clang(410,.12,30)
    for i in k:m=min(len(g),n-i);x[i:i+m]+=g[:m]*(.5+.5*rng.random())
    return bp(x,180,2600)*(.3+.7*u)
def water(d=2.4):t=tim(d);return noise(len(t),120,2600)*np.clip(t/.10,0,1)*np.exp(-t*1.7)+lp(rng.normal(0,1,len(t)),110)*6*np.clip(t/.05,0,1)*np.exp(-t*2.4)
def click(f=1900,d=.08):t=tim(d);return np.sin(2*np.pi*f*t)*np.exp(-t*130)+.7*noise(len(t),1200,7000)*np.exp(-t*170)+.5*np.sin(2*np.pi*210*t)*np.exp(-t*70)
def bang(d=1.8):t=tim(d);return noise(len(t),70,9000)*np.exp(-t*30)*1.1+lp(rng.normal(0,1,len(t)),420)*3*np.exp(-t*8)+np.sin(2*np.pi*np.cumsum(40+130*np.exp(-t*30))/SR)*np.exp(-t*4.2)*1.1
def boots(d=.22,b=1):t=tim(d);return lp(rng.normal(0,1,len(t)),300)*2.2*np.exp(-t*32)*b+noise(len(t),700,4200)*np.exp(-t*42)*.4
def thump(f=46):t=tim(.32);return np.sin(2*np.pi*np.cumsum(f*(1+.6*np.exp(-t*30)))/SR)*np.exp(-t*13)
# beds: rotor (a beat you feel), its air, rain, wind
beat=9.6;ph=(tt*beat)%1;blade=np.exp(-ph*7)*np.clip(ph/.03,0,1);rot=lp(rng.normal(0,1,N),170);rot/=np.abs(rot).max();air=noise(N,260,2100);tur=np.sin(2*np.pi*1180*tt+.6*np.sin(2*np.pi*3*tt))*.02+np.sin(2*np.pi*590*tt)*.02
ROT=rot*blade*2.0+np.sin(2*np.pi*48*tt)*blade*.55+air*(.12+.45*blade)*.5+tur
rain=noise(N,1800,9000)*(.8+.2*np.sin(2*np.pi*.23*tt));wind=noise(N,180,900)*(.6+.4*np.sin(2*np.pi*.19*tt+1))
for i in range(int(T*22)):t=tim(.02);P(noise(len(t),2500,9000)*np.exp(-t*260),rng.random()*T,-24-rng.random()*14,dry)
rain=rain*.35+dry*1.2
PR,C1,IM=E['press'],E['cut'],E['deck'];gR=np.zeros(N);gW=np.zeros(N);gr=np.zeros(N)
def seg(g,a,b,v,i=.05,o=.05):np.maximum(g,v*env(a,b,i,o),out=g)
# (rotor, rain, wind) for each shot; the numbers are how close we are
L=[(.55,.55,.3),(.20,.12,.05),(1,.5,.2),(1,.45,.2),(.05,0,0),(.04,0,0),(.04,0,0),(.75,.5,.3),(.55,0,.35),(.35,0,.3),(.65,0,.4),(1.1,0,.4),(0,0,0),(.04,0,0),(.03,0,0),(0,0,.06),(0,0,.06),(.45,.7,.7),(.8,.7,.4),(.45,.8,.3),(.6,.7,.6),(.95,.5,.2),(.85,.6,.5),(.7,.3,.2),(.7,.8,.5),(.28,.55,.25),(.85,.6,.4),(.30,.2,.1),(0,0,0),(0,0,0),(.10,.14,.12),(0,.5,.22),(0,.42,.16),(0,.38,.16),(0,0,.12),(0,0,.05),(.16,0,.16),(.14,0,.22)]
assert len(L)==len(C)-1,(len(L),len(C)-1)
for k,(a,b,c) in enumerate(L):seg(gR,C[k]-.02,C[k+1]+.02,a);seg(gr,C[k]-.02,C[k+1]+.02,b);seg(gW,C[k]-.02,C[k+1]+.02,c)
k28=C[28];hold=1-.0*tt;bed=ROT*.30*gR+rain*.16*gr+wind*.10*gW
# everything drains away while the hand goes to the button
fade=np.where(tt<w(26),1,np.where(tt<k28,1-.75*np.clip((tt-w(27))/(k28-w(27)),0,1),1));bed*=fade
pad=S.pad(T)*.04;pg=env(0,C[1],.8,.4)*.5+env(C[8],C[12]-.3,.8,.4)+env(C[15],C[17],.8,.4)*.7+env(C[17],C[25],1.2,.5)*.8+env(C[34],T,2.,.6)*1.1;pad*=pg
low=np.sin(2*np.pi*41*tt)*(.7+.3*np.sin(2*np.pi*.5*tt));bed+=low*.05*(env(C[25],k28,.6,.4)+env(C[9],C[11],.6,.2))
# 1-2: the button and the job
P(creak(2.2,30,46),.25,-20);P(click(1500),w(1,'button')-.02,-19)
P(clang(520,.5,10),end(3)-.12,-19)
P(twang(98,1.2),C[4]+.03,-21);P(clang(1900,.3,14),C[5]+.35,-25)
ton=w(5,'ton')-.02;P(wet(hit(44,1.3,.4),.2),ton+.12,-4);P(twang(60,1.4),ton+.02,-10);P(creak(1.0,60,40),ton+.3,-18)
sg=E['snag'];P(clang(620,.7,8),sg,-9);P(click(1100),sg,-14);P(creak(.6,40,90),C[7]+.1,-22)
ca=w(6,'holds')+.05;P(twang(66,1.4),ca,-6);P(hit(50,.9,.3),ca+.02,-8);P(creak(1.3,60,130),ca+.12,-14)
# Hawaii
P(water(2.2),C[8]-.1,-20);P(clang(690,.7,7),w(8,'hooked')+.07,-12)
dp=w(9,'dropped')-.05;P(water(2.8),dp+.42,-8);P(hit(38,1.2,.1),dp+.45,-7);P(twang(62,1.5),dp+.55,-6)
sn=E['snap'];P(creak(sn-C[11],70,240),C[11],-8);P(wet(bang(1.5),.3),sn,-3);P(twang(150,.7),sn+.02,-9);t=tim(.9);P(noise(len(t),500,5200)*np.sin(np.pi*t/.9)**2*(.5+.5*np.sin(2*np.pi*17*t)),sn+.06,-12)
P(wet(boots(.3),.5),C[12]+.02,-19)
# the cutter
bl=E['demo'];P(click(1500),w(12,'button'),-20);P(wet(bang(1.3),.2),bl,-3);P(clang(300,1.2,4.5),bl+.045,-7)
P(boots(.16,.6),w(14,'agree')+.02,-17)
# Oregon
sl=w(18,'rain')-.10;P(creak(sl-C[17]-.2,26,40),C[17]+.1,-19);P(water(3.2),sl-.02,-4);P(wet(hit(33,1.8,.15),.3),sl+.32,-2);P(clang(74,2.2,1.8),sl+.36,-12)
to=w(20,'touch');P(wet(boots(.26,1.2),.2),to,-7);P(clang(140,.6,9),to+.01,-17)
db=w(21,'drops')-.18;P(creak(1.1,30,22),db,-15);P(hit(30,1.8,.05),db+.95,-4);P(water(2.8),db+.72,-7)
df=C[23];P(creak(C[24]-df,40,110),df,-15)
sp=C[25]-C[24];t=tim(sp);P((np.sin(2*np.pi*np.cumsum(210+330*t/sp)/SR)*.25+np.sin(2*np.pi*np.cumsum(421+655*t/sp)/SR)*.18+noise(len(t),700,4600)*(.5+.5*np.sign(np.sin(2*np.pi*np.cumsum(22+34*t/sp)/SR)))*.4)*np.clip(t/.08,0,1),C[24],-9)
dg=w(24,'drags')-.05;P(twang(58,1.3),dg,-4);P(wet(hit(46,1.0,.5),.2),dg+.02,-3);t=tim(.55);P(noise(len(t),500,3000)*np.exp(-t*4)*(.6+.4*np.sin(2*np.pi*31*t)),dg+.04,-11);P(creak(1.0,80,150),dg+.25,-15)
# you can't see him: a heart, slowing down
for a in(w(25)+.25,w(25)+1.25,w(26)+.65,w(26)+1.75,w(27)+.55,w(27)+1.6):
    if a<PR-.55:P(thump(50),a,-7);P(thump(43),a+.23,-11)
P(creak(C[27]-C[26],70,120),C[26],-16);P(click(900,.1),w(27,'let')+.42,-13)
# you press it
P(click(1300,.10),PR,-9);P(wet(bang(1.9),.35),C1+.05,1);P(clang(210,1.6,3.4),C1+.10,-5)
P(twang(190,.5),E['fall'],-16);t=tim(1.0);P(noise(len(t),400,2600)*np.exp(-t*3.2)*(.5+.5*np.sin(2*np.pi*(6+5*t)*t)),E['fall']+.02,-17)
P(wet(hit(48,1.2,.6),.25),IM,-1);P(boots(.3,1.4),IM+.01,-5);P(clang(116,1.1,5),IM+.02,-13)
for i in range(7):P(clang(900+240*rng.random(),.18,26),IM+.10+i*.055*(1+.3*rng.random()),-20-i)
P(boots(.2),w(31,'got')+.55,-14);P(boots(.2),w(31,'got')+.95,-15)
P(water(3.0),C[34],-25)
for k in(0,1,2,3):t=tim(.2);P(noise(len(t),1800,6500)*np.sin(np.pi*t/.2)**.6*.6,w(32,'credit')+.05+k*(end(32)-w(32,'credit')-.1)/4,-21)
sp=np.abs(v);sp=lp(sp,9);k=np.clip(sp/.10,0,1);hp=butter(2,28,'high',fs=SR,output='sos');fx=sosfilt(hp,fx)
quiet=1-.985*env(PR-.42,PR-.005,.34,.004)*1.0;still=1-.96*env(C1+1.0,IM-.01,.35,.004)
bed*=quiet;pad*=quiet*still
x=v+(pad+bed)*(1-.52*k)+fx*.62*(1-.50*k)
f=int(.6*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*.98);sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
