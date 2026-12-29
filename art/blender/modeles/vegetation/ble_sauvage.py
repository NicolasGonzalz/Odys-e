"""Blé redevenu sauvage : gerbe de tiges dorées, épis lourds qui penchent tous un peu du même côté.

Hauteur ~1 m. Pas de contour : dessiné par milliers dans les anciens champs.
"""
import math
import random

from mathutils import Vector

from lowpoly.leaves import leaves
from lowpoly.materials import flat_material

OUTLINE = False
STALKS = 24


def build():
    rng = random.Random(4)
    stems, ears, low = [], [], []
    for i in range(STALKS):
        a, spread = i * 2.4, 0.40 * math.sqrt((i + 0.5) / STALKS)
        foot = Vector((math.cos(a) * spread, math.sin(a) * spread, 0))
        lean = Vector((0.10 + foot.x * 0.25, foot.y * 0.25, 0))
        head = foot + lean + Vector((0, 0, rng.uniform(0.62, 0.86)))
        stems.append((foot, head, 0.016))
        ears.append((head - Vector((0, 0, 0.02)), head + Vector((0.07, rng.uniform(-0.03, 0.03), 0.19)), 0.042))
        if i % 2 == 0:
            low.append((foot, foot + Vector((math.cos(a) * 0.18, math.sin(a) * 0.18, 0.38)), 0.020))
    return [leaves("tiges", stems, flat_material("paille", (0.86, 0.74, 0.40))),
            leaves("epis", ears, flat_material("epi", (0.98, 0.80, 0.38))),
            leaves("feuilles", low, flat_material("feuille", (0.70, 0.70, 0.34)))]
