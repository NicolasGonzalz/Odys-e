"""Roseaux : une touffe serrée de longues feuilles et de tiges, des massettes brunes au bout des
plus hautes.

Hauteur ~2 m. Pas de contour : dessinés par milliers au bord de l'eau.
"""
import math

from mathutils import Vector

from lowpoly.leaves import leaves
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import shade_variants

OUTLINE = False
STEMS, LEAVES = 5, 14


def build():
    stem = flat_material("roseau", (0.46, 0.50, 0.27))
    head = flat_material("massette", (0.34, 0.21, 0.12))
    greens = shade_variants("feuille_roseau", (0.38, 0.46, 0.22), 0.16, 3)
    parts = []
    for i in range(STEMS):
        foot, lean = _spot(i * 2.4, 0.13), _spot(i * 2.4, 0.16)
        top = foot + lean + Vector((0, 0, 1.45 + (i % 3) * 0.24))
        parts.append(tube(f"tige_{i}", [foot, foot.lerp(top, 0.5) - lean * 0.15, top], [0.018, 0.016, 0.01], stem, sides=3))
        low, high = foot.lerp(top, 0.84), foot.lerp(top, 0.97)
        parts.append(tube(f"massette_{i}", [low, low.lerp(high, 0.2), low.lerp(high, 0.8), high],
                          [0.015, 0.042, 0.042, 0.015], head, sides=5))
    for shade in range(3):
        parts.append(leaves(f"feuilles_{shade}", [b for i in range(shade, LEAVES, 3) for b in _leaf(i)], greens[shade]))
    return parts


def _spot(angle, distance):
    return Vector((math.cos(angle) * distance, math.sin(angle) * distance, 0))


def _leaf(i):
    """Feuille en deux lames : elle monte droit, puis sa pointe s'incline vers l'extérieur."""
    angle, height = i * 2.4 + 0.7, 0.9 + 0.5 * ((i * 7) % 5) / 4
    foot = _spot(angle, 0.05 + 0.012 * i)
    bend = foot + _spot(angle, 0.12) + Vector((0, 0, height * 0.72))
    return [(foot, bend + Vector((0, 0, 0.06)), 0.035), (bend - Vector((0, 0, 0.12)), bend + _spot(angle, 0.28) + Vector((0, 0, height * 0.22)), 0.03)]
