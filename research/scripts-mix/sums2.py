"""Sums for the towed jet and the fault-line train (rough, sea-level-cabin simple)."""
import math
W = 64e3 * 9.81                                   # A320-size jet, 64 t
for LD in (15, 17, 19): print(f"L/D {LD}: pull to hold a dead jet level = {W/LD/1e3:.0f} kN = {W/LD/9810:.1f} t")
# spare pull of the same-size tug = W x climb rate / speed. Climb rates: Skybrary A320 typical.
def tas(ias, ft): s = (1 - 2.25577e-5*ft*.3048)**4.2559; return ias*.5144/math.sqrt(s)
for ft, fpm, v in ((3000, 2500, tas(175, 3000)), (10000, 2000, tas(290, 10000)), (15000, 2000, tas(290, 15000)), (20000, 1400, tas(290, 20000)), (30000, 1000, 236), (35000, 700, 231)):
    print(f"{ft} ft: spare {W*fpm*.00508/v/1e3:.0f} kN (needs about 37)")
print("glide from 33,000 ft at 2,000 ft/min:", 33000/2000, "min;  Air Transat 236 real: 19 min")
# rope: 37 kN x 3 safety. Vectran/Dyneema braid breaks at roughly 0.9 GPa on the filled section
print("rope diameter mm:", 1e3*math.sqrt(4*37e3*3/(math.pi*.9e9)))
# train: braking distance from 320 km/h at 0.7 to 1 m/s2, and at Shinkansen-style 1.0 to 1.3
v = 320/3.6
for a in (.7, 1.0, 1.3): print(f"stop from 320 km/h at {a} m/s2: {v*v/2/a/1e3:.1f} km, {v/a:.0f} s")
for J in (4.3, 6.1):                               # two opposite arcs: J = L^2 / 4R
    for R in (400, 1500, 6000): print(f"jump {J} m, curve radius {R} m: spread over {2*math.sqrt(J*R):.0f} m")
