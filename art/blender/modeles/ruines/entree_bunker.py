"""Entrée du centre de stase, vue du dehors : coque de béton prise dans la butte, murs en aile, porte blindée,
esplanade éclatée, antenne et aérations. Voir lowpoly/bunker/. Façade vers +x."""
import random

from lowpoly.bunker.forecourt import forecourt
from lowpoly.bunker.greenery import greenery
from lowpoly.bunker.hilltop import hilltop
from lowpoly.bunker.portal import portal
from lowpoly.bunker.wings import wings
from lowpoly.quads import Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, -0.35, 0.35)


def build():
    rng = random.Random(7)
    quads = Quads()
    parts = portal(quads, rng) + wings(quads, rng) + forecourt(quads, rng) + hilltop(quads)
    return [quads.build("beton"), *parts, *greenery(rng)]
