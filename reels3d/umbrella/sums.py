"""Every number in "The umbrella that needs a hole". Run: python3 sums.py  (g 9.81, sea-level air 1.2 kg/m3)"""
import math
g,rho=9.81,1.2
def v(m,cda):return math.sqrt(2*m*g/(rho*cda))
area=lambda d:math.pi*d*d/4
def fall(m,cda,h,dt=.001):
    u=y=t=0
    while y<h:u+=(g-.5*rho*cda*u*u/m)*dt;y+=u*dt;t+=dt
    return t,u
print("normal umbrella, 1 m across, body hanging under it (body CdA .3 to .7):")
for cd in(.8,1.2):
    for body in(.3,.7):
        t,u=fall(80,cd*area(1)+body,300);print(f"  if it stayed whole: Cd {cd}, body {body}: {u*3.6:.0f} km/h after {t:.0f} s")
for body in(.3,.7):t,u=fall(80,body,300);print(f"  turned inside out, worth nothing: body {body}: {u*3.6:.0f} km/h after {t:.0f} s")
print("7 m umbrella, 80 kg you + 12 kg umbrella:")
for cd in(1.0,1.2,1.4):
    u=v(92,cd*area(7));print(f"  Cd {cd}: {u:.2f} m/s = {u*3.6:.0f} km/h, 300 m in {300/u:.0f} s, lands like a jump from {u*u/2/g:.2f} m")
hole=1.0;u=v(92,1.2*area(7));w=v(92,1.2*(area(7)-area(hole)));print(f"hole {hole} m across = {area(hole)/area(7)*100:.1f}% of the cloth: speed {u*3.6:.1f} -> {w*3.6:.1f} km/h")
L=5.2;T=2*math.pi*math.sqrt(L/g);a=math.radians(30);print(f"pendulum {L} m: one full swing about {T:.1f} s; at 30 degrees you move {L*math.sin(a):.1f} m each side of the middle, at up to {math.sqrt(2*g*L*(1-math.cos(a)))*3.6:.0f} km/h")
