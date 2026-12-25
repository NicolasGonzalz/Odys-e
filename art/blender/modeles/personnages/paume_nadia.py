"""Main droite ouverte de Nadia : l'objet porté y repose (vue à la 1re personne, godot/scripts/first_person_arm.gd)."""
from lowpoly.open_palm import open_palm
from lowpoly.survivor_arms import HANDS

CENTERED = False
OUTLINE_THICKNESS = 0.0009
VIEW = (-0.35, -1.0, 1.1)


def build():
    return open_palm(HANDS["nadia"])
