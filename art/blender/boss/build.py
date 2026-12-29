"""Anime un boss et l'exporte pour le jeu, sans toucher à son .blend.

    nice blender -b -t 8 --python art/blender/boss/build.py -- sentinelle

Lit art/blender/sources/boss/<source>.blend et <boss>.py (os ajoutés, couleurs, mouvements), écrit
art/exports/boss/<boss>.glb et <boss>.json (durées, boucles, vitesses, instants des coups et des sons).
"""
import importlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "mouvements"), str(HERE.parent)]
EXPORTS = HERE.parents[1] / "exports" / "boss"

import bpy  # noqa: E402

from clip import FPS  # noqa: E402
from courbes import write_action  # noqa: E402
from pose import Body  # noqa: E402
from lowpoly.overlap import separate_overlaps  # noqa: E402
from recoller import attach_loose  # noqa: E402
from couleurs import SNOW, paint, simple_materials  # noqa: E402


def load(boss):
    """Le modèle animé (une seule pièce) et son squelette."""
    bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / "sources" / "boss" / f"{boss.SOURCE}.blend"))
    rig = bpy.data.objects[boss.RIG]
    add_bones(rig, boss.EXTRA_BONES)
    parts = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and any(m.type == "ARMATURE" for m in o.modifiers)]
    model = join(parts)
    print(f"pièces recollées : {attach_loose(model)}, faces écartées : {separate_overlaps(model)}")
    keep = {model, rig}
    for obj in [o for o in bpy.data.objects if o not in keep]:
        bpy.data.objects.remove(obj)
    model.name, rig.name = "corps", "squelette"
    return model, rig


def add_bones(rig, extra):
    """Des os de plus, et les pièces rigides qu'ils portent."""
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (hinge, parent, _parts) in extra.items():
        bone = rig.data.edit_bones.new(name)
        bone.head, bone.tail = hinge, (hinge[0], hinge[1] + 0.4, hinge[2])
        bone.parent = rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for name, (_hinge, _parent, parts) in extra.items():
        for part in parts:
            obj = bpy.data.objects[part]
            obj.vertex_groups.clear()
            obj.vertex_groups.new(name=name).add(range(len(obj.data.vertices)), 1.0, "REPLACE")


def join(parts):
    """Fige les modificateurs (sauf le squelette) et réunit les pièces."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        bpy.context.view_layer.objects.active = obj
        for modifier in list(obj.modifiers):
            if modifier.type != "ARMATURE":
                _freeze(obj, modifier)
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return bpy.context.view_layer.objects.active


def _freeze(obj, modifier):
    try:
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    except RuntimeError:  # sans effet dans le modèle (Blender le dit « désactivé »)
        print(f"modificateur ignoré : {obj.name} / {modifier.name} ({modifier.type})")
        obj.modifiers.remove(modifier)


def animate(rig, clips, make_body):
    """Une action par mouvement."""
    bpy.context.scene.render.fps = FPS
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    body = make_body(rig)
    animation = rig.animation_data_create()
    for clip in clips:
        animation.action, slot = write_action(rig, clip, body)
        animation.action_slot = slot


def export(boss, name):
    EXPORTS.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(EXPORTS / f"{name}.glb"), export_format="GLB", use_selection=True, export_apply=False,
                              export_animation_mode="ACTIONS", export_force_sampling=False, export_optimize_animation_size=True, export_vertex_color="ACTIVE")
    sheet = {clip.name: {"seconds": clip.seconds, "loop": clip.loop, "speed": clip.speed, "events": clip.events} for clip in boss.CLIPS}
    (EXPORTS / f"{name}.json").write_text(json.dumps(sheet, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main():
    name = sys.argv[sys.argv.index("--") + 1]
    boss = importlib.import_module(name)
    started = time.monotonic()
    model, rig = load(boss)
    print(f"modèle réuni : {time.monotonic() - started:.0f} s, {len(model.data.polygons)} faces", flush=True)
    simple_materials(boss.COLORS)
    paint(model, boss.COLORS, max(v.co.z for v in model.data.vertices), getattr(boss, "TOP", (SNOW, 0.75)), getattr(boss, "MELTED", ()))
    animate(rig, boss.CLIPS, getattr(boss, "BODY", Body))
    print(f"mouvements : {time.monotonic() - started:.0f} s", flush=True)
    export(boss, name)
    print(f"{name} : {len(model.data.polygons)} faces, {len(rig.data.bones)} os, {len(boss.CLIPS)} mouvements")


if __name__ == "__main__":
    main()
