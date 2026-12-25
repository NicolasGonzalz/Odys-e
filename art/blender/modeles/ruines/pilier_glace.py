"""Pilier de glace du sol au plafond de la mine : c'est là-dedans que le Foreur vient se planter. 12 m de haut, 3 m de large."""
import math
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.5, 0.3)
SIDES = 7
# (hauteur, rayon)
RINGS = [(-0.4, 2.3), (0.6, 1.7), (2.4, 1.25), (5.2, 1.05), (8.4, 1.3), (10.8, 2.0), (12.4, 2.9)]


def build():
    rng, quads = random.Random(3), Quads()
    ice = [flat_material("glace_claire", (0.66, 0.84, 0.95), emission=0.10), flat_material("glace", (0.46, 0.70, 0.88), emission=0.10),
           flat_material("glace_profonde", (0.30, 0.54, 0.78), emission=0.12)]
    rings = [[Vector((math.cos(a) * r * rng.uniform(0.82, 1.18), math.sin(a) * r * rng.uniform(0.82, 1.18), z + rng.uniform(-0.25, 0.25)))
              for a in (2 * math.pi * k / SIDES + 0.2 * i for k in range(SIDES))] for i, (z, r) in enumerate(RINGS)]
    for low, high in zip(rings, rings[1:]):
        for k in range(SIDES):
            n = (k + 1) % SIDES
            for corners in ((low[k], low[n], high[n]), (low[k], high[n], high[k])):
                normal = (corners[1] - corners[0]).cross(corners[2] - corners[0]).normalized()
                quads.face(corners, normal, rng.choices(ice, (3, 4, 2))[0])
    _shards(quads, ice, rng)
    return [quads.build("pilier")]


def _shards(quads, ice, rng):
    """Des éclats dressés au pied."""
    for k in range(7):
        angle = 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(angle), math.sin(angle), 0))
        side = Vector((-out.y, out.x, 0))
        foot, wide = out * rng.uniform(1.8, 2.3), rng.uniform(0.22, 0.42)
        tip = foot + out * rng.uniform(0.3, 0.9) + Vector((0, 0, rng.uniform(1.0, 2.3)))
        base = [foot + side * wide, foot + out * wide * 1.2, foot - side * wide, foot - out * wide]
        base = [p - Vector((0, 0, 0.3)) for p in base]
        for a, b in zip(base, base[1:] + base[:1]):
            quads.face((a, b, tip), (b - a).cross(tip - a).normalized(), rng.choice(ice))
