"""Fusil à pompe sans sa pompe (armes/pompe), pour l'animer."""
from lowpoly.variants import pieces

VIEW = (0.1, -1.0, 0.45)


def build():
    return pieces("armes/fusil_pompe", drop=("pompe", "rainure"))
