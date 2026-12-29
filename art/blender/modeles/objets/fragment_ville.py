"""Le tiers de la Grande Clé que gardait le fourgon de la ville : bandes de danger, une pastille ambre."""
import random

from lowpoly.gate_key import disc, gem, glow, metals
from lowpoly.quads import Quads

ICON = True
VIEW = (1.0, 0.45, 0.35)


def build():
    c, quads = metals(), Quads()
    disc(quads, 30, 150, c["steel"], c["yellow"], c["dark"], c["break"], random.Random(1), second=c["black"])
    gem(quads, 90, glow("ambre", (1.0, 0.66, 0.20)), 0.022)
    return [quads.build_solid("fragment")]
