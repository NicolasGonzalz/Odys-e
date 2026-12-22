"""Chêne low-poly : tronc épais et un peu penché, évasé sur ses racines, cinq branches
maîtresses, large couronne de touffes à facettes (voir lowpoly/tree.py).

Référence : art/concepts/decors/vegetation-ruines-campement.jpg (le feuillu).
Hauteur ~8,5 m.
"""
from lowpoly.tree import TreeShape, leafy_tree

SHAPE = TreeShape(height=8.5, trunk_radius=0.38, crown_base=3.6, crown_radius=3.4, crown_depth=2.2,
                  branches=5, clumps=11, clump_radius=(1.2, 1.7), lean=0.35)


def build():
    parts, _ = leafy_tree(SHAPE, seed=3)
    return parts
