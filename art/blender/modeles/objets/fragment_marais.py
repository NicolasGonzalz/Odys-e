"""Le tiers de la Grande Clé que tenait la Mère des marais : mousse, racines enroulées, une pastille verte."""
import math
import random

from lowpoly.gate_key import HALF, at, disc, gem, glow, metals
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.quads import Quads
from lowpoly.shapes import cone

ICON = True
VIEW = (1.0, 0.45, 0.35)


def build():
    c, quads = metals(), Quads()
    disc(quads, 30, 150, c["mossy"], c["rust"], c["dark"], c["break"], random.Random(2))
    gem(quads, 90, glow("vert", (0.35, 1.0, 0.45)), 0.022)
    return [quads.build_solid("fragment"), *_roots(), *_leaves()]


def _roots():
    """Deux racines qui s'enroulent autour du tiers."""
    bark = flat_material("cle_racine", (0.36, 0.26, 0.17))
    parts = []
    for name, first, last, radius in (("a", 36, 84, 0.107), ("b", 144, 98, 0.125)):
        points = []
        for k in range(15):
            t, turn = k / 14, math.tau * 1.6 * k / 14
            points.append(tuple(at(first + (last - first) * t, radius + 0.058 * math.sin(turn), (HALF + 0.018) * math.cos(turn))))
        parts.append(tube(f"racine_{name}", points, [0.011 - 0.006 * k / 14 for k in range(15)], bark, sides=6))
    return parts


def _leaves():
    parts = []
    for k, (degrees, radius) in enumerate(((44, 0.168), (52, 0.055), (128, 0.18), (136, 0.07))):
        leaf = cone(f"feuille_{k}", 0.018, 0.05, flat_material("cle_feuille", (0.40, 0.62, 0.24)), vertices=4, location=tuple(at(degrees, radius, HALF + 0.012)), rotation_deg=(degrees - 90, 25, 0))
        leaf.scale = (0.35, 1.0, 1.0)
        parts.append(leaf)
    return parts
