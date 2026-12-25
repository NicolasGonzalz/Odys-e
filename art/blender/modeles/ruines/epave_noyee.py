"""Voiture noyée du village sur pilotis : la berline de voiture_rouillee.py, piquée du nez dans la vase et mangée de mousse.
Référence : art/concepts/ambiances/zones-1-3-5-lieux.jpeg (Les Villages sur pilotis). À poser dans l'eau : elle s'enfonce de 0,5 m."""
import importlib.util
import random
from pathlib import Path

from mathutils import Vector

from lowpoly.finish import posed
from lowpoly.foliage import leaf_cards, shades
from lowpoly.hanging import hanging_vines, ivy_patch
from lowpoly.materials import flat_material
from lowpoly.quads import Quads

CENTERED = False
OUTLINE = False
PAINT = (0.44, 0.45, 0.30)
TILT = (7, 9, 0)


def build(paint=PAINT, tilt=TILT, seed=3):
    path = Path(__file__).with_name("voiture_rouillee.py")
    spec = importlib.util.spec_from_file_location("voiture_rouillee", path)
    car = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(car)
    rng, quads, cards = random.Random(seed), Quads(), []
    greens = shades("mousse_epave", (0.12, 0.24, 0.10), (0.42, 0.54, 0.20))
    ivy_patch(cards, _moss(rng), rng, len(greens))
    starts = [((x, side * 0.76, 1.44), (0, side, 0)) for side in (-1, 1) for x in (-0.8, -0.45, -0.1, 0.15)]
    hanging_vines(quads, cards, starts, rng, flat_material("tige_liane", (0.20, 0.24, 0.14)), len(greens), 0.9)
    return posed([*car.build(color=paint), quads.build("lianes_tiges"), leaf_cards("mousse", cards, greens)], tilt, (0, 0, 0))


def _moss(rng):
    """Une toison sur le toit, le capot et le coffre, par plaques."""
    spots = []
    for x0, x1, z, half, count in ((-0.85, 0.2, 1.47, 0.72, 240), (1.0, 2.1, 0.92, 0.8, 130), (-2.05, -1.4, 0.94, 0.8, 110)):
        middle = Vector((rng.uniform(x0, x1), rng.uniform(-0.4, 0.4), z))
        for _ in range(count):
            at = Vector((rng.uniform(x0, x1), rng.uniform(-half, half), z - 0.06))
            if (at - middle).length < rng.uniform(0.3, 1.1):
                spots.append((at, (0, 0, 1)))
    return spots
