"""Main droite de Nadia, fermée sur un manche (vue à la 1re personne, godot/scripts/first_person_arm.gd)."""
from lowpoly.hand import fist
from lowpoly.survivor_arms import HANDS

CENTERED = False
OUTLINE_THICKNESS = 0.0018
VIEW = (-0.75, -1.0, 0.9)


def build():
    return fist(HANDS["nadia"])
