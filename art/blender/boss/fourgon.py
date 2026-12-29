"""Le fourgon U-12 (zone 2) : un engin sans squelette, exporté en pièces que le jeu fait tourner.

    nice blender -b -t 8 --python art/blender/boss/fourgon.py

Lit art/blender/sources/boss/fourgon_anti_emeute.blend sans le modifier et écrit art/exports/boss/fourgon.glb :
« corps », « roue_0 » à « roue_3 » (axe y) et « tourelle » (axe z), chacune centrée sur son axe.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from couleurs import paint, simple_materials  # noqa: E402
from fourgon_moves import write_sheet  # noqa: E402

SOURCE = HERE.parent / "sources" / "boss" / "fourgon_anti_emeute.blend"
EXPORT = HERE.parents[1] / "exports" / "boss" / "fourgon.glb"
MOSS = ((0.075, 0.12, 0.025), 0.55)
STRIPE_M = 0.22

# Matière -> (couleur, usure 0 à 1, rugosité, métal, lumière).
COLORS = {
    "FG_acier": ((0.10, 0.11, 0.115), 0.9, 0.6, 0.2, 0.0),
    "FG_capteur": ((0.10, 0.70, 1.0), 0.0, 0.3, 0.0, 2.5),
    "FG_coeur_gaia": ((0.05, 0.85, 0.16), 0.0, 0.5, 0.0, 1.6),
    "FG_danger": ((0.45, 0.33, 0.02), 0.8, 0.75, 0.0, 0.0),
    "FG_danger_noir": ((0.02, 0.02, 0.02), 0.5, 0.75, 0.0, 0.0),
    "FG_feuille": ((0.05, 0.13, 0.02), 0.0, 0.8, 0.0, 0.0),
    "FG_gyro_bleu": ((0.03, 0.16, 1.0), 0.0, 0.3, 0.0, 3.0),
    "FG_gyro_eteint": ((0.15, 0.02, 0.02), 0.0, 0.5, 0.0, 0.0),
    "FG_gyro_rouge": ((1.0, 0.04, 0.03), 0.0, 0.3, 0.0, 3.0),
    "FG_liane": ((0.085, 0.065, 0.03), 0.0, 0.85, 0.0, 0.0),
    "FG_mousse": ((0.055, 0.10, 0.018), 0.0, 0.95, 0.0, 0.0),
    "FG_mousse_claire": ((0.11, 0.17, 0.03), 0.0, 0.95, 0.0, 0.0),
    "FG_mousse_sombre": ((0.028, 0.055, 0.012), 0.0, 0.95, 0.0, 0.0),
    "FG_pavillon": ((0.10, 0.115, 0.12), 0.6, 0.7, 0.0, 0.0),
    "FG_peinture_blanche": ((0.55, 0.56, 0.53), 0.7, 0.7, 0.0, 0.0),
    "FG_peinture_bleue": ((0.022, 0.048, 0.10), 0.8, 0.6, 0.0, 0.0),
    "FG_phare": ((1.0, 0.88, 0.62), 0.0, 0.3, 0.0, 3.0),
    "FG_pneu": ((0.018, 0.018, 0.018), 0.0, 0.92, 0.0, 0.0),
    "FG_racine": ((0.12, 0.085, 0.05), 0.2, 0.9, 0.0, 0.0),
    "FG_rouille": ((0.23, 0.085, 0.03), 0.4, 0.9, 0.0, 0.0),
    "FG_trou": ((0.006, 0.007, 0.006), 0.0, 0.95, 0.0, 0.0),
    "FG_vitre": ((0.03, 0.045, 0.04), 0.0, 0.2, 0.0, 0.0),
    "FG_vitre_habitee": ((0.02, 0.22, 0.07), 0.0, 0.3, 0.0, 0.25),
}

WHEEL = re.compile(r"FG_(?:pneu|jante|moyeu|jante_creux|jante_ecrous)_(\d)$")
TURRET = re.compile(r"FG_(?:tourelle|tourelle_tete|lance|lance_buse|projecteur_tourelle|projecteur_verre)$")


def parts_of_van():
    """{pièce: [objets]}, une fois les courbes et les textes changés en maillages."""
    groups = {}
    for obj in [o for o in bpy.data.objects if o.name.startswith("FG_") and o.type in ("MESH", "CURVE", "FONT")]:
        wheel = WHEEL.match(obj.name)
        name = f"roue_{wheel.group(1)}" if wheel else "tourelle" if TURRET.match(obj.name) else "corps"
        groups.setdefault(name, []).append(obj)
    return groups


def to_meshes(objects):
    """Fige modificateurs, courbes et textes, objet par objet."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in objects:
        mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph))
        mesh.transform(obj.matrix_world)
        flat = bpy.data.objects.new(obj.name + "_fige", mesh)
        bpy.context.scene.collection.objects.link(flat)
        yield flat


def merge(name, meshes, pivot):
    """Une seule pièce, centrée sur son axe."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    piece = bpy.context.view_layer.objects.active
    piece.name = name
    piece.data.transform(piece.matrix_world)
    piece.matrix_world.identity()
    return piece, pivot


def stripe(ram):
    """Découpe le bélier en bandes jaunes et noires, à 45 degrés."""
    black = bpy.data.materials.new("FG_danger_noir")
    ram.data.materials.append(black)
    dark = len(ram.data.materials) - 1
    across = Vector((0, 1, 1)).normalized()
    mesh = bmesh.new()
    mesh.from_mesh(ram.data)
    reach = [v.co.dot(across) for v in mesh.verts]
    at = min(reach)
    while at < max(reach):
        everything = mesh.verts[:] + mesh.edges[:] + mesh.faces[:]
        bmesh.ops.bisect_plane(mesh, geom=everything, plane_co=across * at, plane_no=across)
        at += STRIPE_M
    for face in mesh.faces:
        if int((face.calc_center_median().dot(across) - min(reach)) / STRIPE_M) % 2:
            face.material_index = dark
    mesh.to_mesh(ram.data)
    mesh.free()


def build():
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    groups = parts_of_van()
    pivots = {f"roue_{n}": bpy.data.objects[f"FG_moyeu_{n}"].matrix_world.translation.copy() for n in range(4)}
    for pivot in pivots.values():
        pivot.y *= 1.0 / 1.28  # le milieu du pneu plutôt que le bout du moyeu
    pivots["tourelle"] = bpy.data.objects["FG_tourelle"].matrix_world.translation.copy()

    pieces = []
    for name, objects in sorted(groups.items()):
        meshes = list(to_meshes(objects))
        for ram in [m for m in meshes if m.name.startswith("FG_belier_fige")]:
            stripe(ram)
        pieces.append(merge(name, meshes, pivots.get(name, Vector())))
    for obj in [o for o in bpy.data.objects if o not in [piece for piece, _ in pieces]]:
        bpy.data.objects.remove(obj)
    simple_materials(COLORS)
    for piece, pivot in pieces:
        paint(piece, COLORS, 4.0, MOSS)
        piece.data.transform(piece.matrix_world.Translation(-pivot))
        piece.location = pivot
    return [piece for piece, _ in pieces]


def main():
    pieces = build()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(EXPORT), export_format="GLB", use_selection=True, export_animations=False, export_vertex_color="ACTIVE")
    write_sheet()
    print("fourgon :", {piece.name: len(piece.data.polygons) for piece in pieces})


if __name__ == "__main__":
    main()
