"""Gibier rôti : la viande de gibier, brunie, gras doré."""
from lowpoly.variants import recolored

SOFT_DEG = 58  # objet rond : pans adoucis, arêtes vives gardées

ICON = True
VIEW = (0.4, -1.0, 0.75)

BASE = recolored("ressources/viande_gibier",
                  MEAT=(0.50, 0.27, 0.14),
                  MEAT_DARK=(0.31, 0.15, 0.08),
                  FAT=(0.82, 0.58, 0.28))


def build():
    return BASE.build()
