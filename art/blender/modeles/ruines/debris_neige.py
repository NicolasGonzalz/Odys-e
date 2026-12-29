"""Débris du Site des Portes sous la neige : tôles ondulées pliées, briques, poutrelles. 4 m de large."""
import math
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads
from lowpoly.snowy import blanket, drift

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.6, 0.6)


def build():
    rng, quads = random.Random(12), Quads()
    rust, sheet = flat_material("rouille", (0.50, 0.27, 0.16)), flat_material("tole_grise", (0.40, 0.42, 0.46))
    brick, steel = flat_material("brique", (0.46, 0.22, 0.18)), flat_material("acier_hangar", (0.27, 0.23, 0.24))
    for k, (x, y, turn, tilt) in enumerate(((-0.8, 0.3, 0.4, 0.14), (0.9, -0.5, 1.7, -0.10))):
        along = Vector((math.cos(turn), math.sin(turn), tilt)).normalized()
        side = UP.cross(along).normalized()
        up = along.cross(side)
        for j in range(8):  # l'ondulation : une lame sur deux plus haute
            quads.box(Vector((x, y, 0.22)) + side * (j - 3.5) * 0.17 + up * (0.05 if j % 2 else 0), (along, side, up), (2.1, 0.17, 0.035), rust if (j + k) % 3 else sheet)
    for _ in range(12):
        turn = rng.uniform(0, math.tau)
        quads.box((rng.uniform(-1.9, 1.9), rng.uniform(-1.5, 1.5), 0.08), ((math.cos(turn), math.sin(turn), 0), (-math.sin(turn), math.cos(turn), 0), UP), (0.34, 0.17, 0.15), brick)
    quads.beam((-1.6, -1.1, 0.12), (1.0, 0.9, 0.55), 0.15, steel)
    blanket(quads, [(-1.4, 0.0, 0.3), (-0.4, 0.0, 0.36), (-0.4, 0.8, 0.36), (-1.4, 0.8, 0.3)], 0.14, rng, (3, 2))
    drift(quads, (0.6, 1.0, -0.02), (2.2, 1.4, 0.35), rng)
    return [quads.build("debris")]
