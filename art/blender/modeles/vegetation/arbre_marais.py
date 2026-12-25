"""Arbre du marais : tronc rougeâtre et tordu sur de hautes racines, couronne sombre et large, lianes qui pendent.

Référence : art/concepts/ambiances/zone-3-terres-noyees.jpg. Hauteur ~14 m.
"""
import math
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shade_at, shades
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.tree import TreeShape, leafy_tree

OUTLINE = False
CENTERED = False
SHAPE = TreeShape(height=14.0, trunk_radius=0.66, crown_base=6.2, crown_radius=7.4, branches=8,
                  clump_radius=(2.0, 2.9), clump_flat=0.50, leaf=0.80, density=2.8, lean=1.7,
                  bark=(0.42, 0.25, 0.22), leaves_light=(0.26, 0.44, 0.27), leaves_dark=(0.05, 0.14, 0.15))
SEED = 23
LIANAS = 13


def build():
    parts, centers = leafy_tree(SHAPE, seed=SEED)
    rng = random.Random(SEED)
    stem = flat_material("liane", (0.17, 0.24, 0.15))
    greens = shades("feuillage", SHAPE.leaves_dark, SHAPE.leaves_light)
    cards = []
    for i in range(LIANAS):
        line = _hanging(centers, i, rng) if i % 3 else _loop(centers, i, rng)
        parts.append(tube(f"liane_{i}", line, [0.05] * len(line), stem, sides=4))
        cards += _leaves(line, rng, len(greens))
    return [*parts, leaf_cards("feuilles_lianes", cards, greens)]


def _hanging(centers, i, rng):
    top = centers[i % len(centers)] + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), -0.7))
    fall, sway = rng.uniform(2.5, max(2.6, top.z - 2.4)), rng.uniform(-0.35, 0.35)
    return [top + Vector((math.sin(t * 3 + i) * sway, math.cos(t * 2 + i) * sway, -fall * t)) for t in (0, 0.33, 0.66, 1.0)]


def _loop(centers, i, rng):
    """Une liane jetée d'une branche à l'autre."""
    a, b = centers[i % len(centers)], centers[(i + 3) % len(centers)]
    sag = rng.uniform(2.0, 3.6)
    return [a.lerp(b, t) + Vector((0, 0, -0.7 - sag * 4 * t * (1 - t))) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]


def _leaves(line, rng, count):
    cards = []
    for a, b in zip(line, line[1:]):
        for _ in range(3):
            base = a.lerp(b, rng.random())
            out = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized()
            cards.append({"base": base, "tip": base + (out * 0.5 + Vector((0, 0, -0.8))) * 0.5, "width": 0.11, "normal": out,
                          "shade": shade_at(rng.uniform(0.2, 0.7), count)})
    return cards
