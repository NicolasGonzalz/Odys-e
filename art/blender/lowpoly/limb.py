"""Membres taillés par plans : une suite de tranches carrées aux angles cassés, orientées à la main.
Ni cube ni tube : c'est le dessin des mains et des visages sur les planches de personnages."""
from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Vector

BEVEL = 0.48  # part du côté qui reste plate


@dataclass
class Slice:
    at: tuple          # centre
    height: float      # demi-taille le long de `up`
    width: float       # demi-taille perpendiculaire
    material: int = 0  # du tronçon qui part d'ici


def limb(name, slices, up, materials, bevel=BEVEL):
    """Relie les tranches ; `up` : direction (à peu près) de leur hauteur."""
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in _corners(slices, i, Vector(up), bevel)] for i in range(len(slices))]
    for i in range(len(rings) - 1):
        for k in range(8):
            n = (k + 1) % 8
            face = bm.faces.new((rings[i][k], rings[i][n], rings[i + 1][n], rings[i + 1][k]))
            face.material_index = slices[i].material
    bm.faces.new(rings[0][::-1]).material_index = slices[0].material
    bm.faces.new(rings[-1]).material_index = slices[-1].material
    return link(name, bm, materials)


def _corners(slices, i, up, bevel):
    before, after = Vector(slices[max(0, i - 1)].at), Vector(slices[min(len(slices) - 1, i + 1)].at)
    along = (after - before).normalized()
    up = (up - along * up.dot(along)).normalized()
    side = along.cross(up)
    spec = slices[i]
    corners = ((1, bevel), (bevel, 1), (-bevel, 1), (-1, bevel), (-1, -bevel), (-bevel, -1), (bevel, -1), (1, -bevel))
    return [Vector(spec.at) + side * a * spec.width + up * b * spec.height for a, b in corners]


def link(name, bm, materials):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for material in materials:
        mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
