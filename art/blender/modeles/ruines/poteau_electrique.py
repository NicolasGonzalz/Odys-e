"""Poteau électrique en bois, penché, avec sa traverse et ses isolateurs ; plus de câbles.

Le long des routes et des rails. Hauteur ~8 m.
"""
from lowpoly.materials import flat_material
from lowpoly.shapes import box, cylinder

TILT_DEG = 7


def build():
    wood = flat_material("bois_sombre")
    pole = cylinder("poteau", 0.16, 8.0, wood, vertices=6, location=(0.49, 0, 4.0),
                    rotation_deg=(0, TILT_DEG, 0), radius_top=0.11)
    bar = box("traverse", (0.14, 1.6, 0.14), wood, location=(0.93, 0, 7.2), rotation_deg=(0, TILT_DEG, 0))
    ceramic = flat_material("isolateur", (0.80, 0.82, 0.78))
    insulators = [cylinder(f"isolateur_{i}", 0.05, 0.16, ceramic, vertices=5,
                           location=(0.95, y, 7.36), rotation_deg=(0, TILT_DEG, 0))
                  for i, y in enumerate((-0.65, 0.0, 0.65))]
    return [pole, bar, *insulators]
