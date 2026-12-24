"""Rocher à miner : un amas de pierre grise, fendu, clair sur ses cassures. Il se reconnaît de loin
parmi les rochers moussus du décor, qui, eux, ne se minent pas.

Emprise ~1,4 × 1,2 m, hauteur ~0,9 m.
"""
from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shading import two_tone

LIGHT, DARK = (0.68, 0.67, 0.63), (0.47, 0.46, 0.45)

# demi-dimensions, position, graine : un grand bloc penché, un second contre lui, deux éclats au pied
STONES = (((0.46, 0.40, 0.58), (-0.12, 0.05, 0.0), 21), ((0.38, 0.34, 0.36), (0.42, -0.14, -0.12), 5),
          ((0.20, 0.17, 0.15), (-0.55, -0.34, -0.26), 8), ((0.15, 0.13, 0.11), (0.22, -0.52, -0.28), 9))


def build():
    return [_stone(i, *stone) for i, stone in enumerate(STONES)]


def _stone(index, size, at, seed):
    stone = rock(f"bloc_{index}", size, flat_material("pierre"), count=26, jitter=0.24, dents=3, seed=seed)
    two_tone(stone, LIGHT, DARK, "pierre_nue", threshold=0.15, seed=seed, spread=0.05)
    stone.location = at
    stone.rotation_euler = (0.10 * index, -0.14 + 0.12 * index, index * 1.1)
    return stone
