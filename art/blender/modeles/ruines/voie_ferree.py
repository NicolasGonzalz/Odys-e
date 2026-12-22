"""Tronçon de voie ferrée abandonnée, 6 m : ballast de cailloux, traverses de bois (une manque),
deux rails rouillés. Posé bout à bout le long des rails de la carte (pas de contour : il y en a
des centaines).
"""
from lowpoly.materials import flat_material
from lowpoly.shapes import box, roughen

OUTLINE = False
LENGTH = 6.0
SLEEPERS = 10
GAUGE = 1.435  # écartement standard, en mètres
MISSING = {6}


def build():
    ballast = roughen(box("ballast", (LENGTH, 3.0, 0.25), flat_material("ballast", (0.45, 0.43, 0.40)),
                          location=(0, 0, 0.05)), 0.05, seed=2)
    wood = flat_material("traverse", (0.30, 0.22, 0.15))
    sleepers = [box(f"traverse_{i}", (0.24, 2.5, 0.14), wood,
                    location=(-LENGTH / 2 + (i + 0.5) * LENGTH / SLEEPERS, 0, 0.22),
                    rotation_deg=(0, 0, (i % 3 - 1) * 2.5))
                for i in range(SLEEPERS) if i not in MISSING]
    rust = flat_material("rail", (0.42, 0.26, 0.16))
    rails = [box(f"rail_{side}", (LENGTH, 0.08, 0.14), rust, location=(0, side * GAUGE / 2, 0.36))
             for side in (-1, 1)]
    return [ballast, *sleepers, *rails]
