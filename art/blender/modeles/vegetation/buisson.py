"""Buisson low-poly : touffes arrondies serrées au ras du sol, plus sombres dessous, quelques baies.

Hauteur ~1,3 m, largeur ~2,4 m.
"""
import random

from lowpoly.materials import flat_material
from lowpoly.shading import two_tone
from lowpoly.shapes import blob, roughen

CLUMPS = [  # (rayon, position, aplatissement vertical)
    (0.85, (0.0, 0.0, 0.55), 0.8),
    (0.65, (0.75, 0.35, 0.4), 0.75),
    (0.6, (-0.65, 0.45, 0.38), 0.75),
    (0.6, (0.15, -0.7, 0.36), 0.75),
    (0.5, (-0.45, -0.45, 0.3), 0.7),
    (0.45, (0.3, 0.3, 1.0), 0.8),
]
LIGHT, DARK = (0.38, 0.55, 0.20), (0.15, 0.31, 0.13)


def build():
    rng = random.Random(4)
    parts = []
    for i, (radius, at, flat) in enumerate(CLUMPS):
        clump = roughen(blob(f"touffe_{i}", radius, flat_material("feuillage"), subdivisions=2,
                             scale=(1, 1, flat), location=at, rotation_deg=(0, 0, rng.uniform(0, 360))),
                        radius * 0.2, seed=i)
        parts.append(two_tone(clump, LIGHT, DARK, "buisson", dark_side=(0.3, -0.2, -1.0),
                              threshold=0.0, spread=0.09, seed=i))
    berry = flat_material("baie", (0.55, 0.10, 0.16))
    for i in range(7):
        r, (x, y, z), _ = CLUMPS[i % len(CLUMPS)]
        parts.append(blob(f"baie_{i}", 0.06, berry, location=(x + rng.uniform(-r, r) * 0.7,
                                                              y + rng.uniform(-r, r) * 0.7,
                                                              z + r * 0.55)))
    return parts
