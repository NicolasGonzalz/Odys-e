"""Sapin enneigé : le sapin de la montagne, aiguilles plus froides, neige sur le dessus de chaque
étage (voir lowpoly/tree.py).

Hauteur ~8 m.
"""
from lowpoly.tree import ConiferShape, conifer

OUTLINE = False
CENTERED = False  # le pivot reste au pied du tronc, là où est la collision
SHAPE = ConiferShape(height=8.0, radius=2.1, base=1.0, tiers=10, needles_light=(0.22, 0.38, 0.31),
                     needles_dark=(0.05, 0.13, 0.12))


def build():
    return conifer(SHAPE, seed=5, snow=(0.90, 0.94, 0.97))
