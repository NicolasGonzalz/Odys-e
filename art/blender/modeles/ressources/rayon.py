"""Rayon de magasin : montants d'acier, quatre tablettes, boîtes et bocaux restants, une tablette
décrochée. Façade vers +x. 1,2 × 0,5 m, hauteur 1,9 m."""
import random

from lowpoly.materials import flat_material
from lowpoly.shapes import box, cylinder

DEPTH, WIDTH, HEIGHT = 0.5, 1.2, 1.9
COLORS = [(0.72, 0.24, 0.17), (0.84, 0.66, 0.24), (0.32, 0.48, 0.36), (0.78, 0.76, 0.68)]


def build():
    return frame() + _goods()


def frame():
    steel, board = flat_material("montant", (0.36, 0.38, 0.40)), flat_material("tablette", (0.72, 0.70, 0.64))
    parts = [box("dos", (0.03, WIDTH, HEIGHT), flat_material("dos", (0.50, 0.50, 0.47)), location=(-DEPTH / 2, 0, HEIGHT / 2))]
    for x in (-DEPTH / 2, DEPTH / 2):
        for y in (-WIDTH / 2, WIDTH / 2):
            parts.append(box("montant", (0.05, 0.05, HEIGHT), steel, location=(x, y, HEIGHT / 2)))
    for i in range(4):
        fallen = i == 2
        parts.append(box(f"tablette_{i}", (DEPTH, WIDTH, 0.035), board, location=(0, 0, 0.16 + i * 0.5),
                         rotation_deg=(9 if fallen else 0, 0, 0)))
    return parts


def _goods():
    rng = random.Random(5)
    parts = []
    for shelf in (0, 1, 3):
        for k in range(5):
            if rng.random() < 0.25:
                continue
            color = rng.randrange(4)
            material = flat_material(f"article_{color}", COLORS[color])
            at = (rng.uniform(-0.05, 0.12), -0.46 + k * 0.22, 0.18 + shelf * 0.5)
            if rng.random() < 0.6:
                parts.append(cylinder("boite", 0.07, 0.18, material, vertices=10, location=(at[0], at[1], at[2] + 0.09)))
            else:
                parts.append(box("carton", (0.16, 0.16, 0.26), material, location=(at[0], at[1], at[2] + 0.13)))
    return parts
