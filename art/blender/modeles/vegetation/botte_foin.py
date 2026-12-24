"""Botte de foin ronde, oubliée au champ : rouleau affaissé, paille qui dépasse, herbe au pied.

Diamètre ~1,5 m, largeur ~1,3 m.
"""
import math
import random

from mathutils import Vector

from lowpoly.leaves import leaves
from lowpoly.materials import flat_material
from lowpoly.shapes import cylinder

RADIUS, WIDTH = 0.76, 1.3


def build():
    parts = [_roll(), *_spiral()]
    return [*parts, _straws()]


def _roll():
    roll = cylinder("rouleau", RADIUS, WIDTH, flat_material("foin", (0.72, 0.57, 0.28)), vertices=32,
                    location=(0, 0, RADIUS * 0.93), rotation_deg=(90, 0, 0))
    for vertex in roll.data.vertices:  # affaissé : le bas s'étale
        if vertex.co.y < -RADIUS * 0.5:
            vertex.co.x *= 1.12
            vertex.co.y *= 0.93
    return roll


def _spiral():
    """Couches enroulées, visibles sur les deux faces."""
    dark, light = flat_material("creux", (0.64, 0.50, 0.24)), flat_material("foin_clair", (0.76, 0.61, 0.31))
    rings = []
    for i, radius in enumerate((0.66, 0.54, 0.42, 0.30, 0.18)):
        rings.append(cylinder(f"couche_{i}", radius, WIDTH + 0.02 * (i + 1), light if i % 2 else dark,
                              vertices=28, location=(0, 0, RADIUS * 0.93), rotation_deg=(90, 0, 0)))
    return rings


def _straws():
    rng = random.Random(6)
    blades = []
    for _ in range(220):
        a, y = rng.uniform(-0.6, math.pi + 0.6), rng.uniform(-0.6, 0.6) * WIDTH * 0.8
        out = Vector((math.cos(a), 0, math.sin(a)))
        base = out * RADIUS * 0.97 + Vector((0, y, RADIUS * 0.93))
        along = Vector((-out.z, rng.uniform(-0.8, 0.8), out.x))
        blades.append((base, base + along * rng.uniform(0.15, 0.3) + out * rng.uniform(0.02, 0.07), 0.012))
    return leaves("brins", blades, flat_material("brin", (0.88, 0.74, 0.42)))
