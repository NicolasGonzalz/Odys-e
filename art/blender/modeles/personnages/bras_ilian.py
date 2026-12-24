"""Avant-bras droit de Ilian, du poignet au coude (vue à la 1re personne, godot/scripts/first_person_arm.gd)."""
from lowpoly.forearm import forearm
from lowpoly.survivor_arms import SLEEVES

CENTERED = False
OUTLINE_THICKNESS = 0.0018
VIEW = (-0.9, 0.5, 0.7)


def build():
    return forearm(SLEEVES["ilian"])
