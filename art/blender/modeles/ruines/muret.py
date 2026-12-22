"""Muret de pierres sèches en ruine : rangée de pierres plates, éboulée par endroits, moussue.

Limites des anciens champs. Longueur ~4 m, hauteur ~0,9 m.
"""
import random

from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shapes import blob

LENGTH = 4.0
COURSES = 3


def build():
    rng = random.Random(4)
    stone = flat_material("pierre")
    parts = []
    for course in range(COURSES):
        x = -LENGTH / 2 + rng.uniform(0, 0.3)
        while x < LENGTH / 2:
            width = rng.uniform(0.35, 0.6)
            if course == 0 or rng.random() > 0.25 * course:  # le haut est éboulé par endroits
                parts.append(rock(f"pierre_{course}_{len(parts)}", (width / 2 + 0.04, 0.3, 0.2), stone,
                                  count=10, base=0.9, seed=len(parts)))
                parts[-1].location = (x + width / 2, rng.uniform(-0.04, 0.04), course * 0.3)
            x += width + 0.03
    moss = flat_material("mousse")
    parts.append(blob("mousse", 0.4, moss, scale=(2.2, 0.7, 0.3), location=(-0.6, 0.0, 0.95)))
    return parts
