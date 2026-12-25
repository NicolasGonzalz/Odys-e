"""Lanterne des marais : un poteau de bois penché, une potence, et une lampe vert-jaune qui brille encore. Hauteur ~2,8 m.

Références : art/concepts/ambiances/zones-1-3-5-lieux.jpeg (Les Villages sur pilotis). La lampe pend vers +x.
"""
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import box, cone, cylinder

CENTERED = False
LAMP = (0.62, 0.0, 1.98)


def build():
    wood, metal = flat_material("bois_marais", (0.38, 0.29, 0.25)), flat_material("fer_lanterne", (0.22, 0.22, 0.26))
    glow = flat_material("verre_lanterne", (0.86, 1.0, 0.50), emission=1.6)
    x, y, z = LAMP
    parts = [tube("poteau", [(0, 0, -0.4), (0.02, 0.01, 1.4), (-0.06, 0.02, 2.75)], [0.10, 0.09, 0.075], wood, sides=6),
             tube("potence", [(-0.18, 0, 2.52), (0.72, 0, 2.60)], [0.055, 0.045], wood, sides=5),
             tube("jambe", [(0.0, 0, 2.05), (0.42, 0, 2.55)], [0.035, 0.035], wood, sides=5),
             tube("chaine", [(x, y, 2.58), (x, y, z + 0.24)], [0.012, 0.012], metal, sides=4),
             cylinder("lampe", 0.105, 0.26, glow, vertices=6, location=LAMP), cylinder("socle", 0.135, 0.05, metal, vertices=6, location=(x, y, z - 0.155)),
             cone("chapeau", 0.17, 0.13, metal, vertices=6, location=(x, y, z + 0.19))]
    for dx, dy in ((0.10, 0.06), (0.10, -0.06), (-0.10, 0.06), (-0.10, -0.06)):
        parts.append(box("montant", (0.018, 0.018, 0.28), metal, location=(x + dx, y + dy, z)))
    return parts
