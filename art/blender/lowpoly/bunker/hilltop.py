"""Sur la butte : l'antenne en treillis (feu rouge, repère de loin) et deux bouches d'aération."""
import math

from mathutils import Vector

from ..materials import flat_material
from ..shapes import box, cylinder
from . import ORIGIN_M

GROUND_Z = 7.5
MAST = (-4.0 - ORIGIN_M, -3.0)
VENTS = ((3.0 - ORIGIN_M, 4.0), (14.0 - ORIGIN_M, -2.5))
MAST_M = 11.5


def hilltop(quads):
    _mast(quads)
    return _beacon() + [part for x, y in VENTS for part in _vent(x, y)]


def _mast(quads):
    """Trois montants qui se rapprochent, croisillons, deux traverses d'antennes."""
    steel, rust = flat_material("antenne", (0.40, 0.42, 0.42)), flat_material("rouille", (0.45, 0.24, 0.14))
    foot = Vector((*MAST, GROUND_Z - 0.6))
    leg = lambda k, z: foot + Vector((math.cos(k * 2.094) * _spread(z), math.sin(k * 2.094) * _spread(z), z))  # noqa: E731
    heights = [i * MAST_M / 9 for i in range(10)]
    for k in range(3):
        quads.beam(leg(k, 0), leg(k, MAST_M), 0.07, steel)
        for i, (low, high) in enumerate(zip(heights, heights[1:])):
            quads.beam(leg(k, low), leg(k + 1, high), 0.035, rust if (i + k) % 4 == 0 else steel)
            quads.beam(leg(k, high), leg(k + 1, high), 0.035, steel)
    for z, reach in ((8.6, 1.3), (10.4, 0.8)):
        middle = foot + Vector((0, 0, z))
        quads.beam(middle - Vector((0, reach, 0)), middle + Vector((0, reach, 0)), 0.06, steel)
        for k in range(-3, 4):
            at = middle + Vector((0, reach * k / 3, 0))
            quads.beam(at - Vector((0, 0, 0.35)), at + Vector((0, 0, 0.35)), 0.03, steel)


def _spread(z):
    return 0.45 - 0.36 * z / MAST_M


def _beacon():
    red = flat_material("feu_rouge", (0.95, 0.16, 0.08), emission=3.0)
    return [cylinder("feu", 0.13, 0.32, red, vertices=10, location=(*MAST, GROUND_Z - 0.6 + MAST_M + 0.2))]


def _vent(x, y):
    """Cheminée de béton, grille et chapeau de tôle."""
    concrete, metal = flat_material("beton", (0.58, 0.56, 0.51)), flat_material("tole", (0.36, 0.33, 0.29))
    dark = flat_material("fissure", (0.20, 0.20, 0.18))
    return [cylinder("aeration", 0.66, 1.9, concrete, vertices=20, location=(x, y, GROUND_Z + 0.55), radius_top=0.58),
            cylinder("aeration_grille", 0.46, 0.34, dark, vertices=20, location=(x, y, GROUND_Z + 1.66)),
            cylinder("aeration_chapeau", 0.92, 0.34, metal, vertices=20, location=(x, y, GROUND_Z + 1.98), radius_top=0.20),
            *[box("aeration_patte", (0.07, 0.07, 0.40), metal, location=(x + 0.52 * math.cos(a), y + 0.52 * math.sin(a), GROUND_Z + 1.66))
              for a in (0.4, 2.5, 4.6)]]
