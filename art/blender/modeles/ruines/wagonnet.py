"""Wagonnet de mine renversé : cuve de tôle ouverte, essieux et roues à l'air, sa charge de glace répandue. 2,4 m de long."""
import math

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shading import blotches
from lowpoly.shapes import box, cylinder

CENTERED = False
TILT_DEG = -62                       # couché sur le flanc, l'ouverture vers +y
LONG, WIDE, DEEP, SHEET = 2.0, 1.15, 0.95, 0.07
MIDDLE = Vector((0, 0, 0.91))
UP = Vector((0, math.sin(math.radians(-TILT_DEG)), math.cos(math.radians(TILT_DEG))))
ACROSS = Vector((0, UP.z, -UP.y))


def build():
    steel, dark = flat_material("tole_wagonnet", (0.42, 0.36, 0.34)), flat_material("tole_sombre", (0.24, 0.24, 0.28))
    rust, ice = flat_material("rouille", (0.55, 0.30, 0.18)), flat_material("glace", (0.52, 0.76, 0.92), emission=0.15)
    parts = [*_tub(steel, rust), *_wheels(dark, rust)]
    for k, (x, y, s) in enumerate(((-0.5, 1.2, 0.34), (0.2, 1.4, 0.42), (0.8, 1.05, 0.28), (0.0, 1.95, 0.24), (-0.9, 1.7, 0.2), (0.3, 0.75, 0.36), (-0.3, 0.65, 0.3))):
        parts.append(_chunk(k, x, y, s, ice))
    return parts


def _at(x, across, up):
    return MIDDLE + Vector((x, 0, 0)) + ACROSS * across + UP * up


def _panel(name, size, at, material):
    return box(name, size, material, location=at, rotation_deg=(TILT_DEG, 0, 0))


def _tub(steel, rust):
    """Le fond, quatre parois et un rebord : on voit dedans."""
    parts = [_panel("fond", (LONG, WIDE, SHEET), _at(0, 0, -DEEP / 2), steel)]
    for side in (-1, 1):
        parts.append(blotches(_panel(f"flanc_{side}", (LONG, SHEET, DEEP), _at(0, side * (WIDE - SHEET) / 2, 0), steel), rust, 2, 0.4, seed=2 + side))
        parts.append(_panel(f"bout_{side}", (SHEET, WIDE - 0.02, DEEP), _at(side * (LONG - SHEET) / 2, 0, 0), steel))
        parts.append(_panel(f"rebord_{side}", (LONG + 0.1, 0.13, 0.09), _at(0, side * WIDE / 2, DEEP / 2), rust))
        parts.append(_panel(f"rebord_bout_{side}", (0.13, WIDE + 0.1, 0.09), _at(side * LONG / 2, 0, DEEP / 2), rust))
    return parts


def _wheels(dark, rust):
    parts = [_panel("chassis", (1.7, 0.5, 0.14), _at(0, 0, -DEEP / 2 - 0.1), rust)]
    for x in (-0.6, 0.6):
        parts.append(_panel(f"essieu_{x}", (0.10, 1.0, 0.10), _at(x, 0, -DEEP / 2 - 0.2), dark))
        for side in (-1, 1):
            parts.append(cylinder(f"roue_{x}_{side}", 0.24, 0.12, dark, vertices=10, location=_at(x, side * 0.44, -DEEP / 2 - 0.2), rotation_deg=(TILT_DEG + 90, 0, 0)))
    return parts


def _chunk(k, x, y, size, ice):
    chunk = rock(f"glace_{k}", (size, size * 0.8, size * 0.8), ice, count=14, seed=k)
    chunk.location = (x, y, size * 0.45)
    return chunk
