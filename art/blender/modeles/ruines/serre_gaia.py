"""Grande serre de Gaïa : ossature d'acier sombre, presque plus de vitres, un pan de toit effondré, mangée de lierre.
C'est d'ici que tout est parti (docs/ZONES.md, zone 3). On y entre par les deux pignons.

Référence : art/concepts/ambiances/zone-3-terres-noyees.jpg. 34 m (selon x) × 16 m, faîte à 11 m.
"""
import random

from mathutils import Vector, noise

from lowpoly.foliage import leaf_cards, shade_at, shades
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
LONG, WIDE = 34.0, 16.0
WALL, RIDGE = 6.0, 11.0
BAYS, ROWS = 10, 5           # travées en longueur, montants par pignon et pannes par pente
PLINTH = 0.7
DOOR = 4.0
FALLEN = (6, 7, 8)           # travées du versant +y tombées à l'intérieur
SEED = 12


def build():
    rng = random.Random(SEED)
    quads = Quads()
    steel, thin = flat_material("acier_serre", (0.25, 0.25, 0.31)), flat_material("acier_fin", (0.30, 0.29, 0.34))
    glass = [flat_material("vitre_serre", (0.30, 0.42, 0.46)), flat_material("vitre_sale", (0.24, 0.36, 0.33))]
    _plinth(quads, flat_material("socle_serre", (0.44, 0.43, 0.46)))
    for i in range(BAYS + 1):
        _arch(quads, i, steel, thin)
    _purlins(quads, steel, thin)
    _gables(quads, steel, thin)
    _panes(quads, glass, rng)
    _wreck(quads, thin, glass[0], rng)
    greens = shades("lierre", (0.08, 0.20, 0.12), (0.34, 0.52, 0.22))
    return [quads.build("serre"), leaf_cards("lierre", _ivy(rng, len(greens)), greens)]


def _x(i):
    return -LONG / 2 + LONG * i / BAYS


def _roof(side, t):
    """Point de la pente : t = 0 au mur, 1 au faîte."""
    return side * WIDE / 2 * (1 - t), WALL + (RIDGE - WALL) * t


def _plinth(quads, stone):
    axes = ((1, 0, 0), (0, 1, 0), UP)
    for side in (-1, 1):
        quads.box((0, side * WIDE / 2, PLINTH / 2 - 0.5), axes, (LONG + 0.5, 0.5, PLINTH + 1), stone)
        for end in (-1, 1):
            half = (WIDE - DOOR) / 2
            quads.box((end * LONG / 2, side * (DOOR + half) / 2, PLINTH / 2 - 0.5), axes, (0.5, half, PLINTH + 1), stone)


def _arch(quads, i, steel, thin):
    """Un portique : deux poteaux, deux arbalétriers (celui qui s'est rompu pend), un entrait."""
    x = _x(i)
    for side in (-1, 1):
        quads.beam((x, side * WIDE / 2, 0), (x, side * WIDE / 2, WALL), 0.24, steel)
        broken = side > 0 and i in FALLEN[1:]
        top = 0.42 if broken else 1.0
        quads.beam((x, *_roof(side, 0)), (x, *_roof(side, top)), 0.22, steel)
        if broken:
            y, z = _roof(side, top)
            quads.beam((x, y, z), (x + 0.5, y - 0.9, z - 2.3), 0.18, steel)
    if i % 2 == 0:
        quads.beam((x, *_roof(-1, 0.35)), (x, *_roof(1, 0.35)), 0.12, thin)


def _purlins(quads, steel, thin):
    """Les barres en longueur : sablières, lisses des murs, pannes du toit et faîtière."""
    ends = (_x(0), _x(BAYS))
    for side in (-1, 1):
        for z, thick, metal in ((WALL, 0.24, steel), (2.4, 0.10, thin), (4.2, 0.10, thin)):
            quads.beam((ends[0], side * WIDE / 2, z), (ends[1], side * WIDE / 2, z), thick, metal)
        for k in range(1, ROWS):
            at = _roof(side, k / ROWS)
            stop = _x(FALLEN[0]) if side > 0 and k > 1 else ends[1]
            quads.beam((ends[0], *at), (stop, *at), 0.10, thin)
            if stop != ends[1]:
                quads.beam((_x(FALLEN[-1] + 1), *at), (ends[1], *at), 0.10, thin)
    quads.beam((ends[0], 0, RIDGE), (_x(FALLEN[0] + 1), 0, RIDGE), 0.26, steel)
    quads.beam((_x(FALLEN[-1]), 0, RIDGE), (ends[1], 0, RIDGE), 0.26, steel)


def _gables(quads, steel, thin):
    for end in (_x(0), _x(BAYS)):
        for k in range(1, 2 * ROWS):
            y = -WIDE / 2 + WIDE * k / (2 * ROWS)
            top = RIDGE - (RIDGE - WALL) * abs(y) / (WIDE / 2)
            quads.beam((end, y, 3.6 if abs(y) < DOOR / 2 else 0), (end, y, top), 0.12, thin)
        for y in (-DOOR / 2, DOOR / 2):
            quads.beam((end, y, 0), (end, y, 3.6), 0.22, steel)
        quads.beam((end, -WIDE / 2, 3.6), (end, WIDE / 2, 3.6), 0.18, steel)
        quads.beam((end, -WIDE / 2, WALL), (end, WIDE / 2, WALL), 0.20, steel)


def _panes(quads, glass, rng):
    """Les vitres qui tiennent encore : surtout en bas des murs et près du faîte."""
    for i in range(BAYS):
        for side in (-1, 1):
            for low, high in ((PLINTH, 2.35), (2.45, 4.15), (4.25, WALL - 0.1)):
                if rng.random() < 0.20:
                    _pane(quads, i, [(side * WIDE / 2, low), (side * WIDE / 2, high)], Vector((0, side, 0)), glass, rng)
            for k in range(ROWS):
                if rng.random() < 0.16 and not (side > 0 and i in FALLEN):
                    _pane(quads, i, [_roof(side, k / ROWS + 0.01), _roof(side, (k + 1) / ROWS - 0.01)], Vector((0, side * 5, 8)), glass, rng)


def _pane(quads, i, edge, out, glass, rng):
    """Une vitre, souvent réduite à un éclat resté dans l'angle."""
    (y0, z0), (y1, z1) = edge
    a, b = _x(i) + 0.08, _x(i + 1) - 0.08
    corners = [Vector((a, y0, z0)), Vector((b, y0, z0)), Vector((b, y1, z1)), Vector((a, y1, z1))]
    if rng.random() < 0.6:
        corners[2] = corners[1].lerp(corners[2], rng.uniform(0.2, 0.6))
    metal = rng.choice(glass)
    quads.face(corners, out.normalized(), metal)
    quads.face(corners[::-1], -out.normalized(), metal)


def _wreck(quads, thin, glass, rng):
    """Le pan tombé, au sol : barres en vrac et une plaque de vitrage encore dans son cadre."""
    for _ in range(9):
        x, y = rng.uniform(_x(FALLEN[0]), _x(FALLEN[-1] + 1)), rng.uniform(2.2, 6.8)
        reach = Vector((rng.uniform(-2.2, 2.2), rng.uniform(-1.4, 1.4), rng.uniform(0.2, 1.3)))
        quads.beam(Vector((x, y, 0.05)), Vector((x, y, 0.05)) + reach, 0.10, thin)


def _ivy(rng, count):
    """Le lierre monte aux poteaux, court sur les pannes et pend du toit."""
    cards = []
    for _ in range(3400):
        side = rng.choice((-1, 1))
        x = rng.uniform(-LONG / 2, LONG / 2)
        climb = rng.uniform(0, WALL + 6.5)
        thick = noise.noise(Vector((x * 0.30, climb * 0.12, side * 7.0)))
        if thick < rng.uniform(-0.02, 0.22):
            continue
        if climb < WALL:
            base, out = Vector((x, side * WIDE / 2, climb)), Vector((0, side, 0.2))
        else:
            t = (climb - WALL) / 6.5
            if side > 0 and _x(FALLEN[0]) < x < _x(FALLEN[-1] + 1):
                continue
            base, out = Vector((x, *_roof(side, t))), Vector((0, side * 0.5, 0.85))
        base += out.normalized() * rng.uniform(0.05, 0.3)
        size = rng.uniform(0.30, 0.55)
        tip = base + (Vector((rng.uniform(-0.6, 0.6), 0, -1)) + out * 0.3).normalized() * size
        cards.append({"base": base, "tip": tip, "width": size * 0.42, "normal": (out + UP * 0.3).normalized(), "widest": 0.3,
                      "shade": shade_at(0.35 + thick + rng.uniform(-0.2, 0.2), count)})
    return cards
