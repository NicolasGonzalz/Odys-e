"""Ponton : six mètres de planches disjointes sur des pieux, le long de x. Deux planches manquent. Dessus à 0,75 m.

Référence : art/concepts/ambiances/zones-1-3-5-lieux.jpeg (Les Villages sur pilotis).
"""
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

CENTERED = False
LONG, WIDE, TOP = 6.0, 1.7, 0.75
MISSING = (5, 13)
PLANK = 0.32


def build():
    rng, quads = random.Random(6), Quads()
    planks = [flat_material(f"planche_{i}", c) for i, c in enumerate(((0.45, 0.36, 0.31), (0.38, 0.30, 0.27), (0.51, 0.42, 0.34)))]
    post = flat_material("bois_marais", (0.33, 0.26, 0.24))
    for i in range(int(LONG / PLANK)):
        if i in MISSING:
            continue
        turn = rng.uniform(-0.04, 0.04)
        along = Vector((turn, 1, rng.uniform(-0.02, 0.02))).normalized()
        across = along.cross(UP).normalized()
        quads.box((-LONG / 2 + PLANK * (i + 0.5), rng.uniform(-0.06, 0.06), TOP - 0.035), (across, along, across.cross(along)),
                  (PLANK - 0.03, WIDE + rng.uniform(-0.1, 0.2), 0.07), rng.choice(planks))
    for side in (-0.62, 0.62):
        quads.beam((-LONG / 2, side, TOP - 0.14), (LONG / 2, side, TOP - 0.14), 0.13, post)
        for x in (-2.7, 0.0, 2.7):
            quads.beam((x, side * 1.15, -1.2), (x + rng.uniform(-0.05, 0.05), side * 1.15, TOP + rng.uniform(0.05, 0.6)), 0.17, post)
    return [quads.build("ponton")]
