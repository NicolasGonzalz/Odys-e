"""Plante carnivore géante : tige en S, corolle rouge ouverte sur une gueule pleine de dents. Hauteur ~2,8 m.

Référence : art/concepts/decors/flore-gaia-industriel-neige.jpg. La gueule regarde vers +x.
"""
import math

from mathutils import Vector

from lowpoly.leaves import leaves
from lowpoly.marsh_flora import rosette
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import blob, cone

HEAD = Vector((0.45, 0, 2.15))
OUTLINE = False


def build():
    green, dark = flat_material("tige_carnivore", (0.32, 0.50, 0.20)), flat_material("feuille_carnivore", (0.20, 0.38, 0.17))
    petal, edge = flat_material("petale_rouge", (0.66, 0.20, 0.28)), flat_material("petale_bord", (0.42, 0.52, 0.20))
    parts = [tube("tige", [(0, 0, -0.2), (-0.12, 0, 0.5), (-0.30, 0, 1.1), (-0.10, 0, 1.75), tuple(HEAD - Vector((0.18, 0, 0.05)))],
                  [0.20, 0.17, 0.13, 0.11, 0.16], green, sides=7),
             rosette("feuilles", 6, 1.15, 0.55, 0.20, dark), blob("tete", 0.34, petal, subdivisions=2, scale=(0.75, 1, 0.9), location=HEAD),
             blob("gorge", 0.25, flat_material("gorge", (0.20, 0.05, 0.10)), subdivisions=1, scale=(0.6, 1.1, 0.75), location=HEAD + Vector((0.20, 0, 0)))]
    for i in range(5):
        angle = math.pi / 2 + i * 2 * math.pi / 5
        out = Vector((0.28, math.cos(angle), math.sin(angle))).normalized()
        start, tip = HEAD + out * 0.20, HEAD + out * 0.86 + Vector((0.12, 0, 0))
        parts += [leaves(f"petale_{i}", [(start, tip, 0.23)], petal), leaves(f"bord_{i}", [(start - Vector((0.03, 0, 0)), tip + out * 0.08 - Vector((0.03, 0, 0)), 0.28)], edge)]
    return parts + _teeth()


def _teeth():
    ivory = flat_material("dents", (0.92, 0.88, 0.76))
    return [cone(f"dent_{i}", 0.030, 0.13, ivory, vertices=4, location=HEAD + Vector((0.30, math.cos(a) * 0.20, math.sin(a) * 0.15)),
                 rotation_deg=(0 if math.sin(a) < 0 else 180, 0, 0)) for i, a in ((k, k * math.pi / 5 + 0.3) for k in range(10))]
