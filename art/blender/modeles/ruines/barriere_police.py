"""Barrière anti-émeute : un muret de béton, un panneau d'acier ajouré et ses bandes de danger, du lierre. 6 m de long (selon y),
3,6 m de haut. Bout à bout, elles ferment la place du centre de recrutement (zone 2). La face regarde +x."""
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shade_at, shades
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.5, 0.35)
AXES = ((1, 0, 0), (0, 1, 0), UP)
LONG = 6.0


def build():
    rng, quads = random.Random(9), Quads()
    base, steel = flat_material("beton_barriere", (0.58, 0.57, 0.52)), flat_material("acier_bleu", (0.20, 0.25, 0.33))
    rust, yellow, black = flat_material("rouille", (0.50, 0.27, 0.16)), flat_material("danger_jaune", (0.78, 0.55, 0.14)), flat_material("danger_noir", (0.13, 0.13, 0.15))
    quads.box((0, 0, 0.25), AXES, (1.1, LONG - 0.1, 1.1), base)
    quads.box((0, 0, 0.95), AXES, (0.7, LONG - 0.1, 0.4), base)
    for y in (-LONG / 2 + 0.12, 0, LONG / 2 - 0.12):
        quads.beam((0, y, 0.9), (0, y, 3.6), 0.18, steel)
        quads.beam((-1.0, y, 0.7), (0, y, 2.6), 0.10, steel)
    for z in (1.35, 2.45, 3.55):
        quads.beam((0, -LONG / 2, z), (0, LONG / 2, z), 0.13, steel if z != 2.45 else rust)
    for k in range(29):
        y = -LONG / 2 + 0.2 * (k + 1)
        if k not in (11, 12, 21):
            quads.beam((0, y, 1.35), (0, y + (0.12 if k in (10, 22) else 0), 3.55), 0.05, steel if k % 5 else rust)
    for k in range(12):
        quads.box((0.57, -LONG / 2 + 0.25 + 0.5 * k, 0.52), AXES, (0.03, 0.5, 0.26), yellow if k % 2 else black)
    greens = shades("lierre", (0.10, 0.24, 0.10), (0.42, 0.58, 0.22))
    cards = []
    for _ in range(330):
        y, z = rng.uniform(-LONG / 2, LONG / 2), rng.random() ** 1.4 * 3.6
        if rng.random() > 0.35 + 0.6 * (abs(y + 1.6) < 1.0):
            continue
        at = Vector((rng.uniform(0.05, 0.25), y, z))
        cards.append({"base": at, "tip": at + Vector((0.12, rng.uniform(-0.2, 0.2), -0.32)), "width": 0.15, "normal": Vector((1, 0, 0.3)).normalized(), "widest": 0.35,
                      "shade": shade_at(rng.uniform(0.2, 0.95), len(greens))})
    return [quads.build("barriere"), leaf_cards("lierre", cards, greens)]
