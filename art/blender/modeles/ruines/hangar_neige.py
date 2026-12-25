"""Hangar militaire éventré : portiques d'acier, tôles rouillées, toit crevé et enneigé, stalactites, machines et caisses à l'intérieur.
26 m (selon x) sur 14 m, 8,5 m de haut ; ouvert aux deux bouts, on le traverse. Référence : zone-4-site-des-portes-lieux.jpeg (Les Hangars)."""
import random

from lowpoly.materials import flat_material
from lowpoly.quads import Quads
from lowpoly.snowy import AXES, blanket, drift, icicles

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.55, 0.3)
LONG, HALF, EAVE, RIDGE, FRAMES = 26.0, 7.0, 5.4, 8.4, 6


def build():
    rng, quads = random.Random(17), Quads()
    steel, rust = flat_material("acier_hangar", (0.27, 0.23, 0.24)), flat_material("rouille", (0.50, 0.27, 0.16))
    sheets = [flat_material("tole_grise", (0.40, 0.42, 0.46)), flat_material("tole_passee", (0.34, 0.35, 0.40)), rust]
    floor = flat_material("dalle_hangar", (0.40, 0.41, 0.44))
    quads.box((0, 0, 0.0), AXES, (LONG, 2 * HALF, 0.3), floor)
    step = LONG / (FRAMES - 1)
    for k in range(FRAMES):
        _frame(quads, -LONG / 2 + k * step, steel, rust)
    _walls(quads, rng, sheets, steel)
    _roof(quads, rng, sheets, steel, step)
    _inside(quads, rng, steel, rust)
    for x, y in ((-9, -HALF - 0.7), (4, HALF + 0.7), (11, -HALF - 0.6), (LONG / 2 - 1.5, HALF - 1.8), (-LONG / 2 + 1.0, -HALF + 1.6)):
        drift(quads, (x, y, 0.12), (rng.uniform(4, 6), 2.4, rng.uniform(0.6, 1.1)), rng)
    return [quads.build("hangar")]


def _frame(quads, x, steel, rust):
    for side in (-1, 1):
        quads.beam((x, side * HALF, 0), (x, side * HALF, EAVE), 0.34, steel)
        quads.beam((x, side * HALF, EAVE), (x, 0, RIDGE), 0.28, steel)
        quads.beam((x, side * HALF, EAVE - 1.3), (x, side * (HALF - 2.0), EAVE + 0.75), 0.16, rust)
        quads.beam((x, side * HALF * 0.5, EAVE + 0.1), (x, side * HALF * 0.5, (EAVE + RIDGE) / 2), 0.13, steel)
        quads.beam((x, side * HALF * 0.5, EAVE + 0.1), (x, 0, RIDGE - 0.1), 0.13, steel)
    quads.beam((x, -HALF, EAVE + 0.1), (x, HALF, EAVE + 0.1), 0.18, steel)


def _walls(quads, rng, sheets, steel):
    for side in (-1, 1):
        for k in range(26):
            x, fate = -LONG / 2 + 0.5 + k, rng.random()
            if fate < 0.10:
                continue
            low = 0.0 if fate > 0.22 else rng.uniform(1.2, 2.6)
            high = EAVE + 0.1 - (rng.uniform(0.4, 1.8) if fate > 0.86 else 0)
            quads.box((x, side * (HALF + 0.2), (low + high) / 2), AXES, (0.97, 0.10, high - low), sheets[min(2, int(rng.random() * 2.35))])
        for z in (1.6, 3.6):
            quads.beam((-LONG / 2, side * (HALF + 0.08), z), (LONG / 2, side * (HALF + 0.08), z), 0.13, steel)


def _roof(quads, rng, sheets, steel, step):
    for side in (-1, 1):
        for j in range(4):
            y, z = side * HALF * (1 - j / 4), EAVE + (RIDGE - EAVE) * j / 4 + 0.18
            quads.beam((-LONG / 2, y, z), (LONG / 2, y, z), 0.12, steel)
        for k in range(FRAMES - 1):
            for j in range(3):
                broken = (k, j, side) in {(1, 1, 1), (1, 2, 1), (2, 2, 1), (2, 1, 1), (2, 2, -1), (3, 0, -1), (3, 1, 1)}
                if broken:
                    continue
                xs = (-LONG / 2 + k * step, -LONG / 2 + (k + 1) * step)
                y0, y1 = side * (HALF + 0.35) * (1 - j / 3), side * HALF * (1 - (j + 1) / 3)
                z0, z1 = EAVE + 0.27 + (RIDGE - EAVE) * j / 3 - (0.1 if j == 0 else 0), EAVE + 0.27 + (RIDGE - EAVE) * (j + 1) / 3
                corners = [(xs[0], y0, z0), (xs[1], y0, z0), (xs[1], y1, z1), (xs[0], y1, z1)]
                normal = (0, side * (RIDGE - EAVE), HALF)
                quads.face(corners, normal, sheets[(k + j) % 2])
                quads.face(corners[::-1], tuple(-n for n in normal), sheets[(k + j) % 2])
                blanket(quads, corners, 0.26, rng, (4, 2), 0.12)
        quads.beam((-LONG / 2, side * (HALF + 0.35), EAVE + 0.22), (LONG / 2, side * (HALF + 0.35), EAVE + 0.22), 0.14, steel)  # la gouttière
        icicles(quads, (-LONG / 2, side * (HALF + 0.35), EAVE + 0.2), (LONG / 2, side * (HALF + 0.35), EAVE + 0.2), 46, 0.9, rng)
    for x in (-LONG / 2, LONG / 2):
        icicles(quads, (x, -HALF, EAVE + 0.05), (x, HALF, EAVE + 0.05), 24, 1.1, rng)


def _inside(quads, rng, steel, rust):
    wood, tank = flat_material("bois_caisse", (0.50, 0.38, 0.26)), flat_material("cuve_rouillee", (0.44, 0.25, 0.18))
    dark = flat_material("machine", (0.24, 0.25, 0.29))
    for x, y, size in ((-9.5, 5.3, 1.5), (-7.8, 5.5, 1.2), (-9.3, 5.4, 1.0), (6.5, -5.4, 1.4), (8.2, -5.6, 1.1)):
        z = 0.15 + size / 2 + (1.5 if size == 1.0 else 0)
        quads.box((x, y, z), AXES, (size,) * 3, wood)
        for way in (-1, 1):
            quads.box((x + way * size * 0.42, y, z), AXES, (0.10, size + 0.06, size + 0.06), rust)
    quads.box((4.5, 5.2, 0.95), AXES, (4.2, 1.7, 1.6), dark)      # la génératrice
    quads.box((4.0, 5.2, 1.95), AXES, (2.2, 1.2, 0.5), rust)
    quads.beam((5.8, 5.2, 1.7), (5.8, 5.2, 3.6), 0.28, tank)
    quads.box((-3.5, -5.6, 1.0), AXES, (3.2, 1.2, 0.10), steel)    # l'établi
    for x in (-4.9, -2.1):
        quads.box((x, -5.6, 0.55), AXES, (0.10, 1.1, 0.85), steel)
    for k in range(7):  # la charpente tombée du trou du toit
        x, y = rng.uniform(-5, 2), rng.uniform(0.2, 3.5)
        quads.beam((x, y, 0.2), (x + rng.uniform(-2.2, 2.2), y + rng.uniform(-1.4, 1.4), rng.uniform(0.25, 0.9)), 0.14, steel if k % 2 else rust)
    drift(quads, (-2.2, 2.4, 0.12), (6.5, 4.2, 0.75), rng)
