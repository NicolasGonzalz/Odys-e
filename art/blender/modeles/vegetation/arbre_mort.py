"""Arbre mort : tronc gris tordu sur ses racines, cime cassée, branches nues qui se divisent.

Hauteur ~6 m.
"""
import math
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import two_tone

TRUNK = [(0, 0, -0.3), (0, 0, 0.4), (0.15, 0.05, 2.0), (0.05, 0.2, 3.6), (0.3, 0.1, 5.0)]
TRUNK_RADII = [0.5, 0.33, 0.26, 0.19, 0.1]
LIGHT, DARK = (0.55, 0.51, 0.46), (0.33, 0.30, 0.27)


def build():
    rng = random.Random(6)
    wood = flat_material("bois_mort", LIGHT)
    parts = [tube("tronc", TRUNK, TRUNK_RADII, wood, sides=7)]
    for i in range(4):  # racines
        a = math.pi / 2 * i + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        parts.append(tube(f"racine_{i}", [out * 0.15 + Vector((0, 0, 0.6)), out * 0.7 + Vector((0, 0, 0.1)),
                                          out * 1.2 + Vector((0, 0, -0.25))], [0.2, 0.12, 0.05], wood, sides=5))
    for i, (z, a, reach) in enumerate([(2.4, 0.3, 1.8), (3.2, 2.4, 1.6), (3.9, 4.2, 1.4), (4.5, 1.2, 1.1)]):
        parts += _branch(f"branche_{i}", Vector((0.1, 0.1, z)), a, reach, wood, rng)
    return [two_tone(p, LIGHT, DARK, "bois_mort", seed=i) for i, p in enumerate(parts)]


def _branch(name, start, angle, reach, wood, rng):
    """Une branche qui monte en s'écartant, et une fourche à son bout."""
    out = Vector((math.cos(angle), math.sin(angle), 0))
    elbow = start + out * reach * 0.55 + Vector((0, 0, reach * 0.35))
    end = start + out * reach + Vector((0, 0, reach * 0.8))
    side = Vector((-out.y, out.x, 0)) * reach * 0.35
    fork = elbow + side + Vector((0, 0, reach * 0.55 + rng.uniform(0, 0.3)))
    return [tube(name, [start, elbow, end], [0.11, 0.07, 0.025], wood, sides=5),
            tube(f"{name}_fourche", [elbow, fork], [0.05, 0.02], wood, sides=4)]
