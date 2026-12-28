"""Stand on a giant spider web held up by a cloud's rising air. SI units, about 1 km up."""
from math import pi, log, sqrt
rho,mu,g=1.1,1.75e-5,9.81
def drop_speed(d): return (1000-rho)*g*d*d/18/mu
for d in (10e-6,20e-6): print('cloud drop',d*1e6,'um falls',round(drop_speed(d)*100,1),'cm/s')
print('person falls',round(sqrt(2*80*g/(rho*.7))*3.6),'km/h; 70 kg as 20 um drops:',f'{70/(1000*pi/6*(20e-6)**3):.1e}')
def web(U,D,ring,ropes=8,person=80,d=1e-6):
    A=pi*D*D/4; thread=0
    for _ in range(50):
        W=(person+ring+ropes+thread)*g; CD=W/(.5*rho*U*U*A)
        if CD>=.95: return 'too small'
        k=.01                                   # porous disc: CD = k/(1+k/4)^2, air slows to U/(1+k/4)
        while k/(1+k/4)**2<CD: k+=.001
        u=U/(1+k/4); s=1e-4
        for _ in range(50):                     # row of thin threads, spacing s, slow flow (Tamada-Fujikawa leading term)
            f=8*pi*mu*u/(1-2*log(pi*d/s)); s=f/(W/A)
        L=A/s; thread=L*pi*d*d/4*1300
    return dict(total_kg=round(person+ring+ropes+thread,1),thread_km=round(L/1e3),thread_g=round(thread*1e3,1),gap_mm=round(s*1e3,3),holes_pct=round(100*(1-d/s),1))
for U in (1,2,3):
    for D in (30,40,50,60): print('air up',U,'m/s, web',D,'m wide',web(U,D,ring=1.0*D))
def ring_kg(D,W,sag,E=100e9,r=.12,sf=2):
    R=D/2; q=W/(2*pi*R)/sag; I=sf*q*R**3/3/E; t=max(I/(pi*r**3),.0005); return round(2*pi*R*2*pi*r*t*1600,1),round(t*1e3,2)
for D in (40,50): print('carbon rim',D,'m, sag 1 in 4:',ring_kg(D,1300,.25),'kg, wall mm')
A=pi*25**2; print('water met by a 50 m web at 2 m/s, 0.5 g/m3:',round(A*2*.5/1000,2),'kg/s; if 1% sticks, kg per min:',round(A*2*.5/1000*.01*60,2))
print('--- chosen: 50 m, rim sized to the load, air up 3 m/s')
ring=60
for _ in range(20): ring=ring_kg(50,(88+ring)*g,.5)[0]
print('rim',ring,ring_kg(50,(88+ring)*g,.5)); 
for U in (2,2.5,3,4): print(U,web(U,50,ring))
s,d,drop=.156e-3,1e-6,20e-6; hit=(d+drop)/s   # share of drops that touch a thread if they fly straight
u=3/(1+.05); print('share of cloud drops caught',round(hit*100),'%, water kg/min at 0.3 g/m3:',round(A*u*.3e-3*hit*60,1))
print('most the web could hold at 3 m/s:',round(.5*rho*9*A/g),'kg')
