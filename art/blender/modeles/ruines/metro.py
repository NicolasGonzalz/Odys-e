"""Métro inondé : une station entière sous la place, une rame échouée, deux bouches opposées reliées par le
quai (un raccourci d'une rue à l'autre). L'eau et la lumière viennent de godot/scripts/metro_view.gd.
Voir lowpoly/metro/. Origine au centre de la salle ; la rue est à 6,7 m au-dessus de la base."""
import random

from lowpoly.metro.carriage import carriage
from lowpoly.metro.entrance import entrance
from lowpoly.metro.hall import hall
from lowpoly.quads import Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, -0.7, 0.8)


def build():
    rng = random.Random(41)
    quads = Quads()
    parts = hall(quads, rng)
    carriage(quads, rng)
    return [quads.build("salle"), *parts, *entrance("bouche_est", rng, turned=False),
            *entrance("bouche_ouest", rng, turned=True)]
