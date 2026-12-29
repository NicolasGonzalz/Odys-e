"""Cabane sur pilotis : une pièce ouverte à +x, une galerie, un toit de planches moussues à demi envolé, un escalier.

Référence : art/concepts/ambiances/zones-1-3-5-lieux.jpeg (Les Villages sur pilotis). Plancher à 1,6 m, cabane de
5 × 5 m, galerie de 1,6 m devant. Les volumes qui arrêtent le joueur sont dans tools/worldgen/elements.json.
"""
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shade_at, shades
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

CENTERED = False
OUTLINE = False
FLOOR, HALF, PORCH = 1.6, 2.5, 1.6
WALL, RIDGE = 2.4, 4.0       # au-dessus du plancher
DOOR = (-0.55, 0.55, 2.05)
AXES = ((1, 0, 0), (0, 1, 0), UP)
STEPS = 5


def build():
    rng, quads = random.Random(31), Quads()
    planks = [flat_material(f"planche_{i}", c) for i, c in enumerate(((0.45, 0.36, 0.31), (0.38, 0.30, 0.27), (0.51, 0.42, 0.34)))]
    post, moss = flat_material("bois_marais", (0.33, 0.26, 0.24)), flat_material("toit_mousse", (0.29, 0.38, 0.21))
    _stilts(quads, post, rng)
    _floor(quads, planks, rng)
    for y in (-HALF + 0.2, 0.0, HALF - 0.2):  # les solives, sous tout le plancher
        quads.beam((-HALF, y, FLOOR - 0.16), (HALF + PORCH - 0.05, y, FLOOR - 0.16), 0.14, post)
    for wall in ("dos", "gauche", "droite", "devant"):
        _wall(quads, wall, planks, rng)
    _roof(quads, planks, moss, post, rng)
    _stairs(quads, planks, post)
    greens = shades("lierre", (0.08, 0.20, 0.12), (0.32, 0.48, 0.20))
    return [quads.build("cabane"), leaf_cards("lierre", _hanging_moss(rng, len(greens)), greens)]


def _stilts(quads, post, rng):
    for x in (-HALF + 0.2, 0.0, HALF - 0.1, HALF + PORCH - 0.15):
        for y in (-HALF + 0.2, HALF - 0.2):
            top = FLOOR + (1.0 if x > HALF else 0.0)  # ceux de la galerie portent la rambarde
            quads.beam((x + rng.uniform(-0.15, 0.15), y, -1.5), (x, y, top), 0.22, post)
    for y in (-HALF + 0.2, HALF - 0.2):
        quads.beam((-HALF + 0.2, y, 0.1), (0.0, y, FLOOR - 0.2), 0.10, post)
        quads.beam((HALF, y, FLOOR + 0.95), (HALF + PORCH, y, FLOOR + 0.95), 0.09, post)
    for a, b in ((-HALF + 0.2, -0.9), (0.9, HALF - 0.2)):  # l'escalier arrive entre les deux
        quads.beam((HALF + PORCH - 0.15, a, FLOOR + 0.95), (HALF + PORCH - 0.15, b, FLOOR + 0.95), 0.09, post)


def _floor(quads, planks, rng):
    count = 22
    for i in range(count):
        x = -HALF + (2 * HALF + PORCH) * (i + 0.5) / count
        quads.box((x, rng.uniform(-0.05, 0.05), FLOOR - 0.05), AXES, ((2 * HALF + PORCH) / count - 0.03, 2 * HALF + rng.uniform(0, 0.25), 0.10), rng.choice(planks))


def _wall(quads, wall, planks, rng):
    """Des planches debout, avec des trous ; la porte devant, une fenêtre sur les côtés."""
    count = 16
    for i in range(count):
        t = -HALF + 2 * HALF * (i + 0.5) / count
        size = 2 * HALF / count - 0.02
        spans = [(0.0, WALL)]
        if wall == "devant" and DOOR[0] - 0.1 < t < DOOR[1] + 0.1:
            spans = [(DOOR[2], WALL)]
        elif wall in ("gauche", "droite") and abs(t) < 0.65:
            spans = [(0.0, 0.9), (1.75, WALL)]
        elif rng.random() < 0.10:
            spans = [(0.0, rng.uniform(0.5, 1.6))]
        for low, high in spans:
            middle = FLOOR + (low + high) / 2
            tone = rng.choice(planks)
            if wall in ("dos", "devant"):
                quads.box((-HALF if wall == "dos" else HALF, t, middle), AXES, (0.08, size, high - low), tone)
            else:
                quads.box((t, -HALF if wall == "gauche" else HALF, middle), AXES, (size, 0.08, high - low), tone)


def _roof(quads, planks, moss, post, rng):
    """Deux pentes de planches, faîte le long de x ; un bout s'est envolé, on voit les chevrons."""
    low, long = 0.55, 2 * HALF + 1.4
    for side in (-1, 1):
        eave, ridge = Vector((0, side * (HALF + low), FLOOR + WALL - 0.35)), Vector((0, 0, FLOOR + RIDGE))
        slope = (ridge - eave).normalized()
        out = slope.cross(Vector((side, 0, 0))).normalized()
        out = out if out.z > 0 else -out
        for i in range(15):
            x = -HALF - 0.5 + long * (i + 0.5) / 15
            start = 0.0 if not (side > 0 and 7 <= i <= 10) else rng.uniform(0.55, 0.9)
            a, b = eave.lerp(ridge, start), ridge
            middle = (a + b) / 2 + Vector((x, 0, 0)) + out * rng.uniform(0.02, 0.07)
            quads.box(middle, ((1, 0, 0), slope, out), (long / 15 - 0.02, (b - a).length, 0.06), moss if rng.random() < 0.5 else rng.choice(planks))
        for x in (-HALF, 0.0, HALF):
            quads.beam(eave + Vector((x, 0, -0.08)), ridge + Vector((x, 0, -0.08)), 0.11, post)
    quads.beam((-HALF - 0.6, 0, FLOOR + RIDGE + 0.02), (HALF + 1.0, 0, FLOOR + RIDGE + 0.02), 0.14, post)
    for x in (-HALF, HALF):  # pignons
        for i in range(8):
            y = -HALF + 2 * HALF * (i + 0.5) / 8
            top = (RIDGE - WALL) * (1 - abs(y) / HALF)
            if top > 0.25:
                quads.box((x, y, FLOOR + WALL + top / 2), AXES, (0.07, 2 * HALF / 8 - 0.02, top), rng.choice(planks))


def _stairs(quads, planks, post):
    start = HALF + PORCH
    for k in range(STEPS):
        z = FLOOR * (STEPS - k) / (STEPS + 1)
        quads.box((start + 0.17 + k * 0.34, 0, z - 0.04), AXES, (0.34, 1.6, 0.08), planks[k % 3])
    for y in (-0.8, 0.8):
        quads.beam((start, y, FLOOR - 0.15), (start + STEPS * 0.34 + 0.1, y, -0.05), 0.12, post)


def _hanging_moss(rng, count):
    """Mousses et lianes qui pendent du bord du toit."""
    cards = []
    for _ in range(260):
        side, x = rng.choice((-1, 1)), rng.uniform(-HALF - 0.5, HALF + 0.9)
        t = max(0.0, rng.gauss(0.0, 0.35))
        base = Vector((x, side * (HALF + 0.55) * (1 - min(t, 0.95)), FLOOR + WALL - 0.28 + (RIDGE - WALL + 0.35) * min(t, 0.95)))
        out = Vector((0, side * 0.6, 0.8 if t > 0.08 else 0.1)).normalized()
        size = rng.uniform(0.25, 0.55)
        cards.append({"base": base, "tip": base + (Vector((rng.uniform(-0.3, 0.3), side * 0.2, -1.0))).normalized() * size, "width": size * 0.30,
                      "normal": out, "shade": shade_at(rng.uniform(0.2, 0.9), count)})
    return cards
