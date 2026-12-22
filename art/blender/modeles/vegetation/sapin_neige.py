"""Sapin enneigé : le sapin de la montagne, étages pâles chargés de neige.

Hauteur ~7 m.
"""
from lowpoly.materials import flat_material
from lowpoly.shapes import cone, cylinder, roughen

TIERS = [  # (rayon, hauteur, altitude du centre) de chaque étage, en mètres
    (2.0, 2.6, 2.4),
    (1.6, 2.2, 3.6),
    (1.15, 1.9, 4.7),
    (0.7, 1.6, 5.7),
]


def build():
    trunk = cylinder("tronc", 0.22, 2.0, flat_material("bois_sombre"), vertices=6,
                     location=(0, 0, 1.0), radius_top=0.16)
    needles = flat_material("feuillage_sombre")
    snow = flat_material("neige", (0.90, 0.94, 0.97))
    parts = [trunk]
    for index, (radius, height, z) in enumerate(TIERS):
        parts.append(roughen(cone(f"etage_{index}", radius, height, needles, vertices=7,
                                  location=(0, 0, z), rotation_deg=(0, 0, index * 23)),
                             0.06, seed=index))
        parts.append(cone(f"neige_{index}", radius * 0.75, height * 0.5, snow, vertices=7,
                          location=(0, 0, z + height * 0.3), rotation_deg=(0, 0, index * 23)))
    return parts
