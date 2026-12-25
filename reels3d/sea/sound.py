"""Mix for "You Are The Sea": voice, the project's own synthesised music, and water, rock, pump and train sounds made here.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys,os,json,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
from reelmaker import score as S
from scipy.signal import resample_poly,lfilter,butter,sosfilt
SR=S.SR;S.lowpass=lambda x,c:(lambda a:lfilter([1-a],[1,-a],lfilter([1-a],[1,-a],x)))(np.exp(-2*np.pi*c/SR))
tl=json.load(open(sys.argv[3]));J=json.load(open(sys.argv[4]));C=J['cuts'];T=J['dur']
w=lambda i,s:next(q[1] for q in tl[i]['words'] if q[0].lower().startswith(s));N=int(T*SR);tt=np.arange(N)/SR
v,r=sf.read(sys.argv[2]);v=resample_poly(v,SR//r,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.abs(v).max()*.82
rng=np.random.default_rng(2)
def band(n,a,b):x=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),rng.normal(0,1,n));return x/np.abs(x).max()
def env(a,b,i=.15,o=.25):return np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1)
_,dive,rock,cem,soft,burst,mon,opn,lost,lookd,out,pumpc,day,fin=C
m=S.pulse(T,[rock,burst,opn,out],bpm=104)*.115+S.pad(T)*.05
fx=np.zeros(N);P=S.place
under=S.lowpass(rng.normal(0,1,N),190);under/=np.abs(under).max();sw=.75+.25*np.sin(2*np.pi*.23*tt)
fx+=under*sw*(.24*env(0,rock,.02)+.24*env(fin,T+1,.3)+.09*env(rock,burst)+.09*env(lost,lookd))
flow=band(N,350,2600)*(.8+.2*np.sin(2*np.pi*3.1*tt+2*np.sin(tt*2)))
fx+=flow*(.022*env(rock+.8,burst)+.075*env(lookd+.3,out)+.05*env(out,day)+.10*env(day,fin)+.03*env(mon,opn))
roar=band(N,70,1500);fx+=roar*(.30*env(burst,mon,.05,.3)*(.7+.3*np.clip((tt-burst)/(mon-burst),0,1)))
rnd=S.lowpass(rng.normal(0,1,N),140);rnd/=np.abs(rnd).max();fx+=rnd*(.22*env(opn+.1,lost,.7,.3)+.16*env(w(1,'train')-.9,dive,.6)+.10*env(fin,T,.6))
mot=np.sign(np.sin(2*np.pi*47*tt))*.5+np.sin(2*np.pi*94*tt);mot=S.lowpass(mot,420)*(.8+.2*np.sin(2*np.pi*11*tt));fx+=mot*(.035*env(mon,opn)+.05*env(out+.6,day))
def bub(f=420,d=.13):
    t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(f*t+f*2.2*t*t))*np.sin(np.pi*t/d)**1.4
def clack():
    t=np.arange(int(.09*SR))/SR;return (rng.normal(0,1,len(t))*np.exp(-t*90)+np.sin(2*np.pi*190*t)*np.exp(-t*45))*.6
for a,b,n in((0,rock,16),(soft,burst,7),(out,day,14),(fin,T-.3,9)):
    for x in np.sort(rng.uniform(a,b,n)):P(fx,bub(rng.uniform(260,800),rng.uniform(.06,.16)),x,-25)
P(fx,S.boom(1.6),.0,-15)
for c in(dive,burst,opn,lookd,pumpc):P(fx,S.whoosh(.55),max(0,c-.25),-15)
for c in(rock,cem,soft,mon,lost,out,day,fin):P(fx,S.whoosh(.35),c-.16,-21)
P(fx,S.whoosh(.9),tl[1]['s']+.1,-17)             # the floor turns to glass
P(fx,S.boom(1.2),rock,-15);P(fx,S.thud(),w(6,'hit'),-11)
hit=w(7,'cracks')+.1;P(fx,S.thud(.5),hit,-9);P(fx,bub(180,.4),tl[8]['s']+.02,-15)
e=tl[10]['e']
for i in range(3):P(fx,S.thud(.25),soft+.05+(e-soft-.15)*(i+.6)/4,-14)      # taps along the rock
for i in range(9):P(fx,clack(),e-.3+i*.045,-15)
P(fx,S.riser(1.1),burst-1.1,-21);P(fx,S.boom(2.2),burst,-7);P(fx,S.thud(.6),burst+.02,-7)
for i in range(1,6):P(fx,S.tick(.06),mon+(opn-mon)*i/6.2,-15)
t=np.arange(int(.9*SR))/SR;horn=S.lowpass(sum(np.sign(np.sin(2*np.pi*f*t)) for f in(311,370)),1500)*np.minimum(1,t*25)*np.minimum(1,(.9-t)*7);P(fx,horn,opn+.15,-27)
for i in range(12):
    x=opn+.9+i*.19
    if x<lost:P(fx,clack(),x,-19);P(fx,clack(),x+.07,-21)
for a in(w(1,'metres')-.2,tl[4]['s'],tl[10]['s']+.15,w(11,'seventy'),opn+.25,w(17,'twenty'),w(19,'drains')-.1,pumpc+.05):P(fx,S.pop(),a,-17)
sp=np.abs(v);sp=lfilter([.0006],[1,-.9994],sp);duck=1-.5*np.clip(sp/.12,0,1);x=v+(m+fx)*duck
f=int(.2*SR);x[-f:]*=np.linspace(1,0,f);x=np.tanh(x*1.05)/1.02;sf.write(sys.argv[1],x,SR);print(round(T,2),'s')
