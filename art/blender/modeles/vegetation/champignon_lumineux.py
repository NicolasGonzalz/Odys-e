"""Champignons lumineux : une touffe de chapeaux violets et turquoise qui luisent. Hauteur ~0,6 m.

Référence : art/concepts/decors/flore-gaia-industriel-neige.jpg.
"""
from mathutils import Vector

from lowpoly.marsh_flora import polar, stem
from lowpoly.materials import flat_material
from lowpoly.shapes import blob, cone

OUTLINE = False
CAPS = ((0.00, 0.0, 0.50, 0.22, 0), (0.24, 0.6, 0.30, 0.14, 0), (0.22, 2.5, 0.24, 0.11, 1), (0.27, 4.0, 0.34, 0.13, 0), (0.38, 5.2, 0.18, 0.09, 1))


def build():
    glows = [flat_material("chapeau_violet", (0.70, 0.36, 1.0), emission=0.65), flat_material("chapeau_turquoise", (0.38, 0.95, 0.82), emission=0.65)]
    foot, dots = flat_material("pied_pale", (0.74, 0.72, 0.80)), flat_material("points_clairs", (0.95, 0.88, 1.0), emission=0.65)
    parts = []
    for i, (reach, angle, height, size, tint) in enumerate(CAPS):
        root = polar(angle, reach)
        top = root + polar(angle, 0.05, height)
        parts += [stem(f"pied_{i}", root, top, size * 0.24, foot, lean=0.02),
                  cone(f"bord_{i}", size, size * 0.35, glows[tint], vertices=9, location=top + Vector((0, 0, size * 0.08))),
                  blob(f"chapeau_{i}", size * 0.80, glows[tint], subdivisions=1, scale=(1, 1, 0.75), location=top + Vector((0, 0, size * 0.18)))]
        for k in range(3 if size > 0.12 else 0):
            parts.append(blob(f"point_{i}_{k}", size * 0.13, dots, location=top + polar(k * 2.1 + i, size * 0.5, size * 0.62)))
    return parts
