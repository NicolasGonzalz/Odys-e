"""Pylône électrique de montagne, un peu penché, ses câbles rompus qui pendent. 24 m de haut, les bras selon y.
Référence : zone-4-site-des-portes-lieux.jpeg (Col du plateau)."""
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import Quads
from lowpoly.snowy import AXES, blanket, icicles

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.7, 0.15)
CORNERS = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
LEVELS = [(-0.4, 2.3), (4.0, 1.75), (8.0, 1.25), (11.5, 0.85), (14.5, 0.62), (17.5, 0.5), (20.5, 0.42), (24.0, 0.05)]
ARMS = [(14.5, 4.6), (17.5, 5.6), (20.5, 3.8)]
LEAN = Vector((0.035, 0.05, 0))


def build():
    rng, quads = random.Random(2), Quads()
    steel, rust = flat_material("acier_pylone", (0.33, 0.34, 0.38)), flat_material("rouille", (0.46, 0.28, 0.20))
    wire, glass = flat_material("cable", (0.13, 0.13, 0.15)), flat_material("isolateur", (0.34, 0.50, 0.50))
    spot = lambda level, corner: Vector((corner[0] * level[1], corner[1] * level[1], level[0])) + LEAN * max(0, level[0])  # noqa: E731
    for a, b in zip(CORNERS, CORNERS[1:] + CORNERS[:1]):
        for low, high in zip(LEVELS, LEVELS[1:]):
            quads.beam(spot(low, a), spot(high, a), 0.19 if low[0] < 11 else 0.13, steel)
            quads.beam(spot(low, a), spot(high, b), 0.09, rust if low[0] < 5 else steel)
            quads.beam(spot(low, b), spot(high, a), 0.09, steel)
            quads.beam(spot(high, a), spot(high, b), 0.09, steel)
    for z, reach in ARMS:
        middle = LEAN * z + Vector((0, 0, z))
        for side in (-1, 1):
            end = middle + Vector((0, side * reach, 0.1 if side > 0 else -0.35))
            for x in (-0.4, 0.4):
                quads.beam(middle + Vector((x, side * 0.4, 0)), end, 0.11, steel)
                quads.beam(middle + Vector((x, side * 0.4, 1.3)), end, 0.08, steel)
            quads.box(end - Vector((0, 0, 0.45)), AXES, (0.16, 0.16, 0.8), glass)
            _broken_wire(quads, end - Vector((0, 0, 0.85)), rng, wire)
            blanket(quads, [middle + Vector((-0.35, side * 0.6, 0.02)), middle + Vector((0.35, side * 0.6, 0.02)), end + Vector((0.08, 0, 0.03)), end + Vector((-0.08, 0, 0.03))], 0.13, rng, (1, 4), 0.2)
    for corner in CORNERS:
        quads.box((corner[0] * 2.3, corner[1] * 2.3, 0.05), AXES, (0.9, 0.9, 0.7), flat_material("socle", (0.52, 0.54, 0.58)))
    icicles(quads, spot(LEVELS[1], CORNERS[0]), spot(LEVELS[1], CORNERS[1]), 8, 0.5, rng)
    return [quads.build("pylone")]


def _broken_wire(quads, start, rng, wire):
    way, at, fall = rng.choice((-1, 1)), Vector(start), rng.uniform(4.5, 9.0)
    for k in range(7):
        t = (k + 1) / 7
        to = Vector(start) + Vector((way * 2.2 * t ** 0.6, rng.uniform(-0.12, 0.12), -fall * t ** 1.4))
        quads.beam(at, to, 0.045, wire)
        at = to
