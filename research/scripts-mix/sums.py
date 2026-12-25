"""Our own sums behind the plane, ship and bubble scripts. Run: python3 sums.py"""
from math import pi, sqrt

G, KNOT = 9.81, 0.5144


def ship():
    """Head seas: how often a wave meets the ship, against half its 25.7 s roll."""
    print(f"SHIP  half the roll = {25.7 / 2:.1f} s")
    for period in (13.5, 14.5, 15.4, 16.4):  # hindcast peak periods, France et al. 2001
        length = G * period**2 / (2 * pi)
        gaps = [f"{kn} kn: {length / (length / period + kn * KNOT):.1f} s" for kn in (5, 10, 20, 25)]
        print(f"  waves {period} s, {length:.0f} m long ->", ", ".join(gaps))


def plane():
    print(f"PLANE glide {120 / (33_000 * 0.3048 / 1000):.1f} km forward per km down")
    print(f"  lift at 255 kn against 130 kn: x{(255 / 130) ** 2:.1f}")


def bubble():
    rho, vapour = 1025, 1700  # sea water at about 15 C
    pressure = 101_325 + rho * G  # 1 m down
    print(f"BUBBLE boils where local flow reaches {sqrt(2 * (pressure - vapour) / rho):.0f} m/s")
    print(f"  20 inch blade tip at 1,750 rpm: {pi * 20 * 0.0254 * 1750 / 60:.0f} m/s")
    print(f"  1 mm radius bubble collapses in {0.915 * 1e-3 * sqrt(rho / (pressure - vapour)) * 1e6:.0f} microseconds")
    print(f"  propeller area, nine 18 inch against 20+22+22 inch: x{9 * 18**2 / (20**2 + 2 * 22**2):.1f}")


ship(), plane(), bubble()
