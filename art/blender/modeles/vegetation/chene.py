"""Chêne low-poly : tronc épais qui s'évase au pied, trois grosses branches, couronne de boules
à facettes.

Référence : art/concepts/decors/vegetation-ruines-campement.jpg (le feuillu).
Hauteur ~8 m.
"""
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import blob, cylinder, roughen

CROWN = [  # (rayon, position) des boules de feuillage, en mètres
    (2.6, (0.0, 0.0, 6.2)),
    (2.0, (1.8, 0.6, 5.4)),
    (1.9, (-1.6, 1.0, 5.6)),
    (1.8, (0.4, -1.8, 5.3)),
    (1.6, (-0.6, -0.4, 7.6)),
]
BRANCHES = [  # bout de chaque branche maîtresse
    (1.6, 0.5, 5.0),
    (-1.4, 0.9, 5.2),
    (0.3, -1.6, 4.9),
]


def build():
    bark = flat_material("bois")
    trunk = cylinder("tronc", 0.45, 4.2, bark, vertices=7, location=(0, 0, 2.1), radius_top=0.3)
    branches = [tube(f"branche_{i}", [(0, 0, 3.4), (x * 0.5, y * 0.5, z - 0.6), (x, y, z)],
                     [0.22, 0.15, 0.08], bark, sides=5) for i, (x, y, z) in enumerate(BRANCHES)]
    leaves = flat_material("feuillage")
    crown = [roughen(blob(f"feuillage_{i}", radius, leaves, location=at), 0.18, seed=i)
             for i, (radius, at) in enumerate(CROWN)]
    return [trunk, *branches, *crown]
