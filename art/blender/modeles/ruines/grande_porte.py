"""La Grande Porte : une porte ronde blindée de 13 m dans un massif de béton, ses verrous, ses bandes de danger, deux
projecteurs, la neige sur les rebords. La face regarde +x. 30 m de large, 25 m de haut.

Le disque est un modèle à part (grande_porte_disque) : il s'enfonce dans le sol quand la Grande Clé est posée. Derrière, un
passage de plain-pied avec le palier du bunker, au bout de trois marches.

Référence : art/concepts/ambiances/zone-4-site-des-portes-lieux.jpeg et zones-1-a-5-planche-a.jpeg.
"""
import importlib.util
import math
import random
from pathlib import Path

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads
from lowpoly.sign import lettering

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.45, 0.3)
WIDE, HIGH, THICK = 30.0, 21.0, 6.0
RADIUS, AXLE = 6.5, 7.2
FRONT = THICK / 2
SIDES = 24
DOOR_HALF, DOOR_TOP, SILL = 3.33, 5.7, 0.55     # le passage derrière le disque : à la largeur du palier (plan du bunker), sur un seuil
AXES = ((1, 0, 0), (0, 1, 0), UP)

STEPS_X = (-1.2, -3.0)
STAIRS = [((-1.8, -1.2), 0.37), ((-2.4, -1.8), 0.18)]


def build_disc():
    """Le disque seul, pour grande_porte_disque.py."""
    colors, quads = _colors(_wall()), Quads()
    _disc(quads, colors)
    _bolts(quads, colors)
    return [quads.build("disque"), lettering("P-07", 1.5, (0.86, 0.88, 0.90), (FRONT + 0.62, 0, AXLE - 3.9))]


def _wall():
    spec = importlib.util.spec_from_file_location("mur_enceinte", Path(__file__).with_name("mur_enceinte.py"))
    wall = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wall)
    return wall


def _colors(wall):
    return wall.palette() | {"door": flat_material("porte_acier", (0.38, 0.42, 0.47)), "door_dark": flat_material("porte_sombre", (0.24, 0.27, 0.32)),
               "yellow": flat_material("danger_jaune", (0.80, 0.56, 0.14)), "black": flat_material("danger_noir", (0.13, 0.13, 0.15)),
               "lamp": flat_material("projecteur", (0.80, 0.92, 1.0), emission=1.6), "red": flat_material("voyant_rouge", (1.0, 0.22, 0.12), emission=1.6)}


def build():
    wall = _wall()
    colors, quads = _colors(wall), Quads()
    _mass(quads, colors, wall, random.Random(3))
    _ring(quads, colors)
    _doorway(quads, colors)
    _apron(quads, colors)
    return [quads.build("porte"), lettering("ODYSSÉE", 1.7, (0.80, 0.83, 0.87), (FRONT + 0.14, 0, 16.6))]


def _mass(quads, colors, wall, rng):
    """Le massif, plein autour du disque, épaulé par deux tours."""
    side = WIDE / 2 - DOOR_HALF
    for way in (-1, 1):
        quads.box((-0.4, way * (DOOR_HALF + side / 2), HIGH / 2 - 0.5), AXES, (THICK - 0.8, side, HIGH + 1), colors["wall"][1])
    quads.box((-0.4, 0, (HIGH + DOOR_TOP) / 2), AXES, (THICK - 0.8, 2 * DOOR_HALF, HIGH - DOOR_TOP), colors["wall"][1])
    for side in (-1, 1):
        quads.box((0.5, side * (WIDE / 2 - 2.2), HIGH / 2 + 0.8), AXES, (THICK + 1.0, 4.4, HIGH + 3.6), colors["wall"][2])
        quads.box((0.5, side * (WIDE / 2 - 2.2), HIGH + 2.8), AXES, (THICK + 1.4, 4.8, 0.5), colors["snow"])
        quads.box((FRONT + 1.3, side * (WIDE / 2 - 2.2), 1.2), AXES, (1.8, 5.0, 3.6), colors["wall"][0])
        quads.box((FRONT + 1.3, side * (WIDE / 2 - 2.2), 3.1), AXES, (1.7, 4.9, 0.3), colors["snow"])
        quads.box((FRONT + 1.05, side * (WIDE / 2 - 2.2), 15.0), AXES, (0.5, 1.9, 1.3), colors["door_dark"])
        quads.box((FRONT + 1.33, side * (WIDE / 2 - 2.2), 15.0), AXES, (0.1, 1.5, 0.9), colors["lamp"])
        wall.rust_run(quads, colors, FRONT + 1.02, side * (WIDE / 2 - 2.2) + 0.7, HIGH + 2.5, 1.5, 6.0, rng)
        wall.rust_run(quads, colors, FRONT + 1.02, side * (WIDE / 2 - 2.2) - 1.0, 12.5, 1.1, 4.5, rng)
        wall.rust_run(quads, colors, FRONT - 0.78, side * 8.6, HIGH - 0.3, 1.3, 5.0, rng)
    quads.box((FRONT - 0.35, 0, 16.6), AXES, (0.95, 9.6, 2.3), colors["door_dark"])  # le bandeau qui porte « ODYSSÉE »
    quads.box((0, 0, HIGH + 0.2), AXES, (THICK + 0.6, WIDE - 8.8, 0.9), colors["wall"][0])
    quads.box((0, 0, HIGH + 0.8), AXES, (THICK + 0.3, WIDE - 8.8, 0.35), colors["snow"])


def _at(angle, radius, x):
    return Vector((x, math.cos(angle) * radius, AXLE + math.sin(angle) * radius))


def _band(quads, x, inner, outer, k, material):
    a, b = 2 * math.pi * k / SIDES, 2 * math.pi * (k + 1) / SIDES
    quads.face([_at(a, inner, x), _at(a, outer, x), _at(b, outer, x), _at(b, inner, x)], Vector((1, 0, 0)), material)


def _rim(quads, back, front, radius, k, material):
    a, b = 2 * math.pi * k / SIDES, 2 * math.pi * (k + 1) / SIDES
    out = _at((a + b) / 2, 1, 0) - Vector((0, 0, AXLE))
    quads.face([_at(a, radius, back), _at(b, radius, back), _at(b, radius, front), _at(a, radius, front)], out, material)


def _ring(quads, colors):
    """Le cadre rond, en relief, à bandes jaunes et noires."""
    for k in range(SIDES):
        _band(quads, FRONT + 0.75, RADIUS + 0.15, RADIUS + 1.25, k, colors["yellow" if k % 2 else "black"])
        _rim(quads, FRONT - 0.9, FRONT + 0.75, RADIUS + 1.25, k, colors["door_dark"])


def _disc(quads, colors):
    """La porte : trois plateaux en gradins et le volant."""
    for radius, x, name in ((RADIUS, FRONT + 0.30, "door_dark"), (5.4, FRONT + 0.55, "door"), (2.0, FRONT + 1.0, "door_dark"), (1.1, FRONT + 1.5, "steel")):
        for k in range(SIDES):
            _band(quads, x, 0, radius, k, colors[name])
            _rim(quads, FRONT - 0.5, x, radius, k, colors[name])
    for k in range(6):
        angle = math.pi * k / 3
        quads.beam(_at(angle, 0.8, FRONT + 1.35), _at(angle, 3.1, FRONT + 1.35), 0.32, colors["steel"])
    for angle, h in ((0.6, 1.6), (2.4, 1.2), (3.6, 1.8), (5.4, 1.4)):
        at = _at(angle, 4.0, FRONT + 0.57)
        quads.box(at, AXES, (0.03, 0.9, h), colors["rust"])


def _doorway(quads, colors):
    """Ce que le disque cache : le logement rond, le passage encadré d'acier, son seuil et ses marches."""
    for k in range(SIDES):
        a = 2 * math.pi * (k + 0.5) / SIDES
        if AXLE + math.sin(a) * RADIUS > DOOR_TOP + 0.8:
            quads.box(_at(a, 5.7, FRONT - 0.72), AXES, (0.16, 0.7, 0.7), colors["door_dark"])
    front = FRONT - 0.72
    for way in (-1, 1):
        quads.box((front, way * (DOOR_HALF + 0.28), DOOR_TOP / 2), AXES, (0.5, 0.56, DOOR_TOP), colors["door"])
        quads.box((-0.4, way * (DOOR_HALF - 0.02), 1.6), AXES, (THICK - 1.0, 0.08, 0.35), colors["yellow"])
    quads.box((front, 0, DOOR_TOP + 0.3), AXES, (0.52, 2 * DOOR_HALF + 1.12, 0.6), colors["yellow"])
    for k in range(6):
        quads.box((front, (k - 2.5) * 1.3, DOOR_TOP + 0.3), AXES, (0.56, 0.6, 0.6), colors["black"])
    for (x0, x1), top in [((STEPS_X[0], 3.8), SILL), *STAIRS]:
        quads.box(((x0 + x1) / 2, 0, top - 0.5), AXES, (x1 - x0, 2 * DOOR_HALF, 1.0), colors["wall"][0])


def _bolts(quads, colors):
    """Huit pênes gros comme des poutres, et leurs voyants."""
    for k in range(8):
        angle = math.pi * (k + 0.5) / 4
        out = (_at(angle, 1, 0) - Vector((0, 0, AXLE))).normalized()
        across = Vector((1, 0, 0)).cross(out)
        quads.box(_at(angle, 5.9, FRONT + 0.75), (Vector((1, 0, 0)), across, out), (0.7, 1.1, 2.6), colors["door"])
        quads.box(_at(angle, 5.1, FRONT + 1.12), (Vector((1, 0, 0)), across, out), (0.1, 0.35, 0.35), colors["red"])


def _apron(quads, colors):
    """Le seuil, à demi enseveli."""
    quads.box((FRONT + 2.2, 0, -0.3), AXES, (5.0, 13.0, 0.9), colors["wall"][0])
    for a, b, h in ((-7.5, -3.5, 0.95), (-3.5, 0.5, 0.56), (0.5, 3.5, 0.56), (3.5, 7.5, 1.2)):
        quads.face([(FRONT + 5.5, a, -0.3), (FRONT + 5.5, b, -0.3), (FRONT + 0.6, b, h), (FRONT + 0.6, a, h)], Vector((0.4, 0, 1)).normalized(), colors["snow"])
