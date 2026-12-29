"""Fougère : frondes arquées garnies de folioles qui raccourcissent vers la pointe, en deux
couronnes (les vieilles frondes retombent, les jeunes montent).

Hauteur ~0,8 m. Pas de contour : dessinée par milliers.
"""
import math

from mathutils import Vector

from lowpoly.leaves import leaves
from lowpoly.shading import shade_variants

OUTLINE = False
CROWNS = [(6, 0.0, 0.85, 0.50), (4, 0.5, 0.55, 0.78)]  # (frondes, décalage, portée, hauteur)
PAIRS = 6  # paires de folioles par fronde


def build():
    greens = shade_variants("fougere", (0.27, 0.43, 0.18), 0.18, 3)
    fronds = []
    for count, shift, reach, height in CROWNS:
        for i in range(count):
            angle = (i + shift) * 2 * math.pi / count + 0.25 * math.sin(i * 2.3)
            blades = _frond(angle, reach * (0.88 + 0.08 * (i % 3)), height)
            fronds.append(leaves(f"fronde_{shift}_{i}", blades, greens[i % 3]))
    return fronds


def _frond(angle, reach, height):
    """Lames d'une fronde : la nervure par segments, puis les folioles de chaque côté."""
    out, side = Vector((math.cos(angle), math.sin(angle), 0)), Vector((-math.sin(angle), math.cos(angle), 0))

    def spine(t):  # monte, puis retombe à la pointe
        return out * reach * t + Vector((0, 0, 0.03 + height * math.sin(math.pi * 0.72 * t)))

    blades = [(spine(k / 3), spine((k + 1.25) / 3), 0.02) for k in range(3)]
    for k in range(PAIRS):
        t = 0.24 + 0.72 * k / PAIRS
        length = reach * 0.34 * math.sin(math.pi * (0.28 + 0.62 * k / PAIRS))
        for way in (-1, 1):
            tip = spine(min(1.0, t + 0.1)) + side * way * length - Vector((0, 0, length * 0.25))
            blades.append((spine(t), tip, 0.045))
    return blades
