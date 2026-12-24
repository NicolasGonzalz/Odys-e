"""Gros rochers : trois blocs de pierre appuyés les uns sur les autres, mousse sur le dessus,
éboulis au pied. Un repère qu'on voit de loin dans la plaine.

Hauteur ~2,9 m, largeur ~5 m.
"""
from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shading import cover_top, two_tone

STONE_LIGHT, STONE_DARK = (0.62, 0.60, 0.55), (0.40, 0.39, 0.37)
BLOCKS = [  # (demi-axes, position, inclinaison, graine)
    ((1.45, 1.15, 1.75), (0.0, 0.0, 0.75), 0.10, 12),
    ((1.25, 1.05, 1.05), (1.65, 0.45, 0.35), -0.22, 21),
    ((1.05, 0.90, 0.80), (-1.45, -0.55, 0.22), 0.25, 33),
    ((0.42, 0.36, 0.30), (0.6, -1.45, 0.05), 0.0, 41),
    ((0.34, 0.28, 0.22), (2.2, -0.95, 0.02), 0.0, 42),
    ((0.30, 0.30, 0.20), (-1.0, 1.05, 0.02), 0.0, 43),
]


def build():
    moss = flat_material("mousse", (0.34, 0.44, 0.20))
    parts = []
    for i, (size, at, lean, seed) in enumerate(BLOCKS):
        stone = rock(f"bloc_{i}", size, flat_material("pierre"), count=40, jitter=0.20, seed=seed, facets=0.05)
        stone.location, stone.rotation_euler = at, (0, lean, seed)
        two_tone(stone, STONE_LIGHT, STONE_DARK, "pierre", threshold=0.1, seed=seed)
        parts.append(cover_top(stone, moss, threshold=0.72, seed=seed, patchy=0.25))
    return parts
