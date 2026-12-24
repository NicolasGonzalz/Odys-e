"""La nature reprend l'entrée : lierre qui coule de la coque et des murs, touffes d'herbe dans les joints et
sur la coque, buissons aux épaules."""
import math

from mathutils import Vector, noise

from ..foliage import clump, leaf_cards, shade_at, shades
from ..quads import UP
from . import DOOR_HALF, DOOR_Z, FRONT_X, HOOD_BACK_X, HOOD_HALF, WING_M, hood_height, wing_point, wing_top
from .forecourt import END_X, START_X, half_width

IVY_M = 0.27


def greenery(rng):
    greens = shades("lierre", (0.12, 0.26, 0.10), (0.44, 0.60, 0.22))
    grass = shades("herbe", (0.24, 0.38, 0.12), (0.56, 0.66, 0.26))
    cards = _facade_ivy(rng, len(greens)) + _wing_ivy(rng, len(greens))
    blades = _hood_grass(rng, len(grass)) + _joint_grass(rng, len(grass))
    parts = [leaf_cards("lierre", cards, greens), leaf_cards("touffes", blades, grass)]
    for i, (x, y, z, size) in enumerate(((-10.6, 6.7, 6.6, 1.0), (-11.2, -6.6, 6.7, 1.25), (-10.9, 3.4, 8.5, 0.6))):
        parts += clump(f"buisson_{i}", (x, y, z), (size, size, size * 0.7), greens, rng, leaf=0.42, density=7.0, height_light=0.7)
    for i, (side, along, size) in enumerate(((-1, 1.6, 0.55), (-1, 3.4, 0.75), (-1, 5.2, 0.6), (1, 1.4, 0.5), (1, 3.2, 0.7), (1, 5.4, 0.8), (1, 7.6, 0.6))):
        x, y = wing_point(side, along, -1.15)  # au pied des murs, sur les pointes du relief
        parts += clump(f"pied_{i}", (x, y, 0.35 + size * 0.45), (size, size, size * 0.8), greens, rng, leaf=0.34, density=7.0, height_light=0.7)
    return parts


def _facade_ivy(rng, count):
    """Des rideaux inégaux qui tombent du bord de la coque ; le passage et le marquage restent libres."""
    cards = []
    for _ in range(4200):
        y = rng.uniform(-HOOD_HALF + 0.2, HOOD_HALF - 0.2)
        top = hood_height(y) - 0.05
        length = top * max(0.05, 0.10 + 0.95 * noise.noise(Vector((y * 0.75, 3.1, 0))) + 0.42 * (abs(y) / HOOD_HALF) ** 2)
        z = top - length * rng.random() ** 1.3
        if z < 0.2 or (abs(y) < DOOR_HALF + 0.6 and z < DOOR_Z + 1.0) or (abs(y) < 3.1 and z < 6.8):
            continue
        cards.append(_hanging(Vector((FRONT_X + rng.uniform(0.03, 0.16), y, z)), Vector((1, 0, 0)), rng, count, 0.35 + 0.5 * z / top))
    return cards


def _wing_ivy(rng, count):
    cards = []
    for side in (-1, 1):
        for _ in range(2600):
            along = rng.uniform(0.3, WING_M - 0.5)
            top = wing_top(along)
            thick = noise.noise(Vector((along * 0.42, side * 5.0, 1.7))) + 0.25
            drop = top * rng.random() ** 1.5 * max(0.0, thick) * 1.5
            if thick < 0.05 or drop > top - 0.3:
                continue
            face = -0.66 - rng.uniform(0.02, 0.12) - 0.10 * drop / top
            at = Vector((*wing_point(side, along, face), top - drop))
            out = (Vector((*wing_point(side, along, -1.0), 0)) - Vector((*wing_point(side, along, 0.0), 0))).normalized()
            cards.append(_hanging(at, out, rng, count, 0.75 - 0.4 * drop / top))
    return cards


def _hanging(base, out, rng, count, light):
    aside = out.cross(UP) * rng.uniform(-0.6, 0.6)
    length = IVY_M * rng.uniform(0.7, 1.35)
    tip = base + (aside - UP + out * rng.uniform(0.05, 0.45)).normalized() * length
    return {"base": base, "tip": tip, "width": length * rng.uniform(0.38, 0.5), "normal": (out + UP * 0.45 + aside * 0.4).normalized(),
            "shade": shade_at(light + rng.uniform(-0.2, 0.2), count)}


def _tuft(at, rng, count, tall):
    """Une touffe de sept brins."""
    cards = []
    for _ in range(7):
        angle = rng.uniform(0, 2 * math.pi)
        lean = Vector((math.cos(angle), math.sin(angle), 0))
        height = tall * rng.uniform(0.6, 1.2)
        cards.append({"base": at + lean * 0.04, "tip": at + lean * height * rng.uniform(0.2, 0.6) + UP * height, "width": height * 0.09,
                      "normal": (UP + lean * 0.3).normalized(), "shade": shade_at(rng.uniform(0.35, 0.95), count)})
    return cards


def _hood_grass(rng, count):
    cards = []
    for _ in range(420):
        x, y = rng.uniform(HOOD_BACK_X, FRONT_X - 0.35), rng.uniform(-HOOD_HALF + 0.8, HOOD_HALF - 0.8)
        back = (FRONT_X - x) / (FRONT_X - HOOD_BACK_X)
        if noise.noise(Vector((x * 0.6, y * 0.6, 9))) + 0.5 * back < rng.uniform(-0.05, 0.35):
            continue
        cards += _tuft(Vector((x, y, hood_height(y) - 0.6 * back - 0.03)), rng, count, 0.42)
    return cards


def _joint_grass(rng, count):
    """L'herbe pousse entre les dalles, surtout loin de la porte et sur les bords."""
    cards = []
    for _ in range(330):
        x = rng.uniform(START_X + 1.5, END_X)
        y = rng.uniform(-1, 1) * half_width(x)
        if abs(y) < 1.6 and rng.random() < 0.75:
            continue  # le passage de ceux qui sont sortis
        cards += _tuft(Vector((x, y, 0.20)), rng, count, rng.uniform(0.25, 0.5))
    return cards
