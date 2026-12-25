"""Écrit un mouvement dans une action Blender, courbe par courbe (bien plus vite que clé par clé)."""
import bpy

from clip import FPS


def write_action(rig, clip, body, step=2):
    """Une clé toutes les `step` images, reliées en ligne droite."""
    frames = sorted({*range(0, clip.frames() + 1, step), clip.frames()})
    curves = _sample(clip, body, frames)
    action = bpy.data.actions.new(clip.name)
    action.use_fake_user = True
    slot = action.slots.new("OBJECT", rig.name)
    bag = action.layers.new("base").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
    for (bone, channel), values in curves.items():
        for index in range(len(values[0])):
            curve = bag.fcurves.new(f'pose.bones["{bone}"].{channel}', index=index)
            curve.keyframe_points.add(len(frames))
            curve.keyframe_points.foreach_set("co", [n for frame, value in zip(frames, values) for n in (frame, value[index])])
            for point in curve.keyframe_points:
                point.interpolation = "LINEAR"
    return action, slot


def _sample(clip, body, frames):
    """{(os, canal): [valeur à chaque image]}, sans les os qui ne bougent jamais du repos."""
    curves = {}
    for frame in frames:
        for bone, channels in body.solve(clip.at(frame / FPS)).items():
            for channel, value in channels.items():
                track = curves.setdefault((bone, channel), [])
                if channel == "rotation_quaternion" and track and track[-1].dot(value) < 0:
                    value.negate()  # le chemin court entre deux clés
                track.append(value)
    return curves
