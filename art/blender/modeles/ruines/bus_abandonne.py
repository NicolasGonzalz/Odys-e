"""Bus de ville abandonné : peinture passée, vitres crevées, pneus à plat, porte ouverte, lierre et mousse sur le toit. 10,5 m de long,
l'avant vers +x. Il barre les avenues de la Ville engloutie (zone 2)."""
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shade_at, shades
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.9, 0.35)
AXES = ((1, 0, 0), (0, 1, 0), UP)
LONG, HALF, LOW, SILL, HEAD, ROOF = 10.5, 1.25, 0.45, 1.55, 2.55, 2.95
BAYS = 7


def build():
    rng, quads = random.Random(21), Quads()
    paint, dark = flat_material("peinture_bus", (0.62, 0.42, 0.22)), flat_material("bas_de_caisse", (0.27, 0.25, 0.25))
    cream, rust = flat_material("creme_bus", (0.66, 0.62, 0.52)), flat_material("rouille", (0.50, 0.27, 0.16))
    glass, black = flat_material("vitre_sale", (0.20, 0.29, 0.30)), flat_material("pneu", (0.11, 0.11, 0.12))
    moss, lamp = flat_material("mousse", (0.30, 0.40, 0.16)), flat_material("phare_eteint", (0.62, 0.62, 0.56))
    _hull(quads, paint, cream, dark, rust)
    _windows(quads, rng, cream, glass)
    _ends(quads, paint, cream, glass, dark, lamp)
    for x in (-3.1, 3.0):
        for side in (-1, 1):
            _wheel(quads, (x, side * (HALF - 0.12), 0.42), black, rust)
    for _ in range(9):
        x, y = rng.uniform(-4.6, 4.6), rng.uniform(-0.8, 0.8)
        quads.box((x, y, ROOF + 0.03), AXES, (rng.uniform(0.6, 1.7), rng.uniform(0.4, 1.0), 0.07), moss)
    for k in range(6):
        x = -4.4 + 1.6 * k
        side = rng.choice((-1, 1))
        quads.box((x, side * (HALF + 0.012), rng.uniform(0.6, 1.0)), AXES, (rng.uniform(0.4, 0.9), 0.02, rng.uniform(0.2, 0.45)), rust)
    greens = shades("lierre", (0.10, 0.24, 0.10), (0.42, 0.58, 0.22))
    return [quads.build("bus"), leaf_cards("lierre", _ivy(rng, len(greens)), greens)]


def _hull(quads, paint, cream, dark, rust):
    quads.box((0, 0, LOW + 0.1), AXES, (LONG - 0.2, 2 * HALF - 0.1, 0.2), dark)
    for side in (-1, 1):
        door = side > 0
        for start, end in ((-LONG / 2, 3.65), (4.75, LONG / 2)) if door else ((-LONG / 2, LONG / 2),):
            quads.box(((start + end) / 2, side * HALF, (LOW + SILL) / 2 + 0.05), AXES, (end - start, 0.10, SILL - LOW), paint)
            quads.box(((start + end) / 2, side * (HALF + 0.03), 1.28), AXES, (end - start, 0.06, 0.12), cream)
        quads.box((0, side * HALF, (HEAD + ROOF) / 2), AXES, (LONG, 0.10, ROOF - HEAD), cream)
    quads.box((0, 0, ROOF - 0.05), AXES, (LONG, 2 * HALF, 0.12), cream)
    quads.box((-1.6, 0, ROOF + 0.12), AXES, (2.2, 1.3, 0.24), rust)
    for y in (0.95, 1.45):  # la porte pliante, restée entrouverte
        quads.box((3.75 if y < 1.2 else 4.0, y, 1.5), AXES, (0.06, 0.5, 1.95), dark)
    for x in range(-4, 4):
        for side in (-0.75, 0.75):
            quads.box((x + 0.3, side, 1.05), AXES, (0.45, 0.8, 0.12), dark)
            quads.box((x + 0.3, side, (LOW + 1.05) / 2), AXES, (0.2, 0.6, 1.05 - LOW), dark)  # le pied
            quads.box((x + 0.08, side, 1.4), AXES, (0.10, 0.8, 0.7), dark)


def _windows(quads, rng, cream, glass):
    bay = LONG / BAYS
    for side in (-1, 1):
        for k in range(BAYS + 1):
            x = -LONG / 2 + k * bay
            if side < 0 or not 3.7 < x < 4.7:
                quads.box((x, side * HALF, (SILL + HEAD) / 2), AXES, (0.14, 0.10, HEAD - SILL), cream)
        for k in range(BAYS):
            x = -LONG / 2 + (k + 0.5) * bay
            if side > 0 and x > 3.4:
                continue
            fate = rng.random()
            if fate < 0.45:
                quads.box((x, side * HALF, (SILL + HEAD) / 2), AXES, (bay - 0.14, 0.03, HEAD - SILL), glass)
            elif fate < 0.8:  # crevée : il reste des éclats en bas
                _shards(quads, rng, x, side * HALF, bay - 0.14, glass)


def _shards(quads, rng, x, y, width, glass):
    points = [(x - width / 2, y, SILL)] + [(x - width / 2 + width * k / 5, y, SILL + rng.uniform(0.05, 0.42)) for k in range(6)] + [(x + width / 2, y, SILL)]
    for a, b in zip(points[1:-2], points[2:-1]):
        quads.face([(a[0], y, SILL), (b[0], y, SILL), b, a], (0, 1 if y > 0 else -1, 0), glass)
        quads.face([a, b, (b[0], y, SILL), (a[0], y, SILL)], (0, -1 if y > 0 else 1, 0), glass)


def _ends(quads, paint, cream, glass, dark, lamp):
    for way in (-1, 1):
        x = way * LONG / 2
        quads.box((x, 0, (LOW + 1.35) / 2 + 0.05), AXES, (0.12, 2 * HALF, 1.35 - LOW), paint)
        quads.box((x, 0, 2.72), AXES, (0.14, 2 * HALF, 0.48), cream)
        for y in (-HALF + 0.06, HALF - 0.06, 0):
            quads.box((x, y, 1.95), AXES, (0.12, 0.12 if y else 0.07, 1.2), cream)
        quads.box((x + way * 0.08, 0, 0.45), AXES, (0.16, 2 * HALF + 0.05, 0.26), dark)
        for y in (-0.9, 0.9):
            quads.box((x + way * 0.07, y, 0.85), AXES, (0.06, 0.32, 0.22), lamp)
        quads.box((x, -HALF / 2, 1.95), AXES, (0.03, HALF - 0.1, 1.15), glass)
    quads.box((LONG / 2 + 0.08, 0, 2.72), AXES, (0.03, 1.5, 0.3), dark)


def _wheel(quads, center, black, rust):
    import math
    x, y, r = center
    out = 1 if y > 0 else -1
    ring = [(x + math.cos(k * math.tau / 12) * r, max(0.02, 0.36 + math.sin(k * math.tau / 12) * r)) for k in range(12)]
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        outward = Vector(((ax + bx) / 2 - x, 0, (az + bz) / 2 - 0.36)).normalized()
        quads.face([(ax, y - 0.17, az), (ax, y + 0.17, az), (bx, y + 0.17, bz), (bx, y - 0.17, bz)], outward, black)
    side = y + out * 0.17
    face = [(px, side, pz) for px, pz in ring]
    quads.face(face if out < 0 else face[::-1], (0, out, 0), black)
    quads.box((x, side, 0.38), AXES, (0.36, 0.05, 0.36), rust)


def _ivy(rng, shades_count):
    cards = []
    for _ in range(520):
        x, z = rng.uniform(-LONG / 2, 1.5), rng.uniform(0.7, ROOF)
        if rng.random() > 0.15 + 0.85 * (abs(x + 3.2) < 1.2 + 0.5 * (z - 1.0)):
            continue
        side = -1 if rng.random() < 0.7 else 1
        at = Vector((x, side * (HALF + rng.uniform(0.06, 0.16)), z))
        cards.append({"base": at, "tip": at + Vector((rng.uniform(-0.18, 0.18), side * 0.10, -0.32)), "width": 0.15, "normal": Vector((0, side, 0.3)).normalized(), "widest": 0.35,
                      "shade": shade_at(rng.uniform(0.2, 0.95), shades_count)})
    return cards
