"""Panneau routier penché : poteau gris et triangle de danger délavé.

Bord des routes. Hauteur ~2,4 m.
"""
from lowpoly.materials import flat_material
from lowpoly.shapes import box, cylinder


def build():
    pole = cylinder("poteau", 0.04, 2.2, flat_material("metal"), vertices=5, location=(0.1, 0, 1.1),
                    rotation_deg=(0, 6, 0))
    frame = cylinder("triangle", 0.55, 0.05, flat_material("panneau_bord", (0.70, 0.25, 0.20)),
                     vertices=3, location=(0.24, -0.05, 2.25), rotation_deg=(90, 6, 90))
    face = cylinder("face", 0.42, 0.06, flat_material("panneau_fond", (0.85, 0.82, 0.72)),
                    vertices=3, location=(0.24, -0.06, 2.25), rotation_deg=(90, 6, 90))
    mark = box("signe", (0.05, 0.07, 0.25), flat_material("metal_sombre"), location=(0.24, -0.1, 2.22))
    return [pole, frame, face, mark]
