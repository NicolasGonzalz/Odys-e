"""Main libre de Nadia, à demi ouverte (vue à la 1re personne, godot/scripts/first_person_arm.gd)."""
from lowpoly.free_hand import free_hand
from lowpoly.survivor_arms import HANDS

CENTERED = False
OUTLINE_THICKNESS = 0.0009
VIEW = (-0.5, -1.0, 0.8)


def build():
    return free_hand(HANDS["nadia"])
