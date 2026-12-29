"""Arbalète sans sa corde : le jeu la dessine, détendue, tirée ou retenue par la noix."""
from lowpoly.variants import pieces

VIEW = (-0.3, -0.75, 1.0)


def build():
    return pieces("armes/arbalete", drop=("corde",))
