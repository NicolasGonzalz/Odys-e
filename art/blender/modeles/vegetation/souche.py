"""Souche : tronc coupé court, racines qui plongent dans le sol, mousse sur le dessus.

Lisières, clairières. Hauteur ~0,6 m.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import blob, cylinder

ROOTS = 5


def build():
    bark = flat_material("bois")
    stump = cylinder("souche", 0.42, 0.6, bark, vertices=7, location=(0, 0, 0.3), radius_top=0.36)
    top = cylinder("coupe", 0.34, 0.02, flat_material("bois_clair"), vertices=7, location=(0, 0, 0.61))
    roots = []
    for i in range(ROOTS):
        angle = i * 2 * math.pi / ROOTS + 0.4
        dx, dy = math.cos(angle), math.sin(angle)
        roots.append(tube(f"racine_{i}", [(0.3 * dx, 0.3 * dy, 0.2), (0.6 * dx, 0.6 * dy, 0.08),
                                          (0.85 * dx, 0.85 * dy, -0.05)], [0.13, 0.08, 0.04], bark, sides=5))
    moss = blob("mousse", 0.22, flat_material("mousse"), scale=(1.2, 1.0, 0.35), location=(0.08, 0, 0.64))
    return [stump, top, *roots, moss]
