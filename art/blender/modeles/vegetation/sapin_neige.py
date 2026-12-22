"""Sapin enneigé : le sapin de la montagne, aiguilles plus froides, neige sur le dessus de chaque
étage (voir lowpoly/tree.py).

Hauteur ~7,5 m.
"""
from lowpoly.materials import flat_material
from lowpoly.tree import ConiferShape, conifer

SHAPE = ConiferShape(tiers=[(2.1, 2.4, 1.0), (1.7, 2.1, 2.3), (1.3, 1.9, 3.5), (0.9, 1.7, 4.6),
                            (0.55, 1.6, 5.8)],
                     needles_light=(0.20, 0.34, 0.28), needles_dark=(0.09, 0.19, 0.16))


def build():
    return conifer(SHAPE, seed=5, snow=flat_material("neige", (0.90, 0.94, 0.97)))
