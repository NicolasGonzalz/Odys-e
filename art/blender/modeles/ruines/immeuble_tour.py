"""Tour de bureaux éventrée, visible de loin : grandes baies, quatre étages ouverts sur le ciel.
17 × 17 m, 11 étages."""
from lowpoly.building import BuildingShape, building

OUTLINE = False
CENTERED = False
SHAPE = BuildingShape(width=17, length=17, floors=11, wall=(0.52, 0.56, 0.57), trim=(0.66, 0.69, 0.68), bay=3.4,
                      window=(2.5, 2.1), ruin=4.4, ivy=0.30, ivy_leaf=0.75, seed=31)


def build():
    return building(SHAPE)
