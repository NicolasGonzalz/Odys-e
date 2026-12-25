"""Pistolet sans son barillet (armes/barillet), pour l'animation de rechargement."""
from lowpoly.variants import pieces

VIEW = (0.15, -1.0, 0.25)


def build():
    return pieces("armes/pistolet", drop=("barillet",))
