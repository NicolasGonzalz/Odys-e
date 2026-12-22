"""Roseaux : tiges hautes et droites, quelques massettes brunes au sommet.

Hauteur ~2 m. Pas de contour : dessinés par milliers au bord de l'eau.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.shapes import cylinder

OUTLINE = False
STEMS = 6


def build():
    stem = flat_material("roseau", (0.52, 0.60, 0.30))
    head = flat_material("massette", (0.36, 0.22, 0.12))
    parts = []
    for i in range(STEMS):
        angle = i * 2.4
        x, y = 0.18 * math.cos(angle), 0.18 * math.sin(angle)
        height = 1.5 + (i % 3) * 0.25
        tilt = (6 * math.sin(angle), -6 * math.cos(angle), 0)
        parts.append(cylinder(f"tige_{i}", 0.025, height, stem, vertices=3,
                              location=(x, y, height / 2), rotation_deg=tilt))
        if i % 2 == 0:
            parts.append(cylinder(f"massette_{i}", 0.05, 0.25, head, vertices=5,
                                  location=(x * 1.1, y * 1.1, height - 0.1), rotation_deg=tilt))
    return parts
