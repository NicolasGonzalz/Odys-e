"""Immeuble de rapport en pierre claire : vitrines, corniche, escalier de secours, dernier étage
éventré. 13 × 21 m, 5 étages."""
from lowpoly.building import BuildingShape, building

OUTLINE = False
CENTERED = False
SHAPE = BuildingShape(width=13, length=21, floors=5, ruin=1.6, ivy=0.55, escape=True, seed=3)


def build():
    return building(SHAPE)
