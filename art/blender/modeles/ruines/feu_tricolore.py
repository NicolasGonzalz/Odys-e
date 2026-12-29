"""Feu tricolore à potence, un peu penché, éteint, une liane au bout. 5 m de haut, le bras vers +x (au-dessus de la chaussée)."""
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shade_at, shades
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
VIEW = (0.3, -1.0, 0.2)
AXES = ((1, 0, 0), (0, 1, 0), UP)
LEAN = 0.35


def build():
    rng, quads = random.Random(4), Quads()
    steel, rust, case = flat_material("acier_feu", (0.24, 0.27, 0.28)), flat_material("rouille", (0.50, 0.27, 0.16)), flat_material("boitier_feu", (0.30, 0.26, 0.14))
    lenses = [flat_material("feu_rouge", (0.42, 0.12, 0.10)), flat_material("feu_orange", (0.50, 0.32, 0.10)), flat_material("feu_vert", (0.12, 0.32, 0.20))]
    top, end = Vector((LEAN, 0, 5.0)), Vector((3.6, 0, 4.75))
    quads.box((0, 0, 0.1), AXES, (0.45, 0.45, 0.5), rust)
    quads.beam((0, 0, 0), top, 0.17, steel)
    quads.beam(top, end, 0.12, steel)
    quads.beam((LEAN * 0.75, 0, 3.9), (1.7, 0, 4.87), 0.07, rust)
    _lights(quads, end + Vector((-0.15, 0, -0.55)), case, lenses)
    _lights(quads, Vector((0.32, 0, 2.7)), case, lenses)
    greens = shades("lierre", (0.10, 0.24, 0.10), (0.42, 0.58, 0.22))
    cards = []
    for k in range(150):
        t = rng.random()
        hang = rng.random() ** 2 * 1.1 if 0.3 < t < 0.6 else 0.1
        at = (top.lerp(end, t) if k % 3 else Vector((LEAN * t, 0, 5.0 * t))) + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.14, 0.14), -hang if k % 3 else 0))
        out = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.4)).normalized()
        cards.append({"base": at, "tip": at + out * 0.10 + Vector((0, 0, -0.26)), "width": 0.11, "normal": out, "widest": 0.35, "shade": shade_at(rng.uniform(0.2, 0.95), len(greens))})
    return [quads.build("feu"), leaf_cards("lierre", cards, greens)]


def _lights(quads, center, case, lenses):
    quads.box(center, AXES, (0.36, 0.30, 1.05), case)
    for k, lens in enumerate(lenses):
        z = center.z + 0.33 - 0.33 * k
        quads.box((center.x, center.y - 0.16, z), AXES, (0.22, 0.03, 0.22), lens)
        quads.box((center.x, center.y - 0.24, z + 0.13), AXES, (0.26, 0.18, 0.03), case)
