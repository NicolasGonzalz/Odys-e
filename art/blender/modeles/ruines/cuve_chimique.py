"""Cuve chimique couchée sur ses berceaux : tôle grise mangée de rouille, trous d'homme, une fuite verte. 5 m de long.

Référence : art/concepts/decors/vegetation-ruines-campement.jpg.
"""
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import blotches
from lowpoly.shapes import blob, box, cylinder

CENTERED = False
AXIS_Z = 1.55


def build():
    steel, dark = flat_material("tole_cuve", (0.55, 0.57, 0.56)), flat_material("tole_sombre", (0.33, 0.35, 0.38))
    rust, ooze = flat_material("rouille", (0.55, 0.30, 0.18)), flat_material("fuite_verte", (0.48, 0.95, 0.25), emission=1.2)
    body = tube("cuve", [(x, 0, AXIS_Z) for x in (-2.55, -2.35, -1.95, 1.95, 2.35, 2.55)], [0.45, 0.85, 1.08, 1.08, 0.85, 0.45], steel, sides=12)
    parts = [blotches(body, rust, count=14, radius=0.55, seed=3)]
    for x in (-1.9, 0.0, 1.9):
        parts.append(tube(f"cerclage_{x}", [(x - 0.07, 0, AXIS_Z), (x + 0.07, 0, AXIS_Z)], [1.13, 1.13], dark, sides=12))
    for x in (-1.0, 0.9):
        parts.append(cylinder(f"trappe_{x}", 0.30, 0.30, dark, vertices=10, location=(x, 0, AXIS_Z + 1.12)))
    parts.append(tube("bride", [(2.45, 0, AXIS_Z), (2.80, 0, AXIS_Z)], [0.52, 0.52], dark, sides=10))
    for x in (-1.4, 1.4):
        parts.append(blotches(box(f"berceau_{x}", (0.35, 1.7, 0.95), dark, location=(x, 0, 0.40)), rust, count=3, radius=0.3, seed=5))
    parts += [tube("coulure", [(2.74, 0, AXIS_Z - 0.42), (2.86, 0.02, 0.9), (2.84, 0, 0.08)], [0.10, 0.06, 0.09], ooze, sides=5),
              blob("flaque", 0.75, ooze, subdivisions=1, scale=(1.1, 0.9, 0.07), location=(2.95, 0.1, 0.03))]
    return parts
