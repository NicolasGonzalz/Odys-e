"""Souche géante creuse : le tronc éclaté d'un arbre immense, la mousse, et des étages de champignons qui luisent.

Référence : art/concepts/decors/flore-gaia-industriel-neige.jpg. Hauteur ~4 m, diamètre ~4,5 m avec les racines.
"""
import math
import random

from mathutils import Vector

from lowpoly.foliage import clump, shades
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.quads import Quads
from lowpoly.shapes import blob

CENTERED = False
OUTLINE = False
SIDES = 14
SEED = 8


def build():
    rng = random.Random(SEED)
    parts = [_shell(rng), *_roots(rng), *_shelves(rng)]
    greens = shades("mousse", (0.13, 0.26, 0.10), (0.42, 0.55, 0.20))
    for i, (angle, z) in enumerate(((0.6, 0.6), (2.7, 0.9), (4.4, 0.5))):
        parts += clump(f"mousse_{i}", (math.cos(angle) * 1.55, math.sin(angle) * 1.55, z), (0.6, 0.6, 0.35), greens, rng, leaf=0.22, density=16.0)
    return parts


def _shell(rng):
    """La paroi : épaisse en bas, déchirée en haut en longues dents ; une brèche vers +x."""
    quads = Quads()
    bark = [flat_material("ecorce_souche", (0.42, 0.31, 0.22)), flat_material("ecorce_souche_sombre", (0.33, 0.24, 0.19))]
    inside, cut = flat_material("souche_dedans", (0.22, 0.16, 0.15)), flat_material("bois_dechire", (0.60, 0.45, 0.30))
    tops = [rng.uniform(1.9, 4.1) for _ in range(SIDES)]
    tops[0], tops[1], tops[-1] = 0.7, 1.5, 1.7
    for k in range(SIDES):
        n = (k + 1) % SIDES
        a, b = 2 * math.pi * k / SIDES, 2 * math.pi * (k + 1) / SIDES
        out = Vector((math.cos((a + b) / 2), math.sin((a + b) / 2), 0.15)).normalized()
        rows = [(_ring(a, 2.0, -0.4), _ring(b, 2.0, -0.4)), (_ring(a, 1.58, 0.55), _ring(b, 1.58, 0.55)), (_ring(a, 1.36, tops[k]), _ring(b, 1.36, tops[n]))]
        for (p, q), (r, s) in zip(rows, rows[1:]):
            quads.face([p, q, s, r], out, bark[k % 2])
        low = (_ring(a, 1.15, 0.1), _ring(b, 1.15, 0.1))
        high = (_ring(a, 1.12, tops[k]), _ring(b, 1.12, tops[n]))
        quads.face([low[1], low[0], high[0], high[1]], -out, inside)
        quads.face([rows[-1][0], rows[-1][1], high[1], high[0]], Vector((0, 0, 1)), cut)
    return quads.build("paroi")


def _ring(angle, radius, z):
    ripple = 1 + 0.06 * math.sin(angle * 5)
    return Vector((math.cos(angle) * radius * ripple, math.sin(angle) * radius * ripple, z))


def _roots(rng):
    bark, parts = flat_material("ecorce_souche", (0.42, 0.31, 0.22)), []
    for i in range(7):
        a = i * 2 * math.pi / 7 + rng.uniform(-0.2, 0.2)
        out, bend = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)) * rng.uniform(-0.5, 0.5)
        parts.append(tube(f"racine_{i}", [out * 1.3 + Vector((0, 0, 0.75)), out * 2.0 + bend + Vector((0, 0, 0.22)), out * 2.8 + bend * 1.6 + Vector((0, 0, -0.2))],
                          [0.36, 0.24, 0.08], bark, sides=6))
    return parts


def _shelves(rng):
    """Champignons en étagère, turquoise et violets, par grappes le long de l'écorce."""
    glows = [flat_material("chapeau_turquoise", (0.38, 0.95, 0.82), emission=0.65), flat_material("chapeau_violet", (0.70, 0.36, 1.0), emission=0.65)]
    parts = []
    for group, (angle, z) in enumerate(((0.9, 1.0), (2.1, 1.5), (3.6, 0.9), (5.3, 1.2))):
        for i in range(4):
            a, height = angle + rng.uniform(-0.25, 0.25), z + i * 0.24
            size = rng.uniform(0.16, 0.30)
            at = (math.cos(a) * 1.55, math.sin(a) * 1.55, height)
            parts.append(blob(f"etagere_{group}_{i}", size, glows[group % 2], subdivisions=1, scale=(1, 1, 0.32), location=at))
    return parts
