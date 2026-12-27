"""Mix for "The umbrella that needs a hole": voice, wind, cloth, the creak of every swing, and only the sounds of what is on
screen. The wind drains away before the knife goes in, so the cut is heard alone; it stops again when the swinging stops.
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
def beep(f,d=.16):t=tim(d);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*3*f*t))*np.clip(t/.008,0,1)*np.clip((d-t)/.02,0,1)
def whoosh(d=.7,a=300,b=4200):t=tim(d);return noise(len(t),a,b)*np.sin(np.pi*t/d)**2
def rise(d,f0,f1):t=tim(d);f=f0*(f1/f0)**(t/d);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(t/.05,0,1)*np.clip((d-t)/.03,0,1)
def step():t=tim(.13);return lp(rng.normal(0,1,len(t)),420)*1.8*np.exp(-t*44)+noise(len(t),900,4200)*np.exp(-t*70)*.3
def rip(d,a=700,b=6500):                          # cloth tearing: many tiny snaps, thicker as it runs
    n=int(d*SR);x=np.zeros(n);u=0.
    while u<d-.02:
        g=noise(int(.012*SR),a,b)*np.exp(-tim(.012)[:int(.012*SR)]*260);i=int(u*SR);m=min(len(g),n-i);x[i:i+m]+=g[:m]*(.45+.55*rng.random());u+=.004+.010*rng.random()*(1-.5*u/d)
    return x+.25*noise(n,a,b)*np.clip(tim(d)/.05,0,1)[:n]
def flap(d=.22,a=90,b=900):t=tim(d);return noise(len(t),a,b)*np.exp(-t*22)*np.clip(t/.008,0,1)+.6*lp(rng.normal(0,1,len(t)),160)*np.exp(-t*18)
def whump(d=1.2):t=tim(d);return lp(rng.normal(0,1,len(t)),190)*3.2*np.exp(-t*5.5)*np.clip(t/.02,0,1)+np.sin(2*np.pi*np.cumsum(38+60*np.exp(-t*16))/SR)*np.exp(-t*4.2)+.35*noise(len(t),300,2600)*np.exp(-t*12)
wind=noise(N,140,950)*(.62+.38*np.sin(2*np.pi*.17*tt+1));high=noise(N,900,4200)*(.6+.4*np.sin(2*np.pi*.31*tt));cloth=noise(N,70,520)*(.5+.5*np.abs(np.sin(2*np.pi*6.3*tt+2*np.sin(2*np.pi*1.1*tt))))
gW=np.zeros(N);gH=np.zeros(N);gC=np.zeros(N)
def seg(g,a,b,v,i=.05,o=.05):np.maximum(g,v*env(a,b,i,o),out=g)
S_=lambda i:w(i)-.05
# wind, rushing air and cloth, by story time
for a,b,x,y,z in[(0,S_(1),.8,.3,.5),(S_(1),E['flash'],.35,0,.35),(E['flash'],S_(4),.55,0,0),(S_(4),S_(5),.9,.8,.3),(S_(5),E['splat'],1.1,1.3,.2),(E['splat'],S_(6),.12,0,0),(S_(6),E['jump'],.4,0,.35),(E['jump'],E['opn'],1.0,1.2,.3),(E['opn'],S_(12),.6,.25,.5),(S_(12),S_(13),.75,.2,.1),(S_(13),S_(16),.35,.05,.2),(S_(16),S_(19),.6,.15,.45),(S_(19),S_(24),.35,.1,.5),(S_(24),S_(27),.8,.35,.6),(S_(27),S_(29),.5,.15,.4),(S_(29),S_(31),.7,.25,.6),(E['cut1'],S_(36),.55,.5,.25),(S_(36),E['still'],.45,.12,.25),(E['still'],S_(39),.10,0,.05),(S_(39),E['land'],.35,.05,.2),(E['land'],S_(41),.12,0,.05),(S_(41),E['rel'],.4,0,.1),(E['rel'],S_(45),.6,.3,.4),(S_(45),S_(46),.8,.45,.7),(S_(48),S_(50),.45,.12,.3),(S_(50),T,.18,0,0)]:
    seg(gW,a-.02,b+.02,x);seg(gH,a-.02,b+.02,y);seg(gC,a-.02,b+.02,z)
# the wind drains away as the knife comes up
k0,k1=S_(31),w(31,'holding');q=1-.93*np.clip((tt-k0)/(k1-k0),0,1);m=(tt>=k0)&(tt<E['cut1']);gW[m]=.7*q[m];gH[m]=.2*q[m];gC[m]=.5*q[m]
bed=wind*.12*gW+high*.050*gH+cloth*.13*gC
low=np.sin(2*np.pi*39*tt)*(.7+.3*np.sin(2*np.pi*.45*tt))
pg=env(S_(2),S_(4),.6,.3)*.7+env(S_(6),E['jump'],.6,.05)*.8+env(E['opn'],S_(13),.4,.6)*.9+env(S_(18),S_(24),1.2,.4)*.7+env(S_(27),S_(31)+.6,.8,.8)*.9+env(S_(32),E['still'],.6,.6)*1.0+env(S_(40),S_(45)+1,.7,.6)*1.1+env(S_(46),T,.8,.8)*1.1
bed+=S.pad(T)*.045*pg+low*.050*(env(S_(24),S_(31),1.6,.6)+env(k0,E['cut0']-.35,1,.12)*1.2+env(S_(13),S_(15),.8,.2)*.8)
# every swing: the pole creaks at the end of it, the cloth thuds full of air
def swing(t0,t1,db,ph=E['sw0'],om=E['om']):
    n=0
    while True:
        a=ph+(n+.5)*np.pi/om;n+=1
        if a>t1:break
        if a>t0:P(wet(creak(.5,45,95),.2),a-.35,db);P(whump(.7),a-.05,db+4);P(whoosh(.9,120,1300),a+.25,db+2)
swing(0,S_(1),-15,ph=.1);swing(E['sw0'],S_(19),-17);swing(S_(19),S_(24),-13);swing(S_(24),S_(29),-11);swing(S_(29),k0+.3,-12);swing(S_(32),S_(36),-16);swing(S_(36),E['still']-1.2,-20)
P(whump(),.0,-8);P(click(1500),w(1,'cut'),-14);P(clang(1500,.7,7),w(1,'cut'),-23)
# back one minute
P(rise(.55,900,140),E['flash']-.45,-22);P(whoosh(.7,300,5000),E['flash']-.4,-9)
# the small one
P(flap(.3,200,1800),S_(4)+.12,-9);P(wet(flap(.35,150,3000),.2),E['flip'],-4);P(twang(150,.6),E['flip']+.01,-15)
for i in range(14):P(flap(.14,150,1800),E['flip']+.15+i*.085,-15)
P(rise(max(.4,E['splat']-S_(5)-.8),110,430),S_(5)+.8,-25)
P(wet(hit(36,1.8,.8),.35),E['splat'],2);P(wet(bang(1.1),.3),E['splat']+.01,-6);P(clang(700,.7,6),E['splat']+.05,-17);P(clang(980,.5,8),E['splat']+.32,-22)
# the big one
P(whoosh(1.0,120,1800),E['open6']-.9,-12);P(wet(whump(1.3),.2),E['open6'],-3);P(boots(.2,.7),E['jump']+.02,-12);P(rise(E['opn']-E['jump'],95,300),E['jump'],-25)
P(wet(whump(1.6),.35),E['opn']-.03,3);P(twang(62,1.3),E['opn'],-11);P(creak(.7,60,110),E['opn']+.1,-15)
P(wet(clang(520,.9,5),.3),w(10,'twenty'),-15)
# hands
for i in range(int((S_(15)-S_(13))*1.6)):P(thump(50),S_(13)+i/1.6,-10+i*.25)
for i in range(6):P(creak(.16,120,210),E['slip']+.15+i*.27,-15)
P(wet(click(1700),.3),E['clk'],-5);P(clang(2100,.35,13),E['clk']+.01,-17);P(boots(.2),E['clk']+.05,-14)
# glass
P(clang(1900,1.3,3.5),w(24,'glass'),-22)
P(rise(1.0,300,80),w(26,'drop')-.1,-22);P(wet(hit(34,1.6,.1),.4),w(26,'drop')+.05,-6)
# climb
d=(E['cl1']-E['cl0'])/10
for i in range(10):P(boots(.16,.5),E['cl0']+i*d,-15);P(creak(.22,60,120),E['cl0']+i*d+.08,-19)
# the knife: a breath of steel, a wait, and the cut on its own
P(clang(2300,1.1,4.5),w(31,'knife'),-19);t=tim(.35);P(noise(len(t),2500,8000)*np.sin(np.pi*t/.35)**2,w(31,'knife')-.12,-22)
for i in range(3):P(thump(46),E['cut0']-1.05+i*.42,-6)
P(boots(.12,.4),E['cut0']-.01,-3);P(rip(.18),E['cut0'],-3)
P(rip(E['cm']-E['cut0']-.15),E['cut0']+.15,-7);P(rip(E['cut1']-E['cm'],500,5200),E['cm'],-5)
P(wet(whump(1.8),.4),E['cut1'],3);P(whoosh(1.6,250,3800),E['cut1']-.2,-3);P(rip(.25),E['cut1']-.1,0)
t=tim(S_(36)-E['cut1']);P(noise(len(t),350,2400)*np.exp(-t*.45)*np.clip(t/.1,0,1),E['cut1']+.1,-17)
# the ground
P(wet(hit(48,1.0,.3),.2),E['land'],0);P(boots(.25),E['land']+.02,-5);P(wet(whump(1.4),.2),E['land']+1.9,-9)
# Paris
P(wet(twang(90,.8),.3),E['rel'],-8);P(boots(.12),E['rel']-.02,-6);P(wet(whump(1.4),.3),E['rel']+.72,-1)
om=2*np.pi/4.2
for n in range(8):
    a=S_(42)+(n+.5)*np.pi/om
    if S_(43)<a<S_(46)-.2:g=-9 if a>S_(45) else -14;P(wet(creak(.7,38,85),.3),a-.35,g);P(whoosh(1.0,100,1200),a+.2,g+2)
P(thump(50),w(44,'no'),-6)
# the pen
a=S_(46)+.1
while a<E['hole2']-.1:t=tim(.16+.12*rng.random());P(noise(len(t),2200,7500)*np.sin(np.pi*np.arange(len(t))/len(t)),a,-27);a+=.24+.1*rng.random()
t=tim(.75);P(noise(len(t),1700,6500)*np.sin(np.pi*t/.75)**.6,E['hole2'],-20)
P(wet(clang(880,1.2,4),.4),w(49,'still'),-20)
# just an umbrella
P(whoosh(.7,200,2600),E['gust']-.45,-7);P(wet(flap(.4,150,3000),.15),E['gust'],-2);P(twang(160,.7),E['gust']+.01,-13)
sk=lp(np.abs(v),9);kk=np.clip(sk/.10,0,1);fx=sosfilt(butter(2,28,'high',fs=SR,output='sos'),fx)
x=v+bed*(1-.50*kk)+fx*.60*(1-.50*kk)
f=int(.7*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*.98);sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
