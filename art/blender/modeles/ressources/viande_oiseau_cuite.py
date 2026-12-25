"""Volaille grillée : la viande d'oiseau, peau dorée."""
from lowpoly.variants import recolored

SOFT_DEG = 58  # objet rond : pans adoucis, arêtes vives gardées

ICON = True
VIEW = (0.35, -1.0, 0.8)

BASE = recolored("ressources/viande_oiseau",
                  MEAT=(0.80, 0.48, 0.20),
                  MEAT_DARK=(0.52, 0.27, 0.10),
                  SKIN=(0.42, 0.20, 0.08))


def build():
    return BASE.build()
