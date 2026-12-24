"""Sac à dos : il porte l'inventaire (une meilleure version = plus de place). Visible sur le dos des
survivants en coop, et posé au sol à la mort (« sac au sol », docs/VISION.md).

Pas sur la planche des objets : d'après celui de Teo (art/concepts/personnages/teo-brandt.jpg).
Grand sac en toile kaki usée, rabat sur le dessus fermé par deux sangles, poche avant, deux
bretelles rembourrées au dos, sac de couchage roulé et sanglé en dessous, rouleau de corde accroché
sur le côté droit, quart en émail à gauche, poches de côté, une pièce cousue sur un accroc. Debout, dos vers +y. 0,38 × 0,24 m, 0,58 m de haut.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import two_tone
from lowpoly.shapes import bevel, box, cylinder, roughen
from lowpoly.tool_parts import material

SOFT_DEG = 58  # objet rond : pans adoucis, arêtes vives gardées

ICON = True
VIEW = (-0.6, -1.0, 0.35)

CANVAS = (0.62, 0.54, 0.40)        # toile beige-kaki, délavée
CANVAS_DARK = (0.46, 0.39, 0.28)
STRAP = (0.30, 0.25, 0.19)
PATCH = (0.44, 0.45, 0.34)
ROLL = (0.44, 0.47, 0.37)
WIDTH, DEPTH, HEIGHT = 0.36, 0.22, 0.46
BOTTOM = 0.12                       # le sac commence au-dessus du rouleau


def _canvas(part, seed):
    roughen(part, 0.004, seed=seed)  # toile qui n'est pas tendue
    return two_tone(part, CANVAS, CANVAS_DARK, "sac_toile", dark_side=(0.4, 0.5, -0.4),
                    threshold=0.1, spread=0.04, seed=seed)


def _body():
    """Corps arrondi, rabat sur le dessus, poche avant ; bevel généreux : c'est de la toile."""
    canvas = flat_material("sac_toile", CANVAS)
    body = bevel(box("sac", (WIDTH, DEPTH, HEIGHT), canvas, location=(0, 0, BOTTOM + HEIGHT / 2)),
                 0.06, segments=3)
    flap = bevel(box("rabat", (WIDTH + 0.02, DEPTH + 0.02, 0.1), canvas,
                     location=(0, -0.005, BOTTOM + HEIGHT - 0.02)), 0.04, segments=3)
    pocket = bevel(box("poche", (WIDTH * 0.7, 0.07, 0.18), canvas,
                       location=(0, -DEPTH / 2 - 0.025, BOTTOM + 0.16)), 0.03, segments=3)
    pocket_flap = bevel(box("poche_rabat", (WIDTH * 0.72, 0.08, 0.05),
                            flat_material("sac_toile_sombre", CANVAS_DARK),
                            location=(0, -DEPTH / 2 - 0.03, BOTTOM + 0.25)), 0.02, segments=2)
    patch = box("piece", (0.08, 0.004, 0.07), flat_material("sac_piece", PATCH),
                location=(0.0, -DEPTH / 2 - 0.004, BOTTOM + 0.325), rotation_deg=(0, 8, 0))
    return [_canvas(body, 1), _canvas(flap, 2), _canvas(pocket, 3), pocket_flap, patch]


def _pockets():
    """Deux poches de côté à soufflet ; un quart en émail pend à gauche."""
    parts = []
    for side in (-1, 1):
        x = side * (WIDTH / 2 + 0.022)
        parts.append(_canvas(bevel(box(f"poche_cote_{side}", (0.06, DEPTH * 0.66, 0.17), flat_material("sac_toile", CANVAS),
                                       location=(x, 0, BOTTOM + 0.12)), 0.022, segments=2), 6 + side))
        parts.append(bevel(box(f"poche_cote_rabat_{side}", (0.068, DEPTH * 0.7, 0.04),
                               flat_material("sac_toile_sombre", CANVAS_DARK), location=(x, 0, BOTTOM + 0.205)), 0.014))
        parts.append(box(f"bouton_{side}", (0.008, 0.016, 0.016), material("metal_sombre"),
                         location=(x + side * 0.035, 0, BOTTOM + 0.2)))
    enamel = flat_material("quart_email", (0.72, 0.72, 0.66))
    x, z = -WIDTH / 2 - 0.035, BOTTOM + 0.29
    parts += [cylinder("quart", 0.034, 0.055, enamel, vertices=9, location=(x, -0.02, z), rotation_deg=(0, 12, 0)),
              cylinder("quart_bord", 0.036, 0.007, flat_material("quart_bord", (0.20, 0.27, 0.36)), vertices=9,
                       location=(x + 0.006, -0.02, z + 0.027), rotation_deg=(0, 12, 0)),
              tube("quart_anse", [(x - 0.01, -0.05, z + 0.016), (x - 0.012, -0.078, z), (x - 0.01, -0.05, z - 0.018)],
                   [0.005] * 3, enamel, sides=4),
              tube("quart_lien", [(x, -0.02, z + 0.02), (x + 0.03, -0.01, BOTTOM + HEIGHT - 0.05)], [0.004, 0.004],
                   flat_material("sac_sangle", STRAP), sides=4)]
    return parts


def _straps():
    """Sangles de cuir plates qui suivent le rabat, leurs boucles, la poignée et les bretelles."""
    strap = flat_material("sac_sangle", STRAP)
    front, top = -DEPTH / 2 - 0.02, BOTTOM + HEIGHT + 0.034
    parts = []
    for i, x in enumerate((-0.09, 0.09)):
        path = [(x, 0.09, top - 0.004), (x, -0.075, top), (x, front + 0.006, top - 0.022),
                (x, front - 0.006, top - 0.06), (x, front + 0.002, top - 0.17)]
        for k, (a, b) in enumerate(zip(path, path[1:])):
            dy, dz = b[1] - a[1], b[2] - a[2]
            parts.append(box(f"sangle_rabat_{i}_{k}", (0.026, math.hypot(dy, dz) + 0.006, 0.007), strap,
                             location=(x, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2),
                             rotation_deg=(math.degrees(math.atan2(dz, dy)), 0, 0)))
        for name, size, color, y in (("boucle", (0.04, 0.01, 0.034), "metal", 0.0),
                                     ("boucle_creux", (0.024, 0.012, 0.018), "metal_sombre", -0.001)):
            parts.append(box(f"{name}_{i}", size, material(color), location=(x, front - 0.004 + y, top - 0.125)))
        back = [(x * 0.8, DEPTH / 2, BOTTOM + HEIGHT - 0.04), (x * 0.9, DEPTH / 2 + 0.05,
                BOTTOM + HEIGHT * 0.6), (x * 1.3, DEPTH / 2 + 0.035, BOTTOM + 0.04)]
        parts.append(tube(f"bretelle_{i}", back, [0.02, 0.022, 0.016], strap, sides=6))
    parts.append(tube("poignee", [(-0.045, 0.085, top - 0.01), (-0.03, 0.09, top + 0.028), (0.03, 0.09, top + 0.028),
                                  (0.045, 0.085, top - 0.01)], [0.008] * 4, strap, sides=5))
    return parts


def _bedroll():
    """Sac de couchage roulé et sanglé, sous le sac."""
    roll = cylinder("rouleau", 0.075, WIDTH + 0.06, flat_material("sac_rouleau", ROLL), vertices=10,
                    location=(0, -0.01, 0.075), rotation_deg=(0, 90, 0))
    two_tone(roll, ROLL, tuple(c * 0.72 for c in ROLL), "sac_rouleau", seed=5)
    parts = [roll]
    for i, x in enumerate((-0.12, 0.12)):
        ring = [(x, 0.078 * math.cos(a) - 0.01, 0.075 + 0.078 * math.sin(a))
                for a in (math.tau * k / 8 for k in range(9))]
        parts.append(tube(f"rouleau_sangle_{i}", ring, [0.007] * 9,
                          flat_material("sac_sangle", STRAP), sides=4))
    return parts


def _rope():
    """Rouleau de corde accroché sur le côté droit."""
    rope = material("corde")
    parts = []
    for i in range(3):
        ring = [(WIDTH / 2 + 0.03 + 0.008 * i, 0.06 * math.cos(a), BOTTOM + 0.31 + 0.07 * math.sin(a))
                for a in (math.tau * k / 10 for k in range(11))]
        parts.append(tube(f"corde_{i}", ring, [0.007] * 11, rope, sides=4))
    return parts


def build():
    return _body() + _pockets() + _straps() + _bedroll() + _rope()
