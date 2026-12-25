"""Le quai d'embarquement et le grand escalier qui descend de la Grande Porte : la file d'attente abandonnée, le wagon."""
import math
import random

from mathutils import Vector

from ..quads import UP, Quads
from ..snowy import drift, icicles
from .colors import palette
from .growth import ivy
from .plan import plan
from .props import barrel, bench, crate, papers, pipe, sign, suitcase
from .shell import AXES, deck, fixture, hazard, rail, room, wall
from .side import Side, rust_patch, side_of
from .wagon import wagon


def quay_parts():
    rng, quads, colors = random.Random(7), Quads(), palette()
    quads.box((0, 0, -plan.FOOT + 0.1), AXES, (22, 30, 0.2), colors["dark"])        # le pied du modèle
    room(quads, colors, plan.QUAY, rng, 0.55, beams="y")
    letters = wagon(quads, colors, plan.TRACK_X)
    _queue(quads, colors, rng)
    _shaft(quads, colors, rng)
    _porch(quads, colors, rng)
    _housing(quads, colors)
    _frost(quads, colors, rng)
    return [*letters, *_signs(quads, colors), quads.build("quai"), *_pipes(colors), *_barrels(colors), _greenery(rng)]


def _signs(quads, colors):
    west, north = side_of(plan.QUAY, "ouest"), side_of(plan.QUAY, "nord")
    board = [sign(quads, colors, west, 0.0, 5.0, "QUAI A", 0.9, 5.2, 0), sign(quads, colors, north, 3.0, 4.0, "DÉPARTS", 0.7, 6.4, -90)]
    for k, line in enumerate(("PORTE 07   COMPLET", "PORTE 08   COMPLET", "PORTE 09   ANNULÉ")):
        board.append(sign(quads, colors, north, 3.0, 3.1 - 0.56 * k, line, 0.36, 6.4, -90))
    return board


def _queue(quads, colors, rng):
    """Des barrières en chicane, des valises laissées dans la file, des papiers partout."""
    for x, y in plan.QUEUE:
        _barrier(quads, colors, x, y)
    for x, y in plan.BENCHES:
        bench(quads, colors, x, y)
    tones = ("leather", "cloth_red", "blue", "cloth", "wood_dark")
    for k in range(26):
        x, y = (rng.uniform(-4.8, 6.4), rng.uniform(-8, 8)) if k < 16 else (rng.uniform(2, 11), rng.choice((-1, 1)) * rng.uniform(9, 17))
        suitcase(quads, colors, x, y, rng.uniform(0, math.pi), tones[k % 5], fallen=rng.random() < 0.4)
    for x, y in ((-3, -9), (2, 4), (8, -12), (6, 10)):
        papers(quads, colors, x, y, 0, 12, 1.4, rng)
    crate(quads, colors, 9.6, -15.6, 1.7, 1.4)
    crate(quads, colors, 7.7, -16.6, 1.2, 1.0)


def _barrier(quads, colors, x, y):
    """La barrière de foule rouillée de la planche du Lac gelé."""
    quads.beam((x - 1.4, y, 1.05), (x + 1.4, y, 1.05), 0.07, colors["rust"])
    quads.beam((x - 1.4, y, 0.25), (x + 1.4, y, 0.25), 0.05, colors["rust"])
    for k in range(9):
        quads.beam((x - 1.4 + 0.35 * k, y, 0.02 if k in (0, 8) else 0.25), (x - 1.4 + 0.35 * k, y, 1.05), 0.07 if k in (0, 8) else 0.04, colors["steel"])
    for way in (-1.4, 1.4):
        quads.box((x + way, y, 0.03), AXES, (0.08, 0.7, 0.06), colors["rust"])


# --- L'escalier ---------------------------------------------------------------------------------------

def _shaft(quads, colors, rng):
    """64 marches de béton, une rampe au milieu et une sur chaque mur, des arcs d'acier tous les quatre mètres."""
    half, slope = plan.SHAFT_W / 2, plan.STEP / plan.SHAFT_RUN
    for k in range(plan.SHAFT_STEPS):
        x, top = plan.SHAFT_X[0] + plan.SHAFT_RUN * k, plan.STEP * (k + 1)
        quads.face([(x, -half, top - plan.STEP), (x, half, top - plan.STEP), (x, half, top), (x, -half, top)], Vector((-1, 0, 0)), colors["dark"])
        quads.face([(x, -half, top), (x + plan.SHAFT_RUN, -half, top), (x + plan.SHAFT_RUN, half, top), (x, half, top)], UP, colors["floor"])
        quads.box((x + 0.05, 0, top), AXES, (0.1, 2 * half, 0.02), colors["yellow" if k % 8 == 7 else "worn"])
    for way in (-1, 1):
        _shaft_wall(quads, colors, way, half, slope, rng)
        rail(quads, colors, (plan.SHAFT_X[0] + 0.5, way * (half - 0.35), plan.STEP), (plan.SHAFT_X[1], way * (half - 0.35), plan.SHAFT_STEPS * plan.STEP))
    a, b = plan.SHAFT_X
    high = plan.SHAFT_H + 1.5
    rise = (b - a) * slope
    quads.face([(a, -half, high), (b, -half, high + rise), (b, half, high + rise), (a, half, high)], Vector((slope, 0, -1)).normalized(), colors["ceiling"])
    quads.face([(a, -half, plan.SHAFT_H), (a, half, plan.SHAFT_H), (a, half, high), (a, -half, high)], Vector((1, 0, 0)), colors["dark"])
    for k in range(8):
        x = a + 4 * k + 0.3
        z = (x - a) * slope
        for way in (-1, 1):
            quads.beam((x, way * (half - 0.16), z), (x, way * (half - 0.16), z + high), 0.3, colors["steel"])
        quads.beam((x, -half, z + high - 0.1), (x, half, z + high - 0.1), 0.32, colors["steel"])
    for lamp in plan.SHAFT_LAMPS[:2]:
        fixture(quads, colors, lamp, (lamp[0] - a) * slope + high)


def _shaft_wall(quads, colors, way, half, slope, rng):
    side = Side("x", way * half, -way)
    normal, high = side.normal, plan.SHAFT_H + 1.5
    a = plan.SHAFT_X[0]
    for k in range(8):
        for out, inset, tone in ((0.0, 0.0, colors["dark"]), (0.09, 0.06, colors["wall"][rng.choice((0, 0, 1, 2))])):
            x0, x1 = a + 4 * k + inset, a + 4 * k + 4 - inset
            z0, z1 = (x0 - a) * slope, (x1 - a) * slope
            quads.face([side.point(x0, z0 - 0.3, out), side.point(x1, z1 - 0.3, out), side.point(x1, z1 + high, out), side.point(x0, z0 + high, out)], normal, tone)
        if k % 2 == (way > 0):
            rust_patch(quads, colors, side, a + 4 * k + 2, 2 * k + high - 0.2, rng.uniform(0.9, 1.8), rng.uniform(1.5, 3.5), 0.11, rng)
    quads.face([side.point(a, 0.9, 0.12), side.point(a + 32, 16.9, 0.12), side.point(a + 32, 17.2, 0.12), side.point(a, 1.2, 0.12)], normal, colors["yellow"])


def _porch(quads, colors, rng):
    """Le palier derrière la Grande Porte : la neige entrée sous le battant."""
    (a, b), half, low = plan.PORCH_X, plan.SHAFT_W / 2, plan.SHAFT_STEPS * plan.STEP
    high = low + plan.SHAFT_H + 1.5
    quads.face([(a, -half, low), (b, -half, low), (b, half, low), (a, half, low)], UP, colors["floor"])
    quads.face([(a, -half, high), (b, -half, high), (b, half, high), (a, half, high)], -UP, colors["ceiling"])
    for way in (-1, 1):
        side = Side("x", way * half, -way)
        wall(quads, colors, side, (a, b), (low, high), rng, 0.8)
        hazard(quads, colors, side, (a + 0.3, b - 0.3), (low + 1.1, low + 1.5))
    fixture(quads, colors, plan.SHAFT_LAMPS[2], high)


def _housing(quads, colors):
    """Ce que l'escalier montre dehors, derrière le massif : une casemate de béton au toit en pente, enneigée."""
    a, b, half, top = 24.0, plan.PORCH_X[1], plan.SHAFT_W / 2 + plan.WALL, plan.PORCH_X[0]
    def roof(x):
        return min(plan.SHAFT_H + 2.1 + (min(x, top) - plan.SHAFT_X[0]) * 0.5, 24.7)
    for x0, x1 in ((a, top), (top, b)):
        for way in (-1, 1):
            quads.face([(x0, way * half, 10), (x1, way * half, 10), (x1, way * half, roof(x1)), (x0, way * half, roof(x0))], Vector((0, way, 0)), colors["wall"][1])
        for lift, tone, over in ((0.0, "chip", 0.25), (0.35, "snow", 0.15)):
            normal = Vector((-(roof(x1) - roof(x0)), 0, x1 - x0)).normalized()
            wide = half + over
            quads.face([(x0, -wide, roof(x0) + lift), (x1, -wide, roof(x1) + lift), (x1, wide, roof(x1) + lift), (x0, wide, roof(x0) + lift)], normal, colors[tone])
            for way in (-1, 1):
                quads.face([(x0, way * wide, roof(x0) + lift - 0.35), (x1, way * wide, roof(x1) + lift - 0.35), (x1, way * wide, roof(x1) + lift), (x0, way * wide, roof(x0) + lift)], Vector((0, way, 0)), colors[tone])
    for x, y, long, wide, z in plan.APRONS:
        quads.box((x, y, z - 0.6), AXES, (long, wide, 1.2), colors["snow"])


def _frost(quads, colors, rng):
    """La neige descendue par l'escalier et les stalactites du plafond."""
    half, low = plan.SHAFT_W / 2, plan.SHAFT_STEPS * plan.STEP
    for x, y, wide in ((48.6, -1.6, 2.6), (48.2, 2.2, 2.2), (45.4, 3.0, 1.4)):
        drift(quads, (x, y, low - 0.05), (wide, wide * 1.1, 0.4), rng)
    for x in (45.5, 48.5):
        icicles(quads, (x, -half + 0.3, low + plan.SHAFT_H + 1.5), (x, half - 0.3, low + plan.SHAFT_H + 1.5), 14, 1.2, rng)
    for k in (3, 5, 7):
        x = plan.SHAFT_X[0] + 4 * k + 0.3
        z = (x - plan.SHAFT_X[0]) * 0.5 + plan.SHAFT_H + 1.3
        icicles(quads, (x, -half + 0.3, z), (x, half - 0.3, z), 10, 0.5 + 0.1 * k, rng)


def _pipes(colors):
    y0, y1 = plan.QUAY.y
    parts = [pipe("tuyau_quai", [(11.3, y0, 6.0), (11.3, y1, 6.0)], 0.26, colors["iron"]), pipe("tuyau_quai_b", [(10.6, y0, 6.3), (10.6, y1, 6.3)], 0.14, colors["rust"], 6)]
    parts.append(pipe("tuyau_voie", [(-11.5, y0, 6.1), (-11.5, y1, 6.1)], 0.32, colors["rust_dark"]))
    return parts


def _barrels(colors):
    return [part for k, (x, y) in enumerate(((10.9, 16.6), (10.0, 17.1), (11.2, 15.6))) for part in barrel(k, x, y, colors, k == 1)]


def _greenery(rng):
    low = plan.SHAFT_STEPS * plan.STEP
    return ivy("lierre_quai", [((47, -3.9, low + 7.6), (0, 1, 0), 0.9, 3.4, 130), ((40, 3.9, 20.5), (0, -1, 0), 0.8, 3.0, 100), ((11.9, 9, 6.8), (-1, 0, 0), 0.8, 2.2, 80)], rng)
