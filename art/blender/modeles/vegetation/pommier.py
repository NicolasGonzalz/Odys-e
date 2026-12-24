"""Pommier redevenu sauvage : tronc court et tordu, couronne large et basse, pommes rouges
(voir lowpoly/tree.py).

Vergers de la zone 1. Hauteur ~4,5 m.
"""
import math
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.shapes import blob
from lowpoly.tree import TreeShape, leafy_tree

OUTLINE = False
CENTERED = False  # le pivot reste au pied du tronc, là où est la collision
SHAPE = TreeShape(height=4.5, trunk_radius=0.17, crown_base=1.35, crown_radius=2.4,
                  branches=5, clump_radius=(0.75, 1.0), leaf=0.40, density=11.0, lean=0.35,
                  bark=(0.30, 0.22, 0.16), leaves_light=(0.60, 0.72, 0.32), leaves_dark=(0.16, 0.31, 0.13))


def build():
    parts, centers = leafy_tree(SHAPE, seed=8)
    apple = flat_material("pomme", (0.80, 0.16, 0.12))
    rng = random.Random(5)
    apples = []
    for i in range(16):
        a = rng.uniform(0, 2 * math.pi)  # sur le flanc d'une touffe, plutôt vers le bas
        out = Vector((math.cos(a), math.sin(a), rng.uniform(-0.6, 0.1))).normalized()
        at = centers[i % len(centers)] + out * 0.85
        apples.append(blob(f"pomme_{i}", 0.11, apple, subdivisions=1, location=tuple(at)))
    return [*parts, *apples]
