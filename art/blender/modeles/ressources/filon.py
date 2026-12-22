"""Filon de minerai : bloc de roche sombre à facettes, traversé de veines rouille et de cristaux
orangés qui accrochent la lumière de la lampe. Contre les parois des grottes (ore_vein).

Emprise ~1,4 × 1,1 m, hauteur ~1 m.
"""
import math
import random

from lowpoly.materials import flat_material
from lowpoly.rock import on_surface, rock
from lowpoly.shading import blotches, two_tone
from lowpoly.shapes import cone


def build():
    stone = rock("roche", (0.7, 0.55, 0.55), flat_material("pierre"), count=30, jitter=0.25, seed=12,
                 facets=0.05)
    two_tone(stone, (0.52, 0.50, 0.48), (0.33, 0.32, 0.31), "roche_filon", threshold=0.1, seed=12)
    blotches(stone, flat_material("minerai", (0.66, 0.36, 0.16)), count=4, radius=0.22, seed=3)
    return [stone, *_crystals(stone)]


def _crystals(stone):
    """Deux grappes de prismes de cristal plantées dans la roche, un peu inclinées."""
    rng = random.Random(5)
    crystal = flat_material("cristal", (0.95, 0.62, 0.28), emission=0.6)
    parts = []
    for cluster, (cx, cy) in enumerate([(0.2, 0.1), (-0.3, -0.15)]):
        for i in range(4):
            x, y = cx + rng.uniform(-0.1, 0.1), cy + rng.uniform(-0.1, 0.1)
            height = rng.uniform(0.2, 0.42)
            _, _, z = on_surface(stone, x, y)
            parts.append(cone(f"cristal_{cluster}_{i}", rng.uniform(0.04, 0.07), height, crystal,
                              vertices=5, location=(x, y, z + height * 0.3),
                              rotation_deg=(rng.uniform(-30, 30), rng.uniform(-30, 30), rng.uniform(0, 360))))
    return parts
