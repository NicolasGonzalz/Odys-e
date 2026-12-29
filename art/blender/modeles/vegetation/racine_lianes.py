"""Racine géante des Terres noyées : elle sort de terre, enjambe le passage et replonge ; des lianes en pendent.
Référence : art/concepts/ambiances/zone-3-terres-noyees.jpg. 15 m de long (selon y), 7 m sous la clé : on passe dessous."""
import math
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shades
from lowpoly.hanging import hanging_vines, ivy_patch
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.quads import Quads

CENTERED = False
OUTLINE = False
VIEW = (1.0, 0.4, 0.3)
POINTS = 16


def build():
    rng, quads, cards = random.Random(52), Quads(), []
    bark, pale = flat_material("racine_geante", (0.24, 0.17, 0.16)), flat_material("racine_claire", (0.31, 0.22, 0.18))
    main = [_point(k / (POINTS - 1), 6.4, 7.2) for k in range(POINTS)]
    radii = [0.95 - 0.55 * math.sin(math.pi * k / (POINTS - 1)) for k in range(POINTS)]
    twin = [_point(k / (POINTS - 1), 5.2, 5.6) + Vector((0.9 * math.sin(k * 0.8), 0.6, 0)) for k in range(POINTS)]
    parts = [tube("racine", main, radii, bark, sides=8), tube("racine_jumelle", twin, [r * 0.55 for r in radii], pale, sides=6)]
    parts += _claws(rng, pale)
    greens = shades("liane_marais", (0.07, 0.18, 0.12), (0.30, 0.48, 0.20))
    starts = [(main[k] + Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.3, 0.3), -radii[k] * 0.7)), (rng.choice((-1, 1)), 0, 0)) for k in range(3, 13) for _ in range(3)]
    hanging_vines(quads, cards, starts, rng, flat_material("tige_liane", (0.20, 0.24, 0.14)), len(greens), 3.8)
    spots = [(main[k] + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.5, 0.5), radii[k] * 0.85)), (0, 0, 1)) for k in range(1, 15) for _ in range(16)]
    ivy_patch(cards, spots, rng, len(greens))
    return [*parts, quads.build("lianes_tiges"), leaf_cards("lianes", cards, greens)]


def _point(t, half, height):
    rise = math.sin(math.pi * (0.04 + 0.92 * t)) ** 0.75
    return Vector((0.9 * math.sin(t * 7.0), -half + 2 * half * t, rise * height - 1.1))


def _claws(rng, bark):
    """Des radicelles au pied, qui agrippent la vase."""
    parts = []
    for side in (-1, 1):
        for k in range(5):
            angle = k * 1.25 + side
            reach = Vector((math.cos(angle), math.sin(angle), 0)) * rng.uniform(1.8, 2.8)
            foot = Vector((0.2 * side, side * 6.0, 0.9))
            parts.append(tube(f"griffe_{side}_{k}", [foot, foot + reach * 0.5 + Vector((0, 0, -0.1)), foot + reach + Vector((0, 0, -1.6))], [0.34, 0.24, 0.08], bark, sides=6))
    return parts
