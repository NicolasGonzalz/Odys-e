"""Platane géant : l'arbre des avenues de la Ville engloutie. Cent vingt-sept ans sans élagage : un tronc
épais, de longues branches tordues, et une couronne qui ferme la rue comme un toit.

Référence : art/concepts/ambiances/zone-2-ville-engloutie.jpg. Hauteur ~17 m ; trop gros pour la hache.
"""
from lowpoly.tree import TreeShape, leafy_tree

OUTLINE = False  # le contour noir doublerait chaque feuille
CENTERED = False  # le pivot reste au pied du tronc, là où est la collision
SHAPE = TreeShape(height=17.0, trunk_radius=0.62, crown_base=7.0, crown_radius=8.6, branches=8,
                  clump_radius=(2.5, 3.4), clump_flat=0.58, leaf=0.95, density=2.6, lean=1.1,
                  bark=(0.38, 0.35, 0.30), leaves_light=(0.50, 0.68, 0.26), leaves_dark=(0.08, 0.23, 0.15))


def build():
    parts, _ = leafy_tree(SHAPE, seed=12)
    return parts
