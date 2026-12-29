"""Gravats : ce qui reste d'un rocher miné, des éclats à demi enfoncés, en attendant la repousse.

Emprise ~1,1 m, hauteur ~0,2 m.
"""
import math
import random

from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shading import two_tone

LIGHT, DARK = (0.68, 0.67, 0.63), (0.47, 0.46, 0.45)
CENTERED = False


def build():
    rng = random.Random(4)
    return [_chip(i, rng) for i in range(9)]


def _chip(index, rng):
    angle, away = index * 2.4, 0.10 + 0.055 * index
    size = rng.uniform(0.07, 0.16)
    chip = rock(f"eclat_{index}", (size, size * 0.8, size * 0.7), flat_material("pierre"), count=14, seed=index)
    two_tone(chip, LIGHT, DARK, "pierre_nue", threshold=0.15, seed=index, spread=0.05)
    chip.location = (math.cos(angle) * away, math.sin(angle) * away, size * 0.15)
    chip.rotation_euler = (0, 0, rng.uniform(0, 6.28))
    return chip
