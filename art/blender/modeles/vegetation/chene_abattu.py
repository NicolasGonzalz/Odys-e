"""Chêne abattu : le chêne au-dessus de la coupe. C'est lui qui tombe (godot/scripts/resource_fx.gd).
"""
from lowpoly.felling import fallen_part
from lowpoly.tree import leafy_tree
from modeles.vegetation.chene import CUT_M, SEED, SHAPE

OUTLINE = False
CENTERED = False


def build():
    parts, _ = leafy_tree(SHAPE, seed=SEED)
    return fallen_part(parts, CUT_M)
