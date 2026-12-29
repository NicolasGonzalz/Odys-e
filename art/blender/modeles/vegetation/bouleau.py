"""Bouleau : tronc blanc et mince à cicatrices noires, couronne haute et légère, vert clair.

Hauteur ~9 m. Pousse en petits bosquets dans la plaine.
"""
import math
import random

from mathutils import Vector

from lowpoly.leaves import leaves
from lowpoly.materials import flat_material
from lowpoly.tree import TreeShape, leafy_tree

OUTLINE = False  # le contour noir doublerait chaque feuille
CENTERED = False  # le pivot reste au pied du tronc, là où est la collision
SHAPE = TreeShape(height=9.2, trunk_radius=0.17, crown_base=2.9, crown_radius=2.3, branches=9,
                  clump_radius=(0.70, 1.0), clump_flat=0.85, leaf=0.46, density=8.5, lean=0.0,
                  bark=(0.86, 0.85, 0.80), leaves_light=(0.66, 0.76, 0.28), leaves_dark=(0.26, 0.42, 0.14))


def build():
    parts, _ = leafy_tree(SHAPE, seed=5)
    return [*parts, _scars()]


def _scars():
    """Cicatrices sombres en travers de l'écorce, plus serrées vers le pied."""
    rng = random.Random(2)
    blades = []
    for i in range(26):
        z = 0.35 + 3.6 * (i / 26) ** 1.2
        angle = rng.uniform(0, 2 * math.pi)
        radius = SHAPE.trunk_radius * (1.32 - 0.09 * z)
        out, along = Vector((math.cos(angle), math.sin(angle), 0)), Vector((-math.sin(angle), math.cos(angle), 0))
        half = rng.uniform(0.05, 0.11)
        center = out * radius + Vector((0, 0, z))
        blades.append((center - along * half - out * 0.03, center + along * half - out * 0.03, rng.uniform(0.02, 0.04)))
    return leaves("cicatrices", blades, flat_material("cicatrice", (0.13, 0.12, 0.11)))
