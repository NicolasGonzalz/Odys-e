"""Bidons vides : deux fûts de 200 L debout et un couché, rouillés, cerclés.

Stations-service, fermes, bords de route. Emprise ~2 m.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.shapes import cylinder

BARRELS = [  # (position, rotation, couleur)
    ((0.0, 0.0, 0.45), (0, 0, 0), (0.55, 0.28, 0.13)),
    ((0.65, 0.25, 0.45), (0, 0, 20), (0.25, 0.38, 0.30)),
    ((-0.2, 0.85, 0.3), (90, 0, 35), (0.55, 0.28, 0.13)),
]


def build():
    ring = flat_material("metal_sombre")
    parts = []
    for i, (at, rotation, color) in enumerate(BARRELS):
        parts.append(cylinder(f"fut_{i}", 0.3, 0.9, flat_material(f"fut_{i}", color), vertices=8,
                              location=at, rotation_deg=rotation))
        for k, shift in enumerate((-0.25, 0.25)):
            offset = [0.0, 0.0, 0.0]
            axis = 2 if rotation[0] == 0 else 1
            offset[axis] = shift
            if axis == 1:  # couché : l'axe du fût suit la rotation autour de z
                angle = math.radians(rotation[2])
                offset = [-shift * math.sin(angle), shift * math.cos(angle), 0.0]
            parts.append(cylinder(f"cercle_{i}_{k}", 0.315, 0.05, ring, vertices=8,
                                  location=(at[0] + offset[0], at[1] + offset[1], at[2] + offset[2]),
                                  rotation_deg=rotation))
    return parts
