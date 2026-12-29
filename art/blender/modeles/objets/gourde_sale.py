"""Gourde d'eau sale : la gourde, housse verdie de vase. À purifier sur un feu de camp."""
from lowpoly.variants import recolored

SOFT_DEG = 58  # objet rond : pans adoucis, arêtes vives gardées

ICON = True
VIEW = (0.4, -1.0, 0.35)

BASE = recolored("objets/gourde",
                  METAL=(0.62, 0.62, 0.50),
                  METAL_DARK=(0.42, 0.42, 0.32),
                  LEATHER=(0.40, 0.46, 0.20),
                  LEATHER_DARK=(0.26, 0.31, 0.12))


def build():
    return BASE.build()
