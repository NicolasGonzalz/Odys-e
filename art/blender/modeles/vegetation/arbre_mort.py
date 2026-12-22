"""Arbre mort : tronc gris dénudé et branches tordues, sans feuilles.

Hauteur ~6 m.
"""
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import cylinder

BRANCHES = [  # points de chaque branche, du tronc vers le bout
    [(0, 0, 3.0), (0.8, 0.2, 3.9), (1.6, 0.1, 4.3)],
    [(0, 0, 3.8), (-0.7, 0.5, 4.6), (-1.1, 1.0, 5.4)],
    [(0, 0, 4.6), (0.3, -0.7, 5.3), (0.2, -1.2, 5.9)],
]


def build():
    wood = flat_material("bois_mort", (0.42, 0.38, 0.34))
    trunk = cylinder("tronc", 0.3, 5.2, wood, vertices=6, location=(0, 0, 2.6), radius_top=0.1)
    branches = [tube(f"branche_{i}", points, [0.14, 0.09, 0.04], wood, sides=5)
                for i, points in enumerate(BRANCHES)]
    return [trunk, *branches]
