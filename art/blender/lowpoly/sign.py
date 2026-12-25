"""Enseignes : un panneau au-dessus de la vitrine, son texte en relief, et un caisson en drapeau qu'on
voit de loin dans la rue. La façade regarde +x."""
import math

import bmesh
import bpy

from .materials import flat_material
from .shapes import box, cylinder

LETTER_DEPTH = 0.04


def lettering(text, size, color, location):
    """Texte en relief tourné vers +x, centré sur `location`."""
    curve = bpy.data.curves.new(f"texte_{text}", "FONT")
    curve.body, curve.size, curve.extrude = text, size, LETTER_DEPTH
    curve.align_x, curve.align_y, curve.resolution_u = "CENTER", "CENTER", 2
    source = bpy.data.objects.new("texte", curve)
    bpy.context.scene.collection.objects.link(source)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(source.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(source)
    _weld(mesh)
    letters = bpy.data.objects.new(f"lettres_{text}", mesh)
    letters.data.materials.clear()
    letters.data.materials.append(flat_material("lettres", color))
    letters.location, letters.rotation_euler = location, (math.pi / 2, 0, math.pi / 2)
    bpy.context.scene.collection.objects.link(letters)
    return letters


def _weld(mesh):
    """Soude les faces avant aux tranches : sans cela, chaque lettre peut se retourner et disparaître."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bm.to_mesh(mesh)
    bm.free()


def shop_sign(text, icon, board, ink, front_x, z, width, y=0.0):
    """Panneau écrit au-dessus de la vitrine, et caisson à l'icône au bout de la façade."""
    plate = flat_material("panneau", board)
    edge = flat_material("panneau_bord", tuple(c * 0.55 for c in board))
    size = min(0.72, 1.45 * width / len(text) * 0.95)
    return [box("panneau_bord", (0.10, width + 0.16, 1.06), edge, location=(front_x + 0.05, y, z)),
            box("panneau", (0.14, width, 0.90), plate, location=(front_x + 0.08, y, z)),
            lettering(text, size, ink, (front_x + 0.16, y, z)),
            *_flag(icon, plate, edge, flat_material("lettres", ink), front_x, y + width / 2 + 0.35, z + 1.5)]


def _flag(icon, plate, edge, ink, x, y, z):
    """Caisson perpendiculaire à la façade, lisible des deux sens de la rue."""
    center = x + 0.95
    return [box("potence", (1.75, 0.07, 0.07), edge, location=(x + 0.07, y, z + 0.72)),
            box("caisson_bord", (1.36, 0.20, 1.36), edge, location=(center, y, z)),
            box("caisson", (1.22, 0.26, 1.22), plate, location=(center, y, z)),
            *ICONS[icon](center, y, z, ink)]


def _cross(x, y, z, ink):
    return [box("croix_v", (0.30, 0.36, 0.92), ink, location=(x, y, z)),
            box("croix_h", (0.92, 0.36, 0.30), ink, location=(x, y, z))]


def _bottle(x, y, z, ink):
    """Une boîte de conserve et une bouteille."""
    return [cylinder("icone_boite", 0.22, 0.44, ink, vertices=12, location=(x - 0.26, y, z - 0.16)),
            cylinder("icone_bouteille", 0.17, 0.56, ink, vertices=12, location=(x + 0.24, y, z - 0.10)),
            cylinder("icone_goulot", 0.07, 0.34, ink, vertices=8, location=(x + 0.24, y, z + 0.30))]


def _hammer(x, y, z, ink):
    return [box("icone_manche", (0.13, 0.34, 0.90), ink, location=(x, y, z - 0.05), rotation_deg=(0, 35, 0)),
            box("icone_tete", (0.60, 0.36, 0.22), ink, location=(x + 0.24, y, z + 0.32), rotation_deg=(0, 35, 0))]


def _shield(x, y, z, ink):
    return [box("icone_ecu", (0.66, 0.34, 0.46), ink, location=(x, y, z + 0.18)),
            box("icone_pointe", (0.467, 0.34, 0.467), ink, location=(x, y, z - 0.05), rotation_deg=(0, 45, 0))]


ICONS = {"cross": _cross, "food": _bottle, "hammer": _hammer, "shield": _shield}
