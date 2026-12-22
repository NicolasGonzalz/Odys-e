"""Gourde : l'eau, et donc la soif (docs/VISION.md, survie). Se remplit aux points d'eau.

D'après l'icône de l'interface (Gemini) : gourde militaire en plastique vert olive, large et
épaisse, flancs droits aux arêtes coupées, épaules en pente vers un goulot court, gros bouchon
brun-olive, anse qui part du bouchon et redescend sur l'épaule droite. Vert clair en haut, plus
foncé en bas. Sans contour noir, comme l'icône. 0,13 × 0,075 m, 0,19 m de haut.
"""
import bmesh
import bpy

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import bevel, cylinder

ICON = True
OUTLINE = False
VIEW = (-0.45, -1.0, 0.4)

HALF_X, HALF_Y = 0.065, 0.0375
SIDE_TOP = 0.11                   # haut des flancs droits
SHOULDER_TOP = 0.145              # haut des épaules (sous le goulot)
GREEN_LIGHT = (0.62, 0.69, 0.44)
GREEN = (0.53, 0.60, 0.37)
GREEN_DARK = (0.43, 0.50, 0.30)
CAP = (0.38, 0.35, 0.26)


def _ring(half_x, half_y, z, corner=0.3):
    """Rectangle aux coins coupés (8 sommets) à la hauteur z."""
    cx, cy = half_x * (1 - corner), half_y * (1 - corner)
    return [(half_x, cy, z), (cx, half_y, z), (-cx, half_y, z), (-half_x, cy, z),
            (-half_x, -cy, z), (-cx, -half_y, z), (cx, -half_y, z), (half_x, -cy, z)]


def _body():
    bm = bmesh.new()
    for x, y, z in (_ring(HALF_X * 0.97, HALF_Y * 0.97, 0.0) + _ring(HALF_X, HALF_Y, 0.008)
                    + _ring(HALF_X, HALF_Y, SIDE_TOP) + _ring(0.03, 0.022, SHOULDER_TOP, 0.4)):
        bm.verts.new((x, y, z))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=0.02, verts=bm.verts[:], edges=bm.edges[:])
    mesh = bpy.data.meshes.new("gourde")
    bm.to_mesh(mesh)
    bm.free()
    body = bpy.data.objects.new("gourde", mesh)
    bpy.context.scene.collection.objects.link(body)
    for name, color in (("gourde_haut", GREEN_LIGHT), ("gourde_milieu", GREEN),
                        ("gourde_bas", GREEN_DARK)):
        body.data.materials.append(flat_material(name, color))
    for polygon in body.data.polygons:  # vert clair en haut, foncé en bas
        z = polygon.center.z
        polygon.material_index = 0 if z > SIDE_TOP - 0.01 else 1 if z > 0.05 else 2
    return bevel(body, 0.006, segments=2)


def _cap():
    neck = cylinder("goulot", 0.02, 0.014, flat_material("gourde_goulot", GREEN_DARK),
                    vertices=10, location=(0, 0, SHOULDER_TOP + 0.005))
    cap = cylinder("bouchon", 0.029, 0.024, flat_material("gourde_bouchon", CAP), vertices=10,
                   location=(0, 0, SHOULDER_TOP + 0.022))
    return [neck, bevel(cap, 0.004, segments=2)]


def _handle():
    """Anse : du bouchon, elle sort vers la droite, puis redescend se poser sur l'épaule."""
    z = SHOULDER_TOP
    points = [(0.022, 0, z + 0.03), (0.04, 0, z + 0.037), (0.058, 0, z + 0.033),
              (0.07, 0, z + 0.019), (0.074, 0, z + 0.001), (0.071, 0, z - 0.016),
              (0.064, 0, z - 0.03)]
    return [tube("anse", points, [0.006] + [0.0065] * 5 + [0.006],
                 flat_material("gourde_anse", GREEN), sides=8)]


def build():
    return [_body()] + _cap() + _handle()
