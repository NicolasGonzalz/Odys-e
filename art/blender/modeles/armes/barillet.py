"""Barillet du pistolet : six chambres qu'on voit de l'arrière quand il bascule.

Axe le long de x, l'arrière vers -x. Longueur 5 cm.
"""
import math

from lowpoly.gun_parts import gun_material
from lowpoly.shapes import cylinder
from lowpoly.variants import pieces

VIEW = (-1.0, -0.6, 0.35)
OUTLINE_THICKNESS = 0.0008

AXIS_X, AXIS_Z = 0.04, 0.099   # milieu du barillet dans armes/pistolet
CHAMBERS_AT = 0.0125           # rayon où sont percées les chambres


def _chambers():
    """Six trous sombres sur la face arrière."""
    holes = []
    for index in range(6):
        angle = math.radians(60 * index + 30)
        holes.append(cylinder(f"chambre_{index}", 0.0046, 0.001, gun_material("bouche"), vertices=8,
                              location=(AXIS_X - 0.0225, CHAMBERS_AT * math.cos(angle),
                                        AXIS_Z + CHAMBERS_AT * math.sin(angle)),
                              rotation_deg=(0, 90, 0)))
    return holes


def build():
    return pieces("armes/pistolet", keep=("barillet",)) + _chambers()
