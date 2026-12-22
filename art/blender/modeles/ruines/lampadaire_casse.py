"""Lampadaire cassé : mât de métal penché, crosse tordue, tête de lampe sans verre.

Bord des routes de la campagne et de la ville. Hauteur ~5,5 m (penché).
"""
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import box, cylinder

TILT_DEG = 9


def build():
    metal = flat_material("metal_sombre")
    rust = flat_material("rouille")
    base = cylinder("socle", 0.22, 0.5, flat_material("pierre"), vertices=6, location=(0, 0, 0.25))
    mast = cylinder("mat", 0.09, 5.6, metal, vertices=6, location=(0.44, 0, 3.0),
                    rotation_deg=(0, TILT_DEG, 0), radius_top=0.06)
    arm = tube("crosse", [(0.86, 0, 5.6), (1.2, 0, 6.0), (1.8, 0, 5.9)], [0.05, 0.045, 0.04], metal,
               sides=5)
    head = box("tete", (0.7, 0.28, 0.14), rust, location=(2.0, 0, 5.8), rotation_deg=(0, -12, 0))
    return [base, mast, arm, head]
