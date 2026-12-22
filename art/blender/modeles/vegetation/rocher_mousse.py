"""Rocher moussu : bloc de pierre à facettes en deux tons, mousse sur les faces tournées vers le
ciel, deux cailloux à demi enterrés au pied.

Hauteur ~1,4 m, largeur ~2,2 m.
"""
from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shading import cover_top, two_tone

STONE_LIGHT, STONE_DARK = (0.60, 0.59, 0.55), (0.40, 0.39, 0.37)


def build():
    moss = flat_material("mousse", (0.32, 0.42, 0.20))
    parts = []
    for i, (size, at, seed) in enumerate([((1.1, 0.9, 0.75), (0, 0, 0), 3),
                                          ((0.45, 0.35, 0.3), (1.15, 0.5, -0.1), 8),
                                          ((0.35, 0.3, 0.22), (-0.9, -0.75, -0.08), 9)]):
        stone = rock(f"rocher_{i}", size, flat_material("pierre"), count=34, jitter=0.25, seed=seed,
                     facets=0.05)
        stone.location = at
        two_tone(stone, STONE_LIGHT, STONE_DARK, "pierre", threshold=0.1, seed=seed)
        parts.append(cover_top(stone, moss, threshold=0.6, seed=seed, patchy=0.2))
    return parts
