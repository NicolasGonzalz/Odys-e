"""Décharge : des pneus empilés, une tôle ondulée pliée et un capot. 2,6 m de large.
Référence : art/concepts/decors/flore-gaia-industriel-neige.jpg."""
import math

import bpy
from mathutils import Matrix, Vector

from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

CENTERED = False
OUTLINE = False
AROUND, SECTION = 14, 6
# (x, y, z, inclinaison autour de x, autour de y)
TYRES = ((0, 0, 0.16, 0, 0), (0.05, 0.06, 0.46, 3, 0), (-0.04, 0.02, 0.76, 0, 5), (0.95, 0.35, 0.16, 0, 0), (0.92, 0.30, 0.46, 0, -6),
         (-0.55, 0.92, 0.17, 0, 0), (0.42, -0.72, 0.40, 62, 0), (-0.85, -0.30, 0.38, 0, -58))


def build():
    rubber = [flat_material("pneu", (0.13, 0.13, 0.14)), flat_material("pneu_gris", (0.19, 0.18, 0.18))]
    return [_tyre(k, spot, rubber[k % 2]) for k, spot in enumerate(TYRES)] + [_sheet()]


def _tyre(index, spot, rubber):
    x, y, z, roll, pitch = spot
    bpy.ops.mesh.primitive_torus_add(major_segments=AROUND, minor_segments=SECTION, major_radius=0.34, minor_radius=0.15)
    tyre = bpy.context.active_object
    tyre.name = f"pneu_{index}"
    tyre.data.materials.append(rubber)
    tyre.data.transform(Matrix.Scale(1.05, 4, UP))
    tyre.location, tyre.rotation_euler = (x, y, z), (math.radians(roll), math.radians(pitch), index * 0.7)
    return tyre


def _sheet():
    """Une tôle ondulée posée en travers du tas."""
    quads, metals = Quads(), [flat_material("tole_grise", (0.45, 0.46, 0.47)), flat_material("rouille", (0.50, 0.27, 0.16))]
    at = lambda i, j: Vector((1.05 + i * 0.13, -1.0 + j * 0.9, 0.62 - i * 0.075 + (0.05 if i % 2 else 0) + 0.12 * j))  # noqa: E731
    for i in range(9):
        for j in range(2):
            corners = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            normal = (corners[1] - corners[0]).cross(corners[3] - corners[0]).normalized()
            quads.face(corners, normal, metals[1 if (i, j) in {(3, 0), (4, 0), (4, 1), (7, 1), (8, 1)} else 0])
            quads.face([p - UP * 0.03 for p in corners[::-1]], -normal, metals[1])
    return quads.build("tole")
