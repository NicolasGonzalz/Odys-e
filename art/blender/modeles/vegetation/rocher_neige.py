"""Rocher enneigé : bloc de pierre froide en deux tons, neige sur les faces tournées vers le ciel.

Hauteur ~1,6 m, largeur ~2,4 m.
"""
from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shading import cover_top, two_tone


def build():
    stone = rock("rocher", (1.2, 1.0, 0.85), flat_material("pierre"), count=34, jitter=0.25,
                 seed=7, facets=0.05)
    two_tone(stone, (0.56, 0.58, 0.62), (0.36, 0.38, 0.42), "pierre_froide", threshold=0.1, seed=7)
    return [cover_top(stone, flat_material("neige", (0.92, 0.95, 0.98)), threshold=0.45, seed=7)]
