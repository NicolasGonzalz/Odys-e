"""Rocher moussu : bloc de pierre à facettes, coiffé d'une plaque de mousse.

Hauteur ~1,4 m, largeur ~2,2 m.
"""
from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shapes import blob


def build():
    stone = rock("rocher", (1.1, 0.9, 0.75), flat_material("pierre"), seed=3, facets=0.08)
    moss = blob("mousse", 0.5, flat_material("mousse"), scale=(1.2, 1.0, 0.3),
                location=(0.1, 0.0, 1.25 * 0.55))
    return [stone, moss]
