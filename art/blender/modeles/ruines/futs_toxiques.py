"""Fûts toxiques : quatre bidons rouillés, un cinquième dessus, un couché ; du vert luisant s'en échappe.

Référence : art/concepts/decors/flore-gaia-industriel-neige.jpg.
"""
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import blotches
from lowpoly.shapes import blob, cylinder

CENTERED = False
RADIUS, HEIGHT = 0.32, 0.92
STANDING = ((0.0, 0.0, 0.0), (0.68, 0.10, 0.0), (0.28, 0.62, 0.0), (-0.42, 0.55, 0.0), (0.30, 0.25, HEIGHT))


def build():
    rust = flat_material("fut_rouille", (0.50, 0.28, 0.18))
    dark, ooze = flat_material("fut_sombre", (0.33, 0.20, 0.16)), flat_material("fuite_verte", (0.48, 0.95, 0.25), emission=1.2)
    parts = []
    for i, (x, y, z) in enumerate(STANDING):
        parts += _barrel(f"fut_{i}", (x, y, z), (x, y, z + HEIGHT), rust, dark, i)
    parts += _barrel("couche", (-0.95, -0.45, RADIUS), (-0.25, -0.95, RADIUS), rust, dark, 8)
    parts += [cylinder("plein", RADIUS * 0.86, 0.03, ooze, vertices=10, location=(0, 0, HEIGHT + 0.02)),
              tube("coulure", [(-0.12, -0.28, HEIGHT), (-0.14, -0.35, 0.5), (-0.15, -0.38, 0.02)], [0.06, 0.035, 0.06], ooze, sides=5),
              blob("flaque", 0.55, ooze, subdivisions=1, scale=(1.15, 0.8, 0.07), location=(0.05, -0.75, 0.02))]
    return parts


def _barrel(name, bottom, top, rust, dark, seed):
    at = lambda t: tuple(a + (b - a) * t for a, b in zip(bottom, top))  # noqa: E731
    body = tube(name, [bottom, top], [RADIUS, RADIUS], rust, sides=10)
    hoops = [tube(f"{name}_cercle_{t}", [at(t - 0.025), at(t + 0.025)], [RADIUS * 1.07] * 2, dark, sides=10) for t in (0.03, 0.35, 0.66, 0.97)]
    return [blotches(body, flat_material("tole_cuve", (0.55, 0.57, 0.56)), count=3, radius=0.16, seed=seed), *hoops]
