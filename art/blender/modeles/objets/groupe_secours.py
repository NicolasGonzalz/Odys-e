"""Le groupe de secours de l'Abri : un vieux moteur à bois sur son châssis, sa courroie rompue. Il regarde +x. 2,4 m de large."""
import math

from mathutils import Vector

from lowpoly.grand_bunker.colors import palette
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads
from lowpoly.shapes import cylinder

OUTLINE = False
VIEW = (1.0, 0.5, 0.45)
AXES = ((1, 0, 0), (0, 1, 0), UP)
GREEN = (0.27, 0.40, 0.33)


def build():
    c, quads = palette(), Quads()
    paint = flat_material("groupe_vert", GREEN)
    for x in (-0.38, 0.38):
        quads.box((x, 0, 0.07), AXES, (0.14, 2.4, 0.14), c["iron_dark"])
    for y in (-1.0, 0.0, 1.0):
        quads.box((0, y, 0.12), AXES, (0.8, 0.14, 0.08), c["iron_dark"])
    quads.box((0, -0.62, 0.62), AXES, (0.7, 0.95, 0.95), paint)                         # le foyer
    quads.box((0.36, -0.62, 0.5), AXES, (0.05, 0.6, 0.45), c["iron_dark"])
    quads.box((0.39, -0.62, 0.5), AXES, (0.04, 0.5, 0.35), c["black"])
    quads.box((0.42, -0.40, 0.5), AXES, (0.06, 0.05, 0.2), c["yellow"])
    quads.box((0, 0.34, 0.5), AXES, (0.62, 0.72, 0.7), paint)                           # l'alternateur
    for k in range(5):
        quads.box((0, 0.10 + 0.12 * k, 0.88), AXES, (0.56, 0.05, 0.08), c["iron_dark"])
    _panel(quads, c)
    parts = [quads.build("groupe")]
    parts.append(cylinder("cheminee", 0.10, 1.5, c["rust"], vertices=8, location=(-0.12, -0.75, 1.8)))        # la fumée part dans le mur
    parts.append(cylinder("coude", 0.115, 0.95, c["rust_dark"], vertices=8, location=(-0.48, -0.75, 2.5), rotation_deg=(0, 90, 0)))
    for y, z, radius in ((-0.30, 0.95, 0.24), (0.34, 0.62, 0.16)):                      # les deux poulies, sans courroie
        parts.append(cylinder(f"poulie_{y}", radius, 0.09, c["iron"], vertices=12, location=(0.41, y, z), rotation_deg=(0, 90, 0)))
        parts.append(cylinder(f"moyeu_{y}", radius * 0.3, 0.13, c["steel"], vertices=8, location=(0.41, y, z), rotation_deg=(0, 90, 0)))
    return parts


def _panel(quads, c):
    """L'armoire du disjoncteur, au bout : manette baissée, cadrans, câbles vers le mur."""
    quads.box((-0.08, 1.02, 0.85), AXES, (0.42, 0.55, 1.4), c["iron"])
    quads.box((0.14, 1.02, 1.0), AXES, (0.03, 0.45, 0.9), c["iron_dark"])
    for y in (0.90, 1.14):
        quads.box((0.165, y, 1.32), AXES, (0.03, 0.15, 0.15), c["paper"])
        quads.box((0.185, y, 1.33), (Vector((1, 0, 0)), Vector((0, math.cos(0.7), math.sin(0.7))), Vector((0, -math.sin(0.7), math.cos(0.7)))), (0.01, 0.02, 0.11), c["red"])
    quads.box((0.19, 1.02, 0.95), AXES, (0.08, 0.10, 0.26), c["black"])
    quads.beam((0.22, 1.02, 0.92), (0.36, 1.02, 0.72), 0.05, c["yellow"])
    for k in range(3):
        quads.beam((-0.2, 0.88 + 0.14 * k, 1.5), (-0.2, 0.88 + 0.14 * k, 2.02), 0.05, c["black"])
        quads.beam((-0.18, 0.88 + 0.14 * k, 2.0), (-0.9, 0.88 + 0.14 * k, 2.0), 0.05, c["black"])
