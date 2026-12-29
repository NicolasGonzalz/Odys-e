"""Buisson : touffes de feuilles serrées au ras du sol, plus sombres dessous, quelques baies.

Hauteur ~1,3 m, largeur ~2,4 m.
"""
import math
import random

from mathutils import Vector

from lowpoly.foliage import clump, shades
from lowpoly.materials import flat_material
from lowpoly.shapes import blob

OUTLINE = False
CLUMPS = [  # (rayon, position)
    (0.80, (0.0, 0.0, 0.55)),
    (0.62, (0.75, 0.35, 0.40)),
    (0.58, (-0.65, 0.45, 0.38)),
    (0.58, (0.15, -0.7, 0.36)),
    (0.48, (-0.5, -0.45, 0.30)),
    (0.42, (0.25, 0.25, 1.02)),
]
LIGHT, DARK = (0.46, 0.63, 0.23), (0.09, 0.22, 0.09)


def build():
    rng = random.Random(4)
    greens = shades("buisson", DARK, LIGHT)
    berry = flat_material("baie", (0.62, 0.10, 0.16))
    parts = []
    for i, (radius, at) in enumerate(CLUMPS):
        parts += clump(f"touffe_{i}", at, (radius, radius, radius * 0.75), greens, rng, leaf=0.32,
                       density=18.0, height_light=at[2])
    for i in range(12):
        radius, at = CLUMPS[i % len(CLUMPS)]
        a = rng.uniform(0, 2 * math.pi)
        out = Vector((math.cos(a), math.sin(a), rng.uniform(0.2, 0.9))).normalized()
        parts.append(blob(f"baie_{i}", 0.05, berry, location=tuple(Vector(at) + out * radius * 1.02)))
    return parts
