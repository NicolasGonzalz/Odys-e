"""Souche du chêne : ce qui reste en terre, exactement sous chene_abattu.
"""
from lowpoly.felling import stump_part
from lowpoly.tree import leafy_tree
from modeles.vegetation.chene import CUT_M, SEED, SHAPE

OUTLINE = False
CENTERED = False


def build():
    parts, _ = leafy_tree(SHAPE, seed=SEED)
    return stump_part(parts, CUT_M)
