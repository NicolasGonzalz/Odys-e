"""Gourde d'eau pure : la gourde, housse bleue. On la reconnaît d'un coup d'œil dans la barre d'outils."""
from lowpoly.variants import recolored

SOFT_DEG = 58  # objet rond : pans adoucis, arêtes vives gardées

ICON = True
VIEW = (0.4, -1.0, 0.35)

BASE = recolored("objets/gourde",
                  METAL=(0.80, 0.84, 0.88),
                  METAL_DARK=(0.55, 0.61, 0.68),
                  LEATHER=(0.20, 0.48, 0.72),
                  LEATHER_DARK=(0.12, 0.32, 0.52))


def build():
    return BASE.build()
