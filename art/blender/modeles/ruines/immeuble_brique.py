"""Petit immeuble de brique, tout en hauteur, mangé par le lierre. 12 × 14 m, 4 étages."""
from lowpoly.building import BuildingShape, building

OUTLINE = False
CENTERED = False
SHAPE = BuildingShape(width=12, length=14, floors=4, wall=(0.55, 0.32, 0.24), trim=(0.70, 0.64, 0.54), ruin=1.0,
                      ivy=0.75, escape=True, seed=11)


def build():
    return building(SHAPE)
