"""Le centre de recrutement d'Odyssée : un bloc de béton et de verre, l'auvent des files d'attente, les bannières, le toit repris par
les herbes. C'est lui que garde le fourgon U-12. La façade regarde +x. 15 × 30 m, 11 m de haut."""
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shade_at, shades
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads
from lowpoly.sign import lettering

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.45, 0.35)
AXES = ((1, 0, 0), (0, 1, 0), UP)
DEEP, WIDE, HIGH = 15.0, 30.0, 11.0
FRONT = DEEP / 2


def build():
    rng, quads = random.Random(16), Quads()
    wall, dark = flat_material("beton_centre", (0.66, 0.65, 0.60)), flat_material("beton_centre_sombre", (0.50, 0.50, 0.48))
    glass, lit = flat_material("vitre_centre", (0.20, 0.32, 0.36)), flat_material("vitre_claire", (0.36, 0.50, 0.52))
    blue, white = flat_material("banniere_bleue", (0.10, 0.20, 0.38)), flat_material("banniere_blanche", (0.82, 0.83, 0.80))
    steel = flat_material("acier_serre", (0.25, 0.25, 0.31))
    quads.box((0, 0, HIGH / 2 - 0.5), AXES, (DEEP, WIDE, HIGH + 1), wall)
    quads.box((0.2, 0, HIGH + 0.3), AXES, (DEEP + 1.2, WIDE + 1.2, 0.9), dark)
    _windows(quads, dark, glass, lit, rng)
    quads.box((FRONT + 0.05, 0, 2.2), AXES, (0.3, 8.4, 4.4), dark)
    for y in (-2.0, 2.0):
        quads.box((FRONT + 0.22, y, 2.0), AXES, (0.1, 3.6, 3.8), glass)
        quads.beam((FRONT + 0.30, y - 1.2, 0.3), (FRONT + 0.30, y + 1.3, 3.6), 0.16, steel)
        quads.beam((FRONT + 0.30, y + 1.2, 0.3), (FRONT + 0.30, y - 1.3, 3.6), 0.16, steel)
    _awning(quads, dark, steel)
    for y in (-11.5, 11.5):
        quads.box((FRONT + 0.25, y, 6.4), AXES, (0.10, 2.4, 6.6), blue)
        for z in (3.15, 9.65):  # les barres qui la tiennent au mur
            quads.box((FRONT + 0.16, y, z), AXES, (0.36, 2.6, 0.12), steel)
        quads.box((FRONT + 0.31, y, 8.3), AXES, (0.05, 1.3, 0.35), white)
        quads.box((FRONT + 0.31, y, 5.0), AXES, (0.05, 1.7, 0.5), white)
    greens = shades("lierre", (0.10, 0.24, 0.10), (0.44, 0.60, 0.24))
    return [quads.build("centre"), leaf_cards("lierre", _ivy(rng, len(greens)), greens),
            lettering("ODYSSÉE", 1.9, (0.12, 0.24, 0.42), (FRONT + 0.03, 0, 8.6)), lettering("CENTRE DE RECRUTEMENT", 0.85, (0.25, 0.27, 0.30), (FRONT + 0.03, 0, 7.0))]


def _windows(quads, dark, glass, lit, rng):
    """De longs bandeaux de vitres, sur trois faces."""
    for z in (3.0, 6.9):
        for side in (-1, 1):
            quads.box((0, side * WIDE / 2, z), AXES, (DEEP - 2.5, 0.3, 1.9), dark)
            for k in range(5):
                quads.box((-5 + 2.5 * k, side * (WIDE / 2 + 0.17), z), AXES, (2.2, 0.06, 1.6), glass if rng.random() < 0.7 else lit)
    for side in (-1, 1):
        quads.box((FRONT, side * 7.3, 2.9), AXES, (0.3, 4.6, 2.1), dark)
        for k in range(2):
            quads.box((FRONT + 0.17, side * (6.2 + 2.2 * k), 2.9), AXES, (0.06, 2.0, 1.8), glass if k else lit)


def _awning(quads, dark, steel):
    quads.box((FRONT + 3.0, 0, 4.75), AXES, (6.0, 12.0, 0.35), dark)
    for y in (-5.6, 5.6):
        quads.beam((FRONT + 5.6, y, -0.4), (FRONT + 5.6, y, 4.6), 0.32, steel)
    for y in (-3.4, -1.1, 1.1, 3.4):
        for z in (0.55, 1.05):
            quads.beam((FRONT + 1.4, y, z), (FRONT + 5.4, y, z), 0.08, steel)
        for x in (1.4, 3.4, 5.4):
            quads.beam((FRONT + x, y, -0.3), (FRONT + x, y, 1.1), 0.09, steel)


def _ivy(rng, count):
    """Le lierre tombe du toit par grandes nappes."""
    cards = []
    for _ in range(5200):
        y = rng.uniform(-WIDE / 2, WIDE / 2)
        fall = rng.random() ** 1.6 * 8.5
        reach = 2.0 + 6.5 * max(0.0, abs(y) / (WIDE / 2) - 0.45) + 1.5 * abs((y * 0.37) % 1 - 0.5)
        if fall > reach:
            continue
        side = rng.random()
        if side < 0.6:
            at, out = Vector((FRONT + rng.uniform(0.1, 0.45), y, HIGH + 0.7 - fall)), Vector((1, 0, 0.3))
        else:
            way = 1 if side < 0.8 else -1
            at, out = Vector((rng.uniform(-FRONT, FRONT), way * (WIDE / 2 + rng.uniform(0.1, 0.4)), HIGH + 0.7 - fall)), Vector((0, way, 0.3))
        size = rng.uniform(0.34, 0.6)
        tip = at + (Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.4, 0.4), -1)) + out * 0.3).normalized() * size
        cards.append({"base": at, "tip": tip, "width": size * 0.45, "normal": out.normalized(), "widest": 0.35, "shade": shade_at(rng.uniform(0.15, 1.0) - fall * 0.03, count)})
    return cards
