"""Buisson low-poly : trois boules de feuillage aplaties, serrées au ras du sol.

Hauteur ~1,3 m, largeur ~2,4 m.
"""
from lowpoly.materials import flat_material
from lowpoly.shapes import blob, roughen

CLUMPS = [  # (rayon, position, aplatissement vertical)
    (0.9, (0.0, 0.0, 0.6), 0.75),
    (0.7, (0.75, 0.35, 0.45), 0.7),
    (0.65, (-0.6, 0.45, 0.42), 0.7),
    (0.6, (0.1, -0.7, 0.4), 0.7),
]


def build():
    leaves = flat_material("feuillage")
    return [roughen(blob(f"touffe_{i}", radius, leaves, scale=(1, 1, flat), location=at), 0.1,
                    seed=i)
            for i, (radius, at, flat) in enumerate(CLUMPS)]
