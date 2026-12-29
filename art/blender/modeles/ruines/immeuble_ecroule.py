"""Immeuble écroulé : un angle encore debout, le reste en gravats sous les buissons. 14 × 18 m."""
import random

from lowpoly.building import BuildingShape, building
from lowpoly.materials import flat_material
from lowpoly.rock import rock

OUTLINE = False
CENTERED = False
SHAPE = BuildingShape(width=14, length=18, floors=4, ruin=3.0, ivy=0.6, seed=43)


def build():
    return [*building(SHAPE), *_rubble()]


def _rubble():
    """Blocs de mur au pied des façades, surtout du coin effondré (+x, +y)."""
    rng = random.Random(8)
    stones = [flat_material("gravats", (0.55, 0.52, 0.46)), flat_material("gravats_sombres", (0.40, 0.38, 0.34))]
    parts = []
    for i in range(26):
        size = rng.uniform(0.5, 1.5)
        piece = rock(f"gravat_{i}", (size, size * rng.uniform(0.6, 1), size * rng.uniform(0.4, 0.7)), stones[i % 2],
                     count=10, base=0.8, seed=i)
        way = 1 if i < 20 else -1  # quelques blocs à l'opposé : le pivot reste au centre
        piece.location = (way * rng.uniform(5, 8.6), way * rng.uniform(4, 10.4), 0.1)
        parts.append(piece)
    return parts
