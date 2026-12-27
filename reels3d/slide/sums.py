"""The sums behind "A slide from the 100th floor". Run: python3 sums.py"""
import math
G=9.81
def spiral(H=300,R=2.5,slope=30,mu=.3,m=70,CdA=.45,turn=True):
    """Rider pressed on the slide by gravity and by the turn; friction = mu x total press; air drag included."""
    a=math.radians(slope);L=H/math.sin(a);v=s=t=0;dt=.01
    while s<L and t<900:
        n=math.hypot(G*math.cos(a),(v*math.cos(a))**2/R if turn else 0)
        v+=(G*math.sin(a)-mu*n-.6*CdA*v*v/m)*dt;s+=v*dt;t+=dt
    return dict(kmh=round(v*3.6),seconds=round(t),turns=round(L*math.cos(a)/(2*math.pi*R)),g=round(math.hypot(math.cos(a),(v*math.cos(a))**2/R/G),1),watts=round(m*G*v*math.sin(a)))
def after_spin(tau,back,ride=92,rpm=22,dt=.01):
    """How fast you still feel you turn 2.3 s after stopping (deg/s). tau: how long the sense takes to fade. back: seconds of reversed turns."""
    w=rpm*6;c=o=t=0;T1=ride-back
    f=lambda t:(w*min(1,t/3) if t<T1 else -w) if t<ride else 0
    while t<ride+2.3:n=f(t);c+=(n-o)-c*dt/tau;o=n;t+=dt
    return round(c)
if __name__=="__main__":
    for mu in(.2,.25,.3,.35,.4):print("spiral, friction",mu,"| from 30 m:",spiral(30,mu=mu)["kmh"],"km/h | from 300 m:",spiral(mu=mu))
    for c in(.1,.25,.45):print("straight, drag area",c,[spiral(mu=mu,CdA=c,turn=False)["kmh"] for mu in(.2,.3)],"km/h")
    for tau in(8,12,15,20):print("sense fades in",tau,"s | no reversal:",after_spin(tau,0),"deg/s | last 10 s reversed:",after_spin(tau,10))
