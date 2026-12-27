"""Mix for "A slide from the 100th floor": voice, the hiss of the slide, the wind up there, and only the sounds of what is on
screen. Weight comes from quiet: everything stops before "The landing" and when the liquid stands still.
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
assert len(C)==36,len(C)
wind=noise(N,160,900)*(.6+.4*np.sin(2*np.pi*.19*tt+1));hiss=noise(N,900,6500);rum=lp(rng.normal(0,1,N),150);rum/=np.abs(rum).max()
# each steel plate has a seam: a soft tick under the rider, faster with speed
gW=np.zeros(N);gH=np.zeros(N)
def seg(g,a,b,v,i=.05,o=.05):np.maximum(g,v*env(a,b,i,o),out=g)
#   (wind, slide hiss) for each shot
L=[(.35,0),(.12,0),(.6,0),(1,0),(0,0),(.6,.55),(.8,0),(.8,0),(.3,0),(.7,0),(.35,.6),(.3,.75),(.4,.7),(.6,0),(.35,.6),(.3,.5),(.2,0),(.2,0),(.5,.5),(0,0),(.25,.45),(.15,.12),(.4,1),(.35,.25),(.06,0),(.3,0),(.4,.9),(0,0),(.12,0),(.2,0),(.25,.2),(.5,0),(.15,0),(.15,0),(.25,0)]
for k,(a,b) in enumerate(L):seg(gW,C[k]-.02,C[k+1]+.02,a);seg(gH,C[k]-.02,C[k+1]+.02,b)
# the straight run gets louder as it speeds up; the ride down slows to nothing; the ending child slides once
q=np.clip((tt-C[7])/(E['hit']-C[7]),0,1);gH=np.maximum(gH,(.25+1.3*q**1.4)*env(C[7],E['hit'],.05,.02));gW=np.maximum(gW,(1.6*q**1.5)*env(C[7],E['hit'],.05,.02))
gH=np.maximum(gH,.7*np.clip((E['down']-tt)/2.2,0,1)*env(C[16],E['down']+.05,.05,.05));gH=np.maximum(gH,.45*np.clip((E['stop']-tt)/1.0,0,1)*env(C[28],E['stop']+.02,.02,.02));gH=np.maximum(gH,.45*env(E['kid'],E['kid']+1.1,.25,.2))
v0=np.clip((tt-C[12])/(E['stp']-C[12]),0,1);gH*=np.where((tt>=C[12])&(tt<C[13]),.35+.65*v0,1)
sp=np.where((tt>=C[7])&(tt<C[8]),4+12*q,np.where((tt>=C[12])&(tt<C[13]),1.2+2.3*v0,3.4));tp=(np.cumsum(sp)/SR)%1;tick=np.exp(-tp*30)*lp(rng.normal(0,1,N),500);tick/=np.abs(tick).max()
bed=wind*.11*gW+(hiss*.075+rum*.20)*gH+tick*.10*np.clip(gH,0,1)
# music: a low pad that leaves for the quiet moments
low=np.sin(2*np.pi*41*tt)*(.7+.3*np.sin(2*np.pi*.5*tt))
pg=env(0,C[4],.6,.4)*.6+env(C[5],C[8]-.1,.8,.3)*.7+env(C[9],C[16],.8,.8)*.8+env(C[18],C[20],.5,.3)*.8+env(C[20],C[24]-.25,.4,.12)+env(C[25],E['still']-.5,.8,.5)*.9+env(C[29],C[31],1.4,.8)*1.1+env(C[32],T,1.2,.8)*1.2
bed+=S.pad(T)*.045*pg+low*.045*(env(C[20],C[24]-.25,1.2,.1)+env(C[7],E['hit'],1,.02))
# 1: the alarm
t0=w(1)-.02
for i in range(8):
    a=t0+i*.36
    if a<C[3]-.1:P(wet(beep(940 if i%2 else 740,.2),.35),a,-19-(4 if a>C[2] else 0))
P(whoosh(1.6,150,1600),C[3]+.35,-13);P(wet(hit(40,1.5,.1),.3),C[3]+.75,-10)
# 2: feet on the stairs
for i in range(int((C[5]-C[4])*9)):P(step(),C[4]+rng.random()*(C[5]-C[4]-.15),-21-rng.random()*7)
P(whoosh(.5),C[5]-.2,-15)
# 3: straight, and the ground
P(click(700),w(6,'sums'),-18);P(rise(E['hit']-C[7],90,420),C[7],-26)
P(wet(hit(36,1.8,.8),.35),E['hit'],2);P(wet(bang(1.2),.3),E['hit']+.01,-5);P(clang(160,1.2,4),E['hit']+.02,-13)
# 4: the slide coils up
tw=E['twist']-.15;P(rise(1.5,130,620),tw,-23);P(whoosh(1.5,250,3200),tw,-10)
for i in range(16):P(clang(420+22*i,.16,26),tw+1.5*(1-(1-i/16)**.7),-24+i*.3)
P(wet(hit(46,1.3,.4),.3),tw+1.55,-3);P(clang(118,1.4,3.5),tw+1.56,-12)
# 5-6: pushed, held, and the limit
P(whoosh(.35),w(9,'thrown')-.1,-15);P(thump(54),w(9,'wall')-.02,-8);t=tim(1.3);P(noise(len(t),700,3600)*np.sin(np.pi*t/1.3)*(.6+.4*np.sin(2*np.pi*23*t)),w(10,'harder'),-20)
P(rise(E['stp']-C[12],150,440),C[12],-28);P(wet(clang(520,.9,5),.3),E['stp']+.02,-12);P(thump(60),E['stp']+.02,-7)
P(click(1300),w(13,'tenth'),-15);P(click(1300),w(13,'hundredth'),-15);P(thump(58),w(14,'same'),-11)
# 7: the kettle
k=E['kettle'];d=C[15]-k;t=tim(d);P((noise(len(t),250,1500)*.6+noise(len(t),1800,5200)*.4)*np.clip(t/.3,0,1)*(.7+.3*np.sin(2*np.pi*11*t))*np.clip((d-t)/.08,0,1),k,-19);P(clang(880,.4,13),k,-16)
t=tim(1.5);P(noise(len(t),2500,9000)*np.exp(-t*2.4)*np.clip(t/.05,0,1),w(16,'soaks')-.1,-22)
# 8: down, and up, and down again
P(boots(.2,.7),E['down'],-14);f=E['fall'];P(whoosh(.5,120,900),f-.55,-20);P(wet(hit(50,.9,.3),.2),f-.02,-5);P(boots(.25),f+.03,-9);P(boots(.2),f+.17,-13)
# 9: the turns, and the liquid
for i in range(33):P(click(620+14*i,.05),E['turn0']+(i+.5)/33*(E['turn1']-E['turn0']),-24+i*.18)
P(thump(48),E['turn1']-.05,-8)
def swirl(a,b,rate):
    d=b-a;t=tim(d);r=rate(t/d);ph=np.cumsum(r)/SR;x=noise(len(t),130,900)*(.35+.65*(.5+.5*np.sin(2*np.pi*ph))**2)+.25*noise(len(t),900,2400)*(.5+.5*np.sin(2*np.pi*ph+1))**3
    return x*np.clip(t/.15,0,1)*np.clip((d-t)/.05,0,1)*np.clip(r/rate(np.zeros(1))[0],0,1)**.7
P(swirl(C[19],C[20],lambda u:1.9-0*u),C[19],-12)
# 10: three, two, one
a=w(25,'next');b=end(25)+.25
for i in range(3):P(thump(52),a+(b-a)*i/2.99,-6);P(click(1000),a+(b-a)*i/2.99,-17)
for i in range(3):P(thump(50),C[21]+.05+i*.42,-9);P(thump(43),C[21]+.21+i*.42,-13)
t=tim(C[23]-C[22]);P(rise(C[23]-C[22],80,260),C[22],-22)
P(wet(hit(34,2.2,.1),.4),C[23]+.02,-5)
# 11: the bend turns over
ow=E['other']-.55;P(creak(.9,50,130),ow,-14);P(whoosh(.9,150,2400),ow+.05,-10);P(wet(hit(42,1.5,.5),.3),ow+.95,-2);P(clang(104,1.7,3),ow+.96,-10)
P(swirl(C[27],E['still'],lambda u:1.9*(1-np.clip(u,0,1)**1.3)+.0),C[27],-11)
P(boots(.18,.5),E['stop'],-17)
# 12: feet, walking
for i in range(6):P(step(),E['walk']+.12+i*.52,-12-i*.6)
for i in range(int((C[31]-C[30])*4)):P(step(),C[30]+i*.25+.05*rng.random(),-19-rng.random()*5)
# 13: the school, its bell, the children's feet
for i in range(5):P(wet(clang(1180,.8,5.5),.4),C[32]+.05+i*.42,-20-i*1.6)
for i in range(int((C[34]-C[32])*8)):P(step(),C[32]+rng.random()*(C[34]-C[32]-.15),-23-rng.random()*7+(3 if i%2 else 0))
P(boots(.16,.5),E['kid']+1.15,-17)
sk=lp(np.abs(v),9);kk=np.clip(sk/.10,0,1);fx=sosfilt(butter(2,28,'high',fs=SR,output='sos'),fx)
# two silences: the empty landing, and the moment after the liquid stands still
q1=1-.93*env(C[24]-.12,C[25]-.05,.12,.3);q2=1-.96*env(E['still']+.02,E['up']-.1,.06,.5)
bed*=q1*q2
x=v+bed*(1-.55*kk)+fx*.60*(1-.50*kk)
f=int(.7*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*.98);sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
