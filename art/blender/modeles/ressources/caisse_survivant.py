"""Caisse de survivant : coffre de planches clouées, coins et bandes de métal rouillé, poignées
de corde, couvercle un peu de travers, une bâche pliée et une lampe éteinte posées dessus.
Le loot du fond des grottes (supply_crate, tech_crate).

Emprise 1,2 × 0,8 m, hauteur ~0,8 m (le point de loot du blockout).
"""
import math

from lowpoly.materials import flat_material
from lowpoly.shading import two_tone
from lowpoly.shapes import box, cylinder, roughen
from lowpoly.organic import tube

LENGTH, DEPTH, HEIGHT = 1.2, 0.8, 0.62
WOOD_LIGHT, WOOD_DARK = (0.58, 0.42, 0.26), (0.36, 0.25, 0.15)


def build():
    return [*_body(), *_lid(), *_metal(), *_handles(), *_on_top()]


def _plank(name, size, at, seed, rotation=(0, 0, 0)):
    piece = roughen(box(name, size, flat_material("bois"), location=at, rotation_deg=rotation), 0.006,
                    seed=seed)
    return two_tone(piece, WOOD_LIGHT, WOOD_DARK, "caisse", dark_side=(0.3, -0.4, -1.0),
                    threshold=0.1, spread=0.1, seed=seed)


def _body():
    """Trois planches par face longue, deux par bout, un fond."""
    parts = [_plank("fond", (LENGTH, DEPTH, 0.05), (0, 0, 0.025), 0)]
    rows = 3
    for side in (-1, 1):
        for row in range(rows):
            z = 0.05 + (row + 0.5) * (HEIGHT - 0.05) / rows
            parts.append(_plank(f"long_{side}_{row}", (LENGTH, 0.04, (HEIGHT - 0.05) / rows - 0.012),
                                (0, side * (DEPTH / 2 - 0.02), z), row + 3 * side))
            parts.append(_plank(f"bout_{side}_{row}", (0.04, DEPTH - 0.08, (HEIGHT - 0.05) / rows - 0.012),
                                (side * (LENGTH / 2 - 0.02), 0, z), row + 7 * side))
    return parts


def _lid():
    """Couvercle de trois planches, décalé et soulevé d'un côté : déjà fouillé ?"""
    return [_plank(f"couvercle_{i}", (LENGTH + 0.04, DEPTH / 3 - 0.01, 0.045),
                   (0.05, (i - 1) * DEPTH / 3, HEIGHT + 0.03 + 0.02 * i), 20 + i, rotation=(0, -2, 3))
            for i in range(3)]


def _metal():
    """Bandes de métal rouillé aux deux bouts, cornières aux quatre coins."""
    rust = flat_material("rouille")
    parts = [box(f"bande_{side}", (0.06, DEPTH + 0.02, HEIGHT + 0.02), rust,
                 location=(side * (LENGTH / 2 - 0.16), 0, HEIGHT / 2)) for side in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(box(f"coin_{sx}_{sy}", (0.07, 0.07, HEIGHT + 0.01), rust,
                             location=(sx * (LENGTH / 2 - 0.02), sy * (DEPTH / 2 - 0.02), HEIGHT / 2)))
    return parts


def _handles():
    rope = flat_material("corde", (0.70, 0.60, 0.42))
    return [tube(f"poignee_{side}", [(side * LENGTH / 2, -0.12, 0.42), (side * (LENGTH / 2 + 0.07), 0, 0.36),
                                     (side * LENGTH / 2, 0.12, 0.42)], [0.018, 0.02, 0.018], rope, sides=5)
            for side in (-1, 1)]


def _on_top():
    """Une bâche pliée et une lampe à huile éteinte : quelqu'un est passé par là."""
    tarp = roughen(box("bache", (0.5, 0.36, 0.09), flat_material("bache", (0.36, 0.42, 0.30)),
                       location=(-0.25, 0.05, HEIGHT + 0.12), rotation_deg=(0, 0, 12)), 0.015, seed=4)
    metal = flat_material("metal_sombre")
    glass = flat_material("verre_lampe", (0.62, 0.66, 0.55))
    lamp = [cylinder("lampe_pied", 0.07, 0.05, metal, vertices=8, location=(0.32, -0.1, HEIGHT + 0.1)),
            cylinder("lampe_verre", 0.055, 0.14, glass, vertices=8, location=(0.32, -0.1, HEIGHT + 0.2)),
            cylinder("lampe_chapeau", 0.06, 0.04, metal, vertices=8, location=(0.32, -0.1, HEIGHT + 0.29),
                     radius_top=0.03),
            tube("lampe_anse", [(0.26, -0.1, HEIGHT + 0.3), (0.32, -0.1, HEIGHT + 0.4),
                                (0.38, -0.1, HEIGHT + 0.3)], [0.006, 0.006, 0.006], metal, sides=4)]
    return [tarp, *lamp]
