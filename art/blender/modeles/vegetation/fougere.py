"""Fougère low-poly : frondes en lames plates arquées vers l'extérieur.

Hauteur ~0,8 m. Pas de contour : dessinée par milliers.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.organic import band

OUTLINE = False
FRONDS = 6


def build():
    leaf = flat_material("fougere", (0.25, 0.48, 0.18))
    fronds = []
    for i in range(FRONDS):
        angle = i * 2 * math.pi / FRONDS + 0.3
        dx, dy = math.cos(angle), math.sin(angle)
        points = [(0, 0, 0.05), (0.35 * dx, 0.35 * dy, 0.65), (0.8 * dx, 0.8 * dy, 0.55)]
        fronds.append(band(f"fronde_{i}", points, 0.22, 0.02, leaf))
    return fronds
