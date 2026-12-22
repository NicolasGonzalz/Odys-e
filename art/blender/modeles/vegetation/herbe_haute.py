"""Touffe d'herbe haute : lames triangulaires inclinées en éventail.

Hauteur ~1 m. Pas de contour : dessinée par milliers.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.shapes import cone

OUTLINE = False
BLADES = 7


def build():
    grass = flat_material("herbe", (0.47, 0.64, 0.24))
    blades = []
    for i in range(BLADES):
        angle = i * 2 * math.pi / BLADES
        lean = 12 + (i * 7) % 14
        height = 0.7 + ((i * 5) % 4) * 0.12
        x, y = 0.12 * math.cos(angle), 0.12 * math.sin(angle)
        blades.append(cone(f"lame_{i}", 0.07, height, grass, vertices=3,
                           location=(x, y, height / 2),
                           rotation_deg=(lean * math.sin(angle), -lean * math.cos(angle), i * 40)))
    return blades
