"""Un pan de l'enceinte des Portes : 16 m de béton haut de 14 m, un contrefort, des coulures de rouille, une
passerelle, un peu de vert qui s'accroche, de la neige partout où elle tient. La face regarde +x.

Référence : art/concepts/ambiances/zone-4-site-des-portes-lieux.jpeg (La Grande Porte).
"""
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shade_at, shades
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.5, 0.35)
LONG, HIGH, THICK = 16.0, 14.0, 2.4
AXES = ((1, 0, 0), (0, 1, 0), UP)
SEED = 5


def build(catwalk=True):
    rng = random.Random(SEED + catwalk)
    quads = Quads()
    colors = palette()
    _panels(quads, colors, rng)
    _buttress(quads, colors, -LONG / 2 + 1.1)
    if catwalk:
        _catwalk(quads, colors)
    _drifts(quads, colors, rng)
    greens = shades("lierre_froid", (0.14, 0.26, 0.12), (0.42, 0.56, 0.22))
    return [quads.build("enceinte"), leaf_cards("lierre", _ivy(rng, len(greens)), greens)]


def palette():
    return {"wall": [flat_material(f"beton_froid_{i}", c) for i, c in enumerate(((0.47, 0.49, 0.53), (0.43, 0.45, 0.50), (0.50, 0.51, 0.54)))],
            "dark": flat_material("beton_ombre", (0.33, 0.35, 0.40)), "rust": flat_material("rouille", (0.50, 0.27, 0.16)),
            "steel": flat_material("acier_rouille", (0.36, 0.24, 0.20)), "snow": flat_material("neige", (0.90, 0.94, 0.99)),
            "snow_shade": flat_material("neige_ombre", (0.74, 0.81, 0.93))}


def _panels(quads, colors, rng):
    """De grandes plaques coulées, séparées par des joints creux ; la rouille coule des tirants."""
    quads.box((-0.12, 0, HIGH / 2 - 0.5), AXES, (THICK - 0.24, LONG, HIGH + 1), colors["dark"])
    for row in range(3):
        for column in range(4):
            y, z = -LONG / 2 + 2 + column * 4, HIGH * (row + 0.5) / 3
            quads.box((THICK / 2 - 0.12, y, z), AXES, (0.24, 3.9, HIGH / 3 - 0.1), colors["wall"][rng.randrange(3)])
            for _ in range(rng.randrange(3)):
                w, h = rng.uniform(0.25, 0.9), rng.uniform(0.7, 2.6)
                quads.box((THICK / 2 + 0.01, y + rng.uniform(-1.4, 1.4), z + 2.1 - h / 2), AXES, (0.03, w, h), colors["rust"])
    quads.box((0, 0, HIGH + 0.15), AXES, (THICK + 0.5, LONG, 0.7), colors["wall"][1])
    quads.box((0, 0, HIGH + 0.62), AXES, (THICK + 0.3, LONG, 0.28), colors["snow"])


def _buttress(quads, colors, y):
    quads.box((THICK / 2 + 0.7, y, HIGH / 2 + 0.6), AXES, (1.6, 2.0, HIGH + 2.2), colors["wall"][2])
    quads.box((THICK / 2 + 1.3, y, 1.0), AXES, (1.6, 2.6, 3.0), colors["wall"][0])
    quads.box((THICK / 2 + 1.3, y, 2.62), AXES, (1.5, 2.5, 0.26), colors["snow"])
    quads.box((THICK / 2 + 0.7, y, HIGH + 1.85), AXES, (1.8, 2.2, 0.35), colors["snow"])


def _catwalk(quads, colors):
    """Passerelle d'acier à mi-hauteur, son garde-corps et ses consoles."""
    z, near, far = 6.6, THICK / 2, THICK / 2 + 1.9
    quads.box(((near + far) / 2, 1.2, z), AXES, (1.9, 13.4, 0.16), colors["steel"])
    quads.box(((near + far) / 2 - 0.3, 2.0, z + 0.14), AXES, (1.1, 11.0, 0.16), colors["snow"])
    for y in (-5.2, -2.0, 1.2, 4.4, 7.6):
        quads.beam((far, y, z), (far, y, z + 1.1), 0.09, colors["steel"])
        quads.beam((near, y, z - 1.6), (far, y, z - 0.05), 0.14, colors["steel"])
    for height in (0.55, 1.1):
        quads.beam((far, -5.4, z + height), (far, 7.9, z + height), 0.08, colors["steel"])


def _drifts(quads, colors, rng):
    """La neige soufflée au pied du mur : des talus aux grandes facettes."""
    foot = THICK / 2
    heights = [rng.uniform(0.5, 1.7) for _ in range(9)]
    reach = [rng.uniform(1.4, 3.2) for _ in range(9)]
    for k in range(8):
        a, b = -LONG / 2 + 2 * k, -LONG / 2 + 2 * k + 2
        top = [(foot, a, heights[k]), (foot, b, heights[k + 1])]
        low = [(foot + reach[k], a, -0.25), (foot + reach[k + 1], b, -0.25)]
        normal = Vector((0.6, rng.uniform(-0.3, 0.3), 0.8)).normalized()
        quads.face([low[0], low[1], top[1], top[0]], normal, colors["snow" if k % 3 else "snow_shade"])


def _ivy(rng, count):
    cards = []
    for _ in range(420):
        y, fall = rng.gauss(4.5, 1.0), rng.random() ** 1.5 * 5.5
        base = Vector((THICK / 2 + rng.uniform(0.05, 0.3), y, HIGH + 0.4 - fall))
        size = rng.uniform(0.28, 0.5)
        tip = base + Vector((0.25, rng.uniform(-0.5, 0.5), -1)).normalized() * size
        cards.append({"base": base, "tip": tip, "width": size * 0.42, "normal": Vector((1, 0, 0.3)).normalized(), "widest": 0.3,
                      "shade": shade_at(rng.uniform(0.2, 0.9), count)})
    return cards
