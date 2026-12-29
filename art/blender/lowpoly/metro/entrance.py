"""Une bouche de métro : couloir, escalier, muret, grille verte rouillée, portique « MÉTRO » et lierre.

Décrite pour la sortie x > 0 ; `turned` en fait la sortie opposée (demi-tour autour de l'axe des escaliers)."""
import math

from mathutils import Matrix, Vector

from ..foliage import leaf_cards, shade_at, shades
from ..materials import flat_material
from ..quads import UP, Quads
from ..shapes import box
from ..sign import lettering
from . import (CORRIDOR_H, HALL_X, OPEN_X, STAIR_BOTTOM_X, STAIR_CEILING, STAIR_HALF, STAIR_TOP_X, STAIR_Y, STEPS,
               STREET_Z)
from .hall import AXES, tile_at, tiles

RIM_M, RIM_WIDTH = 0.45, 0.40       # muret autour de la trémie
RAIL_M = 1.25                       # haut de la grille, au-dessus de la rue
LEAF_M = 0.26
SOUTH, NORTH = STAIR_Y - STAIR_HALF, STAIR_Y + STAIR_HALF


def entrance(name, rng, turned):
    quads = Quads()
    _walls(quads, rng)
    _steps(quads)
    _rim(quads)
    _fence(quads)
    greens = shades("lierre", (0.12, 0.26, 0.10), (0.42, 0.58, 0.22))
    parts = [quads.build(name), leaf_cards(f"{name}_lierre", _ivy(rng, len(greens)), greens), *_portal()]
    if turned:
        _half_turn(parts)
    return parts


def _half_turn(parts):
    """Demi-tour autour de l'axe des escaliers, normales imposées comprises."""
    pivot = Vector((0, STAIR_Y, 0))
    turn = Matrix.Translation(pivot) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation(-pivot)
    for part in parts:
        soft = part.data.attributes.get("normale_douce")
        if soft:
            for item in soft.data:
                item.vector = (-item.vector[0], -item.vector[1], item.vector[2])
        part.matrix_world = turn @ part.matrix_basis


def _slab(quads, low, high, material):
    quads.box([(a + b) / 2 for a, b in zip(low, high)], AXES, [b - a for a, b in zip(low, high)], material)


def step_height(x):
    """Hauteur des marches en x (le quai avant, la rue après)."""
    share = (x - STAIR_BOTTOM_X) / (STAIR_TOP_X - STAIR_BOTTOM_X)
    return max(0.0, min(1.0, share)) * STREET_Z


def _walls(quads, rng):
    """Carreaux sur les deux murs ; plafond du couloir puis de l'escalier, et linteau à l'air libre."""
    look = tiles()
    for y, way in ((SOUTH, 1), (NORTH, -1)):
        for i in range(int(STAIR_TOP_X - HALL_X)):
            x0 = HALL_X + i
            top = CORRIDOR_H if x0 < STAIR_BOTTOM_X else STAIR_CEILING if x0 < OPEN_X else STREET_Z + 0.02
            z = max(0.0, step_height(x0) - 0.3)
            while z < top - 1e-6:
                high = min(top, z + 0.45)
                above = z - step_height(x0 + 0.5)
                quads.face([(x0, y, z), (x0 + 1, y, z), (x0 + 1, y, high), (x0, y, high)], (0, way, 0),
                           tile_at(look, x0 + y * 7, max(above, 0.46 if x0 > STAIR_BOTTOM_X + 1 else z), rng))
                z = high
    bare = look["bare"]
    _slab(quads, (HALL_X, SOUTH - 0.4, CORRIDOR_H), (STAIR_BOTTOM_X, NORTH + 0.4, STREET_Z - 0.1), bare)
    _slab(quads, (STAIR_BOTTOM_X, SOUTH - 0.4, STAIR_CEILING), (OPEN_X, NORTH + 0.4, STREET_Z - 0.1), bare)


def _steps(quads):
    stones = [flat_material(f"marche_{i}", (c, c * 0.97, c * 0.87)) for i, c in enumerate((0.50, 0.56))]
    moss = flat_material("marche_mousse", (0.33, 0.40, 0.20))
    run, rise = (STAIR_TOP_X - STAIR_BOTTOM_X) / STEPS, STREET_Z / (STEPS + 1)
    _slab(quads, (HALL_X, SOUTH, -0.4), (STAIR_BOTTOM_X + run, NORTH, 0.0), flat_material("quai", (0.50, 0.49, 0.44)))
    for k in range(STEPS):
        x, top = STAIR_BOTTOM_X + k * run, rise * (k + 1)
        _slab(quads, (x, SOUTH, top - 0.45), (x + run + 0.02, NORTH, top), stones[k % 2])
        if k % 3 == 1:
            for y, width in ((SOUTH, 0.55), (NORTH - 0.4, 0.4)):
                _slab(quads, (x, y, top), (x + run, y + width, top + 0.02), moss)


def _rim(quads):
    """Muret de pierre sur les trois côtés de la trémie."""
    stone, cap = flat_material("muret", (0.56, 0.54, 0.47)), flat_material("muret_dessus", (0.66, 0.64, 0.56))
    top = STREET_Z + RIM_M
    sides = [((OPEN_X - RIM_WIDTH, SOUTH - RIM_WIDTH), (STAIR_TOP_X, SOUTH)),
             ((OPEN_X - RIM_WIDTH, NORTH), (STAIR_TOP_X, NORTH + RIM_WIDTH)),
             ((OPEN_X - RIM_WIDTH, SOUTH), (OPEN_X, NORTH))]
    for (x0, y0), (x1, y1) in sides:
        _slab(quads, (x0, y0, STREET_Z - 1.0), (x1, y1, top), stone)
        _slab(quads, (x0 - 0.05, y0 - 0.05, top), (x1 + 0.05, y1 + 0.05, top + 0.09), cap)


def fence_lines():
    """Les trois côtés de la grille : (début, fin) au milieu du muret."""
    half = RIM_WIDTH / 2
    west, east = OPEN_X - half, STAIR_TOP_X - 0.15
    return [((west, SOUTH - half), (east, SOUTH - half)), ((west, NORTH + half), (east, NORTH + half)),
            ((west, SOUTH - half), (west, NORTH + half))]


def _fence(quads):
    """Grille en fer : lisses, poteaux, barreaux et ronds croisés, avec des barreaux manquants."""
    green, rust = flat_material("grille", (0.20, 0.42, 0.34)), flat_material("rouille", (0.45, 0.24, 0.14))
    low, high = STREET_Z + RIM_M + 0.14, STREET_Z + RAIL_M
    for line, (start, end) in enumerate(fence_lines()):
        a, b = Vector((*start, 0)), Vector((*end, 0))
        length = (b - a).length
        for z, thick in ((low, 0.05), (high, 0.08), ((low + high) / 2 + 0.16, 0.035)):
            quads.beam(a + UP * z, b + UP * z, thick, green)
        count = round(length / 1.4)
        for k in range(count + 1):
            at = a.lerp(b, k / count)
            quads.beam(at + UP * (STREET_Z + RIM_M), at + UP * (high + 0.10), 0.10, rust if k % 3 == 2 else green)
        bars = round(length / 0.2)
        for k in range(1, bars):
            if (k * 7 + line * 3) % 17 < 2:
                continue  # barreau arraché
            at = a.lerp(b, k / bars)
            quads.beam(at + UP * low, at + UP * high, 0.026, rust if (k * 5 + line) % 7 == 0 else green)


def _portal():
    """Deux mâts et le panneau « MÉTRO » au-dessus de la première marche, tourné vers la rue."""
    green, board = flat_material("grille", (0.20, 0.42, 0.34)), flat_material("panneau", (0.58, 0.16, 0.10))
    edge, lamp = flat_material("panneau_bord", (0.86, 0.80, 0.62)), flat_material("globe", (0.88, 0.84, 0.66))
    x, z = STAIR_TOP_X - 0.15, STREET_Z + 2.95
    parts = [box("panneau_bord", (0.16, 3.5, 0.98), edge, location=(x, STAIR_Y, z)),
             box("panneau", (0.22, 3.34, 0.82), board, location=(x, STAIR_Y, z)),
             lettering("MÉTRO", 0.72, (0.94, 0.90, 0.76), (x + 0.13, STAIR_Y, z - 0.03))]
    back = lettering("MÉTRO", 0.72, (0.94, 0.90, 0.76), (x - 0.13, STAIR_Y, z - 0.03))
    back.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    parts.append(back)
    for up in (-0.3, 0.3):  # les deux traverses qui portent le panneau d'un mât à l'autre
        parts.append(box("traverse", (0.08, 2 * STAIR_HALF + RIM_WIDTH, 0.08), green, location=(x, STAIR_Y, z + up)))
    for y in (SOUTH - RIM_WIDTH / 2, NORTH + RIM_WIDTH / 2):
        parts.append(box("mat", (0.14, 0.14, 3.7), green, location=(x, y, STREET_Z + 1.85)))
        parts.append(box("lanterne", (0.34, 0.34, 0.42), lamp, location=(x, y, STREET_Z + 3.88)))
        parts.append(box("lanterne_toit", (0.44, 0.44, 0.08), green, location=(x, y, STREET_Z + 4.12)))
    return parts


def _ivy(rng, count):
    """Lierre : en paquets sur la grille et le muret, il retombe dans la trémie et sur le panneau."""
    cards = []
    for start, end in fence_lines():
        a, b = Vector((*start, 0)), Vector((*end, 0))
        across = (b - a).normalized().cross(UP)
        for _ in range(int((b - a).length * 46)):
            t = rng.random()
            thick = 0.5 + 0.5 * math.sin(t * 11 + start[1] * 3 + start[0])
            if rng.random() > 0.15 + 0.85 * thick:
                continue
            way = rng.choice((-1, 1))
            out = across * way
            hanging = out.dot(_inward(start, end)) > 0
            drop = (0.4 if start[0] == end[0] else 1.7) * thick if hanging else 0.0  # rien devant les yeux sous le linteau
            z = STREET_Z + rng.uniform(-drop, RAIL_M + 0.1)
            base = a.lerp(b, t) + out * ((RIM_WIDTH / 2 if z < STREET_Z + RIM_M + 0.1 else 0.04) + rng.uniform(0.02, 0.06 if hanging else 0.14)) + UP * z
            cards.append(_leaf(base, out, rng, count, 0.35 + 0.5 * thick, spread=0.15 if hanging else 0.5))
    return cards + _portal_ivy(rng, count)


def _inward(start, end):
    middle = (Vector((*start, 0)) + Vector((*end, 0))) / 2
    return Vector(((OPEN_X + STAIR_TOP_X) / 2, STAIR_Y, 0)) - middle


def _portal_ivy(rng, count):
    cards = []
    for _ in range(150):
        side = rng.choice((-1, 1))
        y = STAIR_Y + side * (STAIR_HALF + 0.2 - abs(rng.gauss(0, 0.32)))
        z = STREET_Z + rng.uniform(0.9, 3.5)
        out = Vector((rng.choice((-1, 1)), 0, 0))
        cards.append(_leaf(Vector((STAIR_TOP_X - 0.15, y, z)) + out * rng.uniform(0.12, 0.24), out, rng, count, 0.6))
    return cards


def _leaf(base, out, rng, count, light, spread=0.5):
    aside = out.cross(UP) * rng.uniform(-0.6, 0.6)
    length = LEAF_M * rng.uniform(0.7, 1.3)
    tip = base + (aside - UP + out * rng.uniform(0.05, spread)).normalized() * length
    normal = (out + UP * 0.45 + aside * 0.4).normalized()
    return {"base": base, "tip": tip, "width": length * rng.uniform(0.38, 0.5), "normal": normal,
            "shade": shade_at(light + rng.uniform(-0.2, 0.2), count)}
