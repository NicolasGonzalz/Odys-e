"""Barre de logements en béton, balcons en façade, un bout effondré. 13 × 28 m, 7 étages."""
from lowpoly.building import BuildingShape, building

OUTLINE = False
CENTERED = False
SHAPE = BuildingShape(width=13, length=28, floors=7, wall=(0.58, 0.59, 0.56), trim=(0.70, 0.70, 0.66), bay=4.0,
                      window=(1.9, 1.7), ruin=3.2, ivy=0.35, balconies=True, seed=21)


def build():
    return building(SHAPE)
