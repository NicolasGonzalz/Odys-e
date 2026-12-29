"""Clôture de bois cassée : quatre piquets, deux lisses, l'une tombée au sol.

Fermes et prairies. Longueur ~4,5 m.
"""
from lowpoly.materials import flat_material
from lowpoly.shapes import box, cylinder

POSTS = [-2.1, -0.7, 0.7, 2.1]


def build():
    wood = flat_material("bois")
    parts = [cylinder(f"piquet_{i}", 0.07, 1.2 - 0.1 * (i % 2), wood, vertices=5,
                      location=(x, 0, 0.6), rotation_deg=(0, (i - 1.5) * 3, 0))
             for i, x in enumerate(POSTS)]
    rail = box("lisse_haute", (4.4, 0.05, 0.12), wood, location=(0, 0.07, 1.0))
    middle = box("lisse_basse", (2.0, 0.05, 0.12), wood, location=(-1.2, 0.07, 0.55),
                 rotation_deg=(4, 0, 0))
    fallen = box("lisse_tombee", (2.6, 0.12, 0.05), flat_material("bois_sombre"),
                 location=(0.8, 0.35, 0.03), rotation_deg=(0, 0, 17))
    return [*parts, rail, middle, fallen]
