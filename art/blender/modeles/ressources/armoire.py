"""Armoire métallique de boutique (pharmacie, frigo, casier) : deux portes, l'une entrouverte sur ses
étagères. Façade vers +x. 0,9 × 0,55 m, hauteur 2 m."""
from lowpoly.materials import flat_material
from lowpoly.shapes import bevel, box, cylinder

DEPTH, WIDTH, HEIGHT = 0.55, 0.9, 2.0


def build():
    steel, dark = flat_material("tole", (0.66, 0.70, 0.70)), flat_material("fond", (0.22, 0.25, 0.26))
    door, rust = flat_material("porte", (0.76, 0.79, 0.77)), flat_material("rouille", (0.46, 0.27, 0.17))
    parts = [box("fond", (0.04, WIDTH, HEIGHT), dark, location=(-DEPTH / 2 + 0.02, 0, HEIGHT / 2)),
             box("socle", (DEPTH, WIDTH, 0.10), rust, location=(0, 0, 0.05)),
             box("dessus", (DEPTH, WIDTH, 0.05), steel, location=(0, 0, HEIGHT - 0.025))]
    for side in (-1, 1):
        parts.append(box(f"cote_{side}", (DEPTH, 0.04, HEIGHT), steel, location=(0, side * (WIDTH / 2 - 0.02), HEIGHT / 2)))
    for i in range(3):
        parts.append(box(f"etagere_{i}", (DEPTH - 0.06, WIDTH - 0.08, 0.03), steel, location=(0, 0, 0.55 + 0.45 * i)))
    parts.append(box("porte_fermee", (0.04, WIDTH / 2 - 0.01, HEIGHT - 0.18), door, location=(DEPTH / 2 + 0.02, -WIDTH / 4, HEIGHT / 2 + 0.02)))
    parts.append(box("porte_ouverte", (WIDTH / 2 - 0.01, 0.04, HEIGHT - 0.18), door, rotation_deg=(0, 0, 18),
                     location=(DEPTH / 2 + 0.22, WIDTH / 2 + 0.05, HEIGHT / 2 + 0.02)))
    parts.append(box("poignee", (0.05, 0.04, 0.24), dark, location=(DEPTH / 2 + 0.06, -0.06, 1.05)))
    return [bevel(p, 0.008) or p for p in parts] + _contents()


def _contents():
    """Flacons et boîtes sur les étagères."""
    parts = []
    colors = [(0.82, 0.80, 0.70), (0.30, 0.50, 0.56), (0.70, 0.30, 0.22)]
    for i in range(9):
        shelf, place = divmod(i, 3)
        parts.append(cylinder(f"flacon_{i}", 0.05, 0.16 + 0.03 * (i % 2), flat_material(f"flacon_{i % 3}", colors[i % 3]),
                              vertices=8, location=(0.05, 0.08 + place * 0.13, 0.565 + shelf * 0.45 + 0.09)))
    return parts
