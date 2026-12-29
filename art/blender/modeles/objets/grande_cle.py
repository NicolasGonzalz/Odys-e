"""La Grande Clé refondue : les trois tiers soudés par trois coulures d'or, leurs trois pastilles rallumées."""
import random

from lowpoly.gate_key import FRONT, HALF, INNER, OUTER, at, disc, gem, glow, metals
from lowpoly.quads import Quads

ICON = True
VIEW = (1.0, 0.45, 0.35)


def build():
    c, quads = metals(), Quads()
    disc(quads, 30, 390, c["steel"], c["cold"], c["dark"], None, random.Random(0))
    for degrees, name, color in ((90, "ambre", (1.0, 0.66, 0.20)), (210, "vert", (0.35, 1.0, 0.45)), (330, "bleu", (0.45, 0.85, 1.0))):
        gem(quads, degrees, glow(name, color), 0.022)
        _weld(quads, degrees + 60, c["gold"])
    return [quads.build_solid("cle")]


def _weld(quads, degrees, gold):
    """La soudure : un cordon en zigzag, des deux côtés."""
    radii = [INNER + (OUTER - INNER) * k / 5 for k in range(6)]
    points = [at(degrees + (3 if k % 2 else -3), radius, 0) for k, radius in enumerate(radii)]
    for a, b in zip(points, points[1:]):
        along = (b - a).normalized()
        quads.box((a + b) / 2, (FRONT, along, FRONT.cross(along)), (2 * HALF + 0.018, (b - a).length + 0.006, 0.010), gold)
