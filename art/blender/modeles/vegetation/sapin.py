"""Sapin low-poly : tronc sur un pied évasé, cinq étages en jupe dentelée (pointes de branches qui
retombent), plus clairs au soleil (voir lowpoly/tree.py).

Référence : art/concepts/decors/vegetation-ruines-campement.jpg (le conifère).
Hauteur ~7,5 m.
"""
from lowpoly.tree import ConiferShape, conifer

SHAPE = ConiferShape(tiers=[(2.2, 2.4, 1.0), (1.8, 2.1, 2.3), (1.4, 1.9, 3.5), (1.0, 1.7, 4.6),
                            (0.6, 1.6, 5.8)])


def build():
    return conifer(SHAPE, seed=2)
