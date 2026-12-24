"""Chêne : tronc épais sur de grosses racines, branches qui fourchent, large couronne en étages
(voir lowpoly/tree.py).

Référence : art/concepts/decors/vegetation-ruines-campement.jpg (le feuillu).
Hauteur ~8,5 m.
"""
from lowpoly.tree import TreeShape, leafy_tree

OUTLINE = False  # le contour noir doublerait chaque feuille
SHAPE = TreeShape(height=8.6, trunk_radius=0.36, crown_base=2.9, crown_radius=3.9, branches=7,
                  clump_radius=(1.15, 1.6), leaf=0.60, density=6.0, lean=0.4)


def build():
    parts, _ = leafy_tree(SHAPE, seed=3)
    return parts
