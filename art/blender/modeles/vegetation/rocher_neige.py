"""Rocher enneigé : bloc de pierre froide, neige sur le dessus.

Hauteur ~1,6 m, largeur ~2,4 m.
"""
from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shapes import blob


def build():
    stone = rock("rocher", (1.2, 1.0, 0.85), flat_material("pierre_froide", (0.48, 0.50, 0.54)),
                 seed=7, facets=0.08)
    snow = blob("neige", 0.55, flat_material("neige", (0.92, 0.95, 0.98)), scale=(1.2, 1.0, 0.28),
                location=(0.0, 0.1, 0.8))
    return [stone, snow]
