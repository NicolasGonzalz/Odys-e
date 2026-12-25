"""Anime la faune et l'exporte pour le jeu, sans toucher aux .blend.

    nice blender -b -t 4 --python art/blender/faune/build.py -- cerf loup      (sans nom : tous)

Lit art/blender/sources/faune/<espèce>.blend ; écrit art/exports/faune/<espèce>.glb (corps, squelette, mouvements ; pour
les oiseaux, deux jeux d'ailes) et <espèce>.json (durées, boucles, vitesses au sol, instants des pas, coups et cris).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "mouvements")]
EXPORTS = HERE.parents[1] / "exports" / "faune"

import bpy  # noqa: E402

from clip import FPS  # noqa: E402
from courbes import write_action  # noqa: E402
from especes import ESPECES, VARIANTES  # noqa: E402
from oiseau import AILES, Oiseau  # noqa: E402
from squelette import Bird, Quadruped  # noqa: E402

GLOW = "faune_lueur"


def load(name, prefix, tints):
    """Le squelette et ses maillages : « corps », et pour un oiseau « ailes_pliees » et « ailes_ouvertes »."""
    bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / "sources" / "faune" / f"{name}.blend"))
    rig = bpy.data.objects[prefix + "_squelette"]
    groups = {}
    for obj in [o for o in bpy.data.objects if o.type == "MESH"]:
        kind = next((wings for wings in ("ailes_pliees", "ailes_ouvertes") if wings in obj.name), "corps")
        groups.setdefault(kind, []).append(obj)
    colors = {m.name: _color_of(m) for m in bpy.data.materials if m.node_tree}
    for tint, color in tints.items():
        colors[f"{prefix}_{tint}"] = (color, 0.0)
    for kind, parts in groups.items():
        paint(join(parts, kind), colors)
    rig.name = "squelette"
    return rig


def join(parts, name):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.hide_render = False
        obj.hide_set(False)
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    parts[0].name = name
    return parts[0]


def _color_of(material):
    """(couleur, lumière) de la matière d'origine."""
    shader = next((n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if shader is None:
        return (0.5, 0.5, 0.5), 0.0
    light = shader.inputs["Emission Strength"].default_value
    return tuple(shader.inputs["Emission Color" if light > 0 else "Base Color"].default_value[:3]), light


def paint(obj, colors):
    """Les teintes passent dans les sommets : une seule matière à dessiner (deux s'il luit)."""
    mesh = obj.data
    names = [slot.material.name for slot in obj.material_slots]
    values, glowing = [0.0] * (4 * len(mesh.loops)), []
    for face in mesh.polygons:
        color, light = colors[names[face.material_index]]
        glowing.append(1 if light > 0 else 0)
        for loop in face.loop_indices:
            values[4 * loop:4 * loop + 4] = (*color, 1.0)
    mesh.color_attributes.new("Couleur", "FLOAT_COLOR", "CORNER").data.foreach_set("color", values)
    mesh.materials.clear()
    mesh.materials.append(_material("faune", 0.0))
    if any(glowing):
        mesh.materials.append(_material(GLOW, 1.5))
    mesh.polygons.foreach_set("material_index", glowing)


def _material(name, light):
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    out, shader, color = (tree.nodes.new(kind) for kind in ("ShaderNodeOutputMaterial", "ShaderNodeBsdfPrincipled", "ShaderNodeVertexColor"))
    color.layer_name = "Couleur"
    tree.links.new(shader.outputs[0], out.inputs[0])
    tree.links.new(color.outputs[0], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.9
    if light:
        shader.inputs["Emission Color"].default_value = (0.08, 0.90, 0.22, 1)
        shader.inputs["Emission Strength"].default_value = light
    return material


def animate(rig, clips, body):
    bpy.context.scene.render.fps = FPS
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    animation = rig.animation_data_create()
    for clip in clips:
        animation.action, slot = write_action(rig, clip, body, step=1 if clip.seconds < 1.3 else 2)
        animation.action_slot = slot


def export(name, clips):
    EXPORTS.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.data.objects:
        if obj.name in ("squelette", "corps", "ailes_pliees", "ailes_ouvertes"):
            obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(EXPORTS / f"{name}.glb"), export_format="GLB", use_selection=True, export_apply=False, export_animation_mode="ACTIONS",
                              export_force_sampling=False, export_optimize_animation_size=True, export_vertex_color="ACTIVE")
    sheet = {clip.name: {"seconds": clip.seconds, "loop": clip.loop, "speed": clip.speed, "events": clip.events} for clip in clips}
    for move, wings in AILES.items():
        if move in sheet:
            sheet[move]["wings"] = wings
    (EXPORTS / f"{name}.json").write_text(json.dumps(sheet, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def prepare(name):
    """Le squelette d'une espèce, animé ; et ses mouvements."""
    model, tints = VARIANTES.get(name, (name, {}))
    prefix, family, spec = ESPECES[model]
    rig = load(model, prefix, tints)
    body = (Bird if family is Oiseau else Quadruped)(rig)
    clips = family(spec, body).clips()
    animate(rig, clips, body)
    return rig, clips


def main():
    names = sys.argv[sys.argv.index("--") + 1:] or [*ESPECES, *VARIANTES]
    for name in names:
        rig, clips = prepare(name)
        export(name, clips)
        speeds = ", ".join(f"{c.name} {c.speed} m/s" for c in clips if c.speed)
        print(f"[faune] {name} : {len(rig.data.bones)} os, {len(clips)} mouvements ({speeds})", flush=True)


if __name__ == "__main__":
    main()
