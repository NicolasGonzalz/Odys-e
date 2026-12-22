"""Massif de fleurs : tiges fines et corolles colorées (jaune, blanc, violet).

Hauteur ~0,5 m. Pas de contour : dessiné par milliers.
"""
from lowpoly.materials import flat_material
from lowpoly.shapes import blob, cylinder

OUTLINE = False
FLOWERS = [  # (position, hauteur, couleur)
    ((0.0, 0.0), 0.5, (0.95, 0.80, 0.20)),
    ((0.25, 0.12), 0.4, (0.95, 0.95, 0.90)),
    ((-0.2, 0.18), 0.45, (0.62, 0.40, 0.85)),
    ((0.08, -0.25), 0.35, (0.95, 0.80, 0.20)),
    ((-0.22, -0.15), 0.38, (0.95, 0.95, 0.90)),
]


def build():
    stem = flat_material("tige", (0.30, 0.50, 0.18))
    parts = []
    for i, ((x, y), height, color) in enumerate(FLOWERS):
        parts.append(cylinder(f"tige_{i}", 0.015, height, stem, vertices=3,
                              location=(x, y, height / 2)))
        parts.append(blob(f"fleur_{i}", 0.06, flat_material(f"fleur_{i}", color),
                          subdivisions=1, scale=(1, 1, 0.5), location=(x, y, height)))
    return parts
