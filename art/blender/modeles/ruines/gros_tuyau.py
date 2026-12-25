"""Tronçon de grosse conduite en béton, ouvert aux deux bouts, à demi enfoncé : on peut s'y glisser. 4,5 m.

Référence : art/concepts/decors/flore-gaia-industriel-neige.jpg.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.quads import Quads

CENTERED = False
OUTLINE = False
LONG, OUTER, INNER, SIDES = 4.5, 1.25, 1.05, 12
AXIS_Z = 0.95
RINGS = ((-LONG / 2, 1.10), (-LONG / 2 + 0.35, 1.10), (-LONG / 2 + 0.35, 1.0), (-0.12, 1.0), (-0.12, 1.06), (0.12, 1.06), (0.12, 1.0),
         (LONG / 2 - 0.35, 1.0), (LONG / 2 - 0.35, 1.10), (LONG / 2, 1.10))


def build():
    quads = Quads()
    concrete = [flat_material("beton_clair", (0.60, 0.61, 0.62)), flat_material("beton", (0.52, 0.53, 0.55)), flat_material("beton_mousse", (0.38, 0.45, 0.30))]
    inside = flat_material("beton_dedans", (0.27, 0.28, 0.32))
    for k in range(SIDES):
        a, b = (2 * math.pi * (k + d) / SIDES for d in (0, 1))
        out = (0, math.cos((a + b) / 2), math.sin((a + b) / 2))
        tone = concrete[2] if out[2] > 0.8 else concrete[k % 2]
        for (x0, r0), (x1, r1) in zip(RINGS, RINGS[1:]):
            quads.face([_at(x0, r0 * OUTER, a), _at(x1, r1 * OUTER, a), _at(x1, r1 * OUTER, b), _at(x0, r0 * OUTER, b)], out if x0 != x1 else (1, 0, 0), tone)
        ends = (-LONG / 2, LONG / 2)
        quads.face([_at(ends[1], INNER, a), _at(ends[0], INNER, a), _at(ends[0], INNER, b), _at(ends[1], INNER, b)], tuple(-c for c in out), inside)
        for x in ends:
            quads.face([_at(x, INNER, a), _at(x, OUTER * 1.1, a), _at(x, OUTER * 1.1, b), _at(x, INNER, b)][:: 1 if x > 0 else -1], (math.copysign(1, x), 0, 0), concrete[0])
    return [quads.build("conduite")]


def _at(x, radius, angle):
    return (x, math.cos(angle) * radius, AXIS_Z + math.sin(angle) * radius)
