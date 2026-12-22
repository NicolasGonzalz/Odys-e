"""Pommier redevenu sauvage : tronc court et tordu, couronne large et basse, pommes rouges.

Vergers de la zone 1. Hauteur ~4,5 m.
"""
import random

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import blob, roughen

CROWN = [(1.5, (0.0, 0.0, 3.3)), (1.1, (1.1, 0.4, 3.0)), (1.1, (-1.0, -0.5, 3.0)), (1.0, (0.2, 1.0, 3.6))]


def build():
    bark = flat_material("bois_sombre")
    trunk = tube("tronc", [(0, 0, 0), (0.2, 0.1, 1.2), (0.0, 0.2, 2.4)], [0.2, 0.15, 0.12], bark, sides=6)
    leaves = flat_material("feuillage")
    crown = [roughen(blob(f"feuillage_{i}", r, leaves, location=at), 0.12, seed=i)
             for i, (r, at) in enumerate(CROWN)]
    apple = flat_material("pomme", (0.80, 0.16, 0.12))
    rng = random.Random(5)
    apples = []
    for i in range(14):
        r, (cx, cy, cz) = CROWN[i % len(CROWN)]
        apples.append(blob(f"pomme_{i}", 0.1, apple, subdivisions=1,
                           location=(cx + rng.uniform(-r, r) * 0.8, cy + rng.uniform(-r, r) * 0.8,
                                     cz - r * rng.uniform(0.4, 0.8))))
    return [trunk, *crown, *apples]
