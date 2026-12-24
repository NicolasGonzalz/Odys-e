"""Sapin : étages de branches qui retombent, garnies d'aiguilles en éventail, plus claires au bout
(voir lowpoly/tree.py).

Référence : art/concepts/decors/vegetation-ruines-campement.jpg (le conifère).
Hauteur ~8 m.
"""
from lowpoly.tree import ConiferShape, conifer

OUTLINE = False
CENTERED = False  # le pivot reste au pied du tronc, là où est la collision
SHAPE = ConiferShape(height=8.0, radius=2.3, base=1.1, tiers=10)


def build():
    return conifer(SHAPE, seed=2)
