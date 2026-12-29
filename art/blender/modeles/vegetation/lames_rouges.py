"""Lames rouges : une grande rosette pourpre aux feuilles dressées, comme celles qui percent dans les serres. ~2,4 m.
Référence : art/concepts/ambiances/zone-3-terres-noyees.jpg (dans la grande serre)."""
import math

from mathutils import Vector

from lowpoly.leaves import leaves
from lowpoly.marsh_flora import polar, rosette
from lowpoly.materials import flat_material

OUTLINE = False


def build():
    red, deep = flat_material("lame_rouge", (0.48, 0.13, 0.17)), flat_material("lame_pourpre", (0.30, 0.09, 0.16))
    blades = {0: [], 1: []}
    for k in range(13):
        angle, inner = k * 2.4, 1 - k / 13
        foot, lean = polar(angle, 0.10), polar(angle, 0.35 + 0.85 * (k / 13))
        tip = foot + lean + Vector((0, 0, 1.0 + 1.4 * inner + 0.2 * math.sin(k * 3)))
        blades[k % 2].append((foot - Vector((0, 0, 0.1)), tip, 0.17))
    return [leaves("lames_rouges", blades[0], red), leaves("lames_pourpres", blades[1], deep),
            rosette("base", 7, 0.9, 0.35, 0.16, flat_material("feuille_carnivore", (0.20, 0.38, 0.17)))]
