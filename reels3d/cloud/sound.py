"""Mix for "How to walk on a cloud": voice, wind, a little music, and the weight of whatever lands on screen. The music drops out
before each fall and before the first step, so the step is heard alone.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,re,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=S.SR
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts']+[J['dur']];T=J['dur'];E=J.get('ev',{})
bare=lambda q:re.sub(r'[^a-z0-9]','',q.lower())
w=lambda i,s=None:tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
end=lambda i:tl[i]['e'];N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
# even out the sentences (60% of the way), so a soft line is not lost under the effects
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
def boots(d=.22,b=1):t=tim(d);return lp(rng.normal(0,1,len(t)),300)*2.2*np.exp(-t*32)*b+noise(len(t),700,4200)*np.exp(-t*42)*.4
def thump(f=46):t=tim(.32);return np.sin(2*np.pi*np.cumsum(f*(1+.6*np.exp(-t*30)))/SR)*np.exp(-t*13)
def whoosh(d=.7,a=300,b=4200):t=tim(d);return noise(len(t),a,b)*np.sin(np.pi*t/d)**2
def rise(d,f0,f1):t=tim(d);f=f0*(f1/f0)**(t/d);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(t/.05,0,1)*np.clip((d-t)/.03,0,1)
def step():t=tim(.13);return lp(rng.normal(0,1,len(t)),420)*1.8*np.exp(-t*44)+noise(len(t),900,4200)*np.exp(-t*70)*.3
def whump(d=1.2):t=tim(d);return lp(rng.normal(0,1,len(t)),190)*3.2*np.exp(-t*5.5)*np.clip(t/.02,0,1)+np.sin(2*np.pi*np.cumsum(38+60*np.exp(-t*16))/SR)*np.exp(-t*4.2)+.35*noise(len(t),300,2600)*np.exp(-t*12)
def drop(f=900,d=.16):t=tim(d);return np.sin(2*np.pi*np.cumsum(f*(1+1.1*(t/d)**2))/SR)*np.exp(-t*26)          # a drop of water
def pop(d=.5):t=tim(d);return np.sin(2*np.pi*np.cumsum(150+520*np.exp(-t*30)[::1])/SR)*np.exp(-t*13)+noise(len(t),300,3000)*np.exp(-t*60)*.6
def silk(d=.5):t=tim(d);return noise(len(t),2600,9000)*np.sin(np.pi*t/d)**2
def hush(d=1.3):t=tim(d);return noise(len(t),160,1500)*np.clip(t/.05,0,1)*np.exp(-t*3.4)+.5*np.sin(2*np.pi*np.cumsum(44+30*np.exp(-t*20))/SR)*np.exp(-t*6)   # a foot in deep snow
def bell(f=640,d=1.0):t=tim(d);return sum(k*np.sin(2*np.pi*f*q*t)*np.exp(-t*a) for q,k,a in((1,.8,5),(1.51,.6,7),(2.37,.5,9),(3.1,.3,13)))
def pluck(f,d=1.6):t=tim(d);return sum(np.sin(2*np.pi*f*k*t)/k**1.7*np.exp(-t*(2.2+1.5*k)) for k in(1,2,3,4))*np.clip(t/.004,0,1)
def trumpet(d=1.0):t=tim(d);f=330+190*np.sin(np.pi*np.clip(t/d,0,1))**.6+14*np.sin(2*np.pi*27*t);ph=2*np.pi*np.cumsum(f)/SR;return bp(sum(np.sin(ph*k)/k**.7 for k in range(1,9)),350,3800)*np.sin(np.pi*t/d)**.7*.4
S_=lambda i:w(i)-.05
wind=noise(N,140,950)*(.62+.38*np.sin(2*np.pi*.17*tt+1));high=noise(N,900,4200)*(.6+.4*np.sin(2*np.pi*.31*tt));fire=noise(N,60,700)*(.6+.4*np.abs(np.sin(2*np.pi*3.1*tt+2*np.sin(2*np.pi*.7*tt))));mist=noise(N,1800,7000)
gW=np.zeros(N);gH=np.zeros(N);gF=np.zeros(N);gM=np.zeros(N)
def seg(g,a,b,v,i=.05,o=.05):p,q=max(0,int(a*SR)),max(0,int(b*SR));z=tt[p:q];np.maximum(g[p:q],v*np.clip((z-a)/i,0,1)*np.clip((b-z)/o,0,1),out=g[p:q])
F=E['fire'][0]
for a,b,x,y in[(0,S_(4),.55,.1),(E['drop'],E['jerk'],1.3,1.3),(S_(4),S_(6),.45,.05),(S_(6),S_(10),.22,0),(S_(10),S_(11),.7,.5),(S_(13),S_(16),.4,.05),(S_(16),E['lift'],.18,0),(E['lift'],S_(21),.8,.6),(S_(21),S_(22),.3,0),(S_(25),S_(26),.15,0),(S_(26),E['fold'],.45,.08),(E['fold'],S_(30),.75,.35),(S_(30),S_(31),.5,.1),(S_(31),S_(32),.12,0),(S_(32),S_(34),.5,.1),(S_(34),S_(38),.95,.55),(S_(38),S_(40),.3,0),(S_(40),E['step']-.45,.18,0),(S_(41),S_(45),.30,.03),(S_(45),S_(46),.3,0),(E['rain']-1,S_(46),.7,.3),(S_(46),S_(47),.12,0),(S_(47),S_(49),.35,.05),(S_(49),w(49,'stops')+.15,.9,.5),(E['sink'],S_(51),1.25,1.2),(S_(53),S_(57),.25,0),(S_(57),S_(60),.3,.02),(S_(60),S_(61),.4,.1),(S_(61),S_(62),.35,.03),(S_(62),T-.3,.12,0)]:
    seg(gW,a-.02,b+.02,x);seg(gH,a-.02,b+.02,y)
for a,b,x in[(F,S_(56),1.),(S_(56),S_(57),1.),(S_(60),S_(61),.55),(S_(62),E['bump']+.33,.55)]:seg(gF,a,b,x)
seg(gM,E['uopen'],S_(47),1.,.1);seg(gM,E['rain'],E['uopen']+.1,.6,.2);seg(gM,E['plug'],S_(46),.5,.1)
a,b=S_(56),S_(57);m=(tt>a)&(tt<b);gW[m]=1.1+.4*np.sin(2*np.pi*1.4*tt[m]);gH[m]=.7
bed=wind*.12*gW+high*.050*gH+fire*.13*gF+mist*.035*gM
low=np.sin(2*np.pi*39*tt)*(.7+.3*np.sin(2*np.pi*.45*tt))
# the pad stops dead for each fall and for the first step
stop=np.ones(N)
for a,b in[(E['drop']-.25,E['jerk']+.6),(E['fold']-.25,E['parcel']),(S_(40),E['step']+.25),(w(49,'stops'),S_(51)),(E['clunk']-.5,E['clunk']+.1),(E['bump']-.1,T)]:stop=np.minimum(stop,1-env(a,b,.12,.4))
bed+=S.pad(T)*.045*(.8+.5*env(E['step'],S_(42),1,1)+.5*env(S_(57),S_(62),1,1))*stop+low*.055*(env(E['up'],S_(35),.5,.5)+env(S_(47),w(49,'stops'),1.5,.1)*1.2+env(S_(51),E['clunk']-.4,.6,.1)*1.3+env(S_(53),S_(56),.4,.5)*.8)
# a small tune: it arrives with the wheel, opens up for the walk, and comes back at the end
SC=[261.6,293.7,329.6,392.0,440.0,523.3,587.3,659.3,784.0]
def tune(a,b,pat,step,db):
    n=0;t=a
    while t<b:
        k=pat[n%len(pat)]
        if k is not None:P(wet(pluck(SC[k]),.35),t,db);
        if n%8==0:P(wet(pluck(SC[k or 0]/4,2.4),.2),t,db+3)
        t+=step;n+=1
tune(S_(11),S_(13)-.3,[0,2,4,2],.26,-24);tune(S_(16),E['spider']-.1,[4,None,2,None],.22,-25);tune(E['lift'],S_(21)-.4,[0,2,3,5,4,3,5,7],.21,-22)
tune(S_(22),S_(25)-.2,[0,3,4,5,4,3],.24,-25);tune(S_(26),S_(28),[0,2,4,5],.24,-24);tune(E['tight']+.3,E['jump']-.2,[0,2,4,7],.2,-23)
tune(end(41)-.05,S_(42)-.2,[0,3,4,7,5,4,3,2,0,3,5,8,7,5,4,3],.24,-16);tune(S_(57),S_(61),[0,3,4,7,5,4,3,2],.24,-19);tune(S_(61),S_(62)-.2,[7,None,5,None,4,None,3,None],.24,-20)
# elephants: every one lands with its whole weight, the first the hardest
for i,a in enumerate(E['land']):P(hit(44-(i%4)*3,1.0,.25),a,2 if i==0 else -7-i*.45)
P(wet(whump(1.6),.4),.0,-1);P(wet(trumpet(),.4),w(0,'elephants')+.55,-19)
# down through it, and the rope
P(rise(max(.3,E['jerk']-E['drop']),900,160),E['drop'],-21);P(wet(whump(1.0),.2),E['drop']+.02,-4);P(whoosh(.7,200,3800),E['drop']+.02,-4)
P(wet(hit(38,1.4,.5),.3),E['jerk'],3);P(twang(66,1.2),E['jerk']+.01,-6);P(creak(.8,60,120),E['jerk']+.1,-13)
for i in range(3):P(creak(.35,50,90),S_(4)+.3+i*1.5,-20)
P(whoosh(1.1,140,1700),S_(6)+.0,-9)
for i in range(26):P(drop(700+900*rng.random()),S_(6)+.9+i*(S_(10)-S_(6)-1)/26+.1*rng.random(),-25+4*rng.random())
P(wet(drop(330,.4),.4),S_(8)+.2,-12);P(rise(.9,110,330),S_(10)+.3,-24);P(whoosh(1.4,200,2600),S_(10)+.2,-9)
for i in range(int((S_(13)-S_(11))/.42)):P(step(),S_(11)+.1+i*.42,-14)
# bursting into drops
P(rise(.5,200,900),E['burst']-.5,-23);P(wet(pop(.6),.4),E['burst'],1);P(whoosh(.8,500,6000),E['burst'],-7)
for i in range(30):P(drop(900+1500*rng.random(),.12),E['burst']+.08+1.6*rng.random()**1.6,-20)
P(wet(hit(50,.9,.2),.2),w(15,'only'),-5)
# the spider
P(wet(pop(.35),.2),E['spider'],-7);P(boots(.12,.5),E['spider']+.05,-9)
for i in range(5):P(silk(.4),E['silk']+i*.10,-19)
P(whoosh(1.3,160,2600),E['lift']-.2,-6);P(rise(1.0,220,660),E['lift'],-25)
P(low[:int(1.6*SR)]*np.exp(-tim(1.6)*1.5),S_(21)+.1,-8);P(whoosh(2.4,90,500),S_(21)+.1,-8)
P(whoosh(1.6,200,1500),S_(23)-.1,-12);P(wet(bell(980,.8),.4),w(24,'york')+.1,-20)
P(wet(boots(.25,1.2),.2),E['bread'],-3);P(clang(1300,.8,6),E['bread']+.02,-19);P(creak(.6,60,110),E['bread']+.05,-22)
for i in range(9):P(twang(160+22*i,.35),S_(26)+.2+i*.22,-27)
for i in range(3):P(twang(120,.4),S_(28)+.35+i*.5,-22)
# it folds: a breath in, then the whole net shuts
P(whoosh(.95,120,2600),E['fold']-.05,-3);P(rise(.8,420,110),E['fold'],-22);P(wet(whump(1.5),.3),E['fold']+.74,3);P(twang(58,1.2),E['fold']+.76,-9)
for i in range(4):P(creak(.4,45,85),E['parcel']+.6+i*1.2,-19)
# the wheel
P(creak(.35,120,300),E['popw']-.35,-14);P(wet(pop(.5),.2),E['popw'],-2);P(clang(760,1.0,5),E['popw']+.01,-12)
P(whoosh(.7,120,1600),E['snap']-.62,-4);P(wet(hit(34,2.0,.7),.35),E['snap'],5);P(wet(clang(210,1.9,2.4),.4),E['snap']+.01,-5)
for i in range(8):P(twang(82+9*i,.5),E['snap']+.55+i*max(.05,(E['tight']-E['snap']-.55)/8),-17)
P(wet(twang(70,1.6),.4),E['tight'],-3);P(clang(1200,.7,6),E['tight'],-19)
P(boots(.14,.5),E['jump'],-12);P(wet(hit(54,.8,.2),.2),E['jump']+.62,-2);P(twang(64,1.2),E['jump']+.62,-9)
# up into the cloud
P(wet(whump(1.8),.3),E['up'],1);P(whoosh(1.8,120,2600),E['up'],-4)
P(rise(1.2,300,130),w(35,'sink')-.1,-24);P(rise(1.2,130,300),w(36,'rise')-.1,-24);P(wet(bell(523,1.4),.5),S_(37)+1.1,-17)
for i in range(34):P(drop(800+1500*rng.random(),.12),S_(38)+.15+i*.085+.05*rng.random(),-22)
P(whoosh(2.0,300,4200),S_(39)+.5,-17)
# the first step, on its own
P(wet(hush(1.6),.5),E['step'],4);P(wet(pluck(SC[0]/2,3),.5),E['step']+.02,-7);P(wet(pluck(SC[4]/2,3),.5),E['step']+.03,-10)
d=.62
for a,b in[(S_(41),S_(42)),(S_(57),S_(58)),(S_(61),S_(62))]:
    t=a+.25
    while t<b-.2:P(hush(.45),t,-10);t+=d
# water
P(boots(.2,.7),E['splash'],-4);P(water(1.5),E['splash'],-6)
for i in range(6):P(drop(500+500*rng.random(),.2),E['splash']+.3+i*.25,-17)
P(water(3.0)*np.linspace(.3,1,int(3.0*SR)),S_(43)+1.0,-20);P(wet(drop(420,.35),.5),S_(44)+.12,-8);P(wet(drop(360,.35),.5),S_(44)+.85,-12)
P(creak(.5,120,260),E['plug']-.55,-16);P(wet(pop(.7),.35),E['plug'],4);P(water(2.4),E['plug']+.05,-4)
for i in range(9):P(drop(260+40*i+80*rng.random(),.2),E['plug']+.25+i*.09,-13)
P(boots(.12,.4),E['rain']-.2,-12);P(whoosh(.35,200,2600),E['uopen']-.2,-8);P(wet(whump(.5),.1),E['uopen'],-6)
# the cloud dies: a clock, the air stops, silence, the drop
a=S_(48)+.2;n=0
while a<S_(49)-.2:P(click(1500 if n%2 else 1200),a,-16);a+=.25;n+=1
P(rise(.7,260,70),w(49,'stops'),-17);P(creak(.7,40,70),E['sink']-.4,-11)
P(wet(whump(1.6),.3),E['sink'],1);P(rise(max(.5,S_(51)-E['sink']),500,120),E['sink'],-22);P(whoosh(1.4,160,3000),E['sink'],-4)
# the switch
P(whoosh(.7,200,2400),w(51,'die')-.3,-12);P(creak(.4,70,120),E['clunk']-.5,-13);P(wet(hit(36,1.8,.9),.45),E['clunk'],5);P(wet(clang(160,1.6,3),.4),E['clunk'],-3);P(click(900),E['clunk'],-3)
for i,a in enumerate(E['fire']):P(wet(whump(1.1),.15),a,0-i*1.2);P(whoosh(.5,300,3000),a,-11)
P(wet(whump(1.6),.4),E['bloom'],-4);P(whoosh(1.5,200,2600),E['bloom'],-7);P(rise(1.0,220,520),E['bloom'],-25)
P(wet(clang(330,.8,6),.2),w(56,'tornado')+.25,-14)
P(boots(.1,.3),end(58)+.02,-14);P(wet(clang(900,.9,5),.3),S_(59)+.1,-20);P(wet(whump(1.3),.2),end(60)-.02,-1)
# the cow
for i in range(4):P(wet(bell(560+20*(i%2),.7),.2),S_(62)+.9+i*.62,-19)
P(wet(bell(600,1.0),.2),E['bump'],-13);P(boots(.15,.6),E['bump'],-8);P(wet(hit(40,1.0,.9),.3),E['bump']+.34,4);P(clang(190,.8,5),E['bump']+.34,-5)
sk=lp(np.abs(v),7);kk=np.clip(sk/.055,0,1);fx=sosfilt(butter(2,28,'high',fs=SR,output='sos'),fx)
x=v+.75*bed*(1-.60*kk)+fx*.62*(1-.74*kk)
off=int((E['bump']+.52)*SR);x[off:]*=np.exp(-np.arange(N-off)/SR*9)
f=int(.06*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*.98);sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
