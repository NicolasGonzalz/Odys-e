"""Squelette commun des survivants et attache des pièces aux os.

Chaque pièce appartient à un groupe (`tag`) ; dans un groupe, le poids de chaque sommet glisse d'un os au
suivant autour de l'articulation. Les noms d'os sont ceux que lit godot/scripts/survivor_body.gd.
"""
import bpy
from mathutils import Vector

from .hands import hand_axis

KNUCKLE_M, MIDDLE_M = 0.090, 0.126  # articulations des doigts, depuis le poignet
REFERENCE_CHIN = 1.525  # hauteurs du bassin et du dos données pour cette taille


def tag(group, parts):
    """`group` : head, chest, pack, hips et thigh (rigides), coat, torso, arm ou leg (le côté se lit sur x)."""
    for obj in parts:
        if obj.get("os") != "finger":
            obj["os"] = group
    return parts


def bind(parts, build):
    """Pose les groupes de sommets, avant l'assemblage des pièces."""
    for obj in parts:
        group = obj.get("os", "torso")
        weigh = {"head": _head, "chest": _chest, "pack": _pack, "hips": _hips, "thigh": _thigh, "coat": _coat, "finger": _finger, "torso": _torso, "arm": _arm, "leg": _leg}[group]
        middle = sum((v.co.x for v in obj.data.vertices), 0.0) / len(obj.data.vertices)
        for v in obj.data.vertices:
            for bone, weight in weigh(v.co, build, 1 if middle >= 0 else -1).items():
                if weight > 0.001:
                    (obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)).add([v.index], weight, "REPLACE")
    return parts


def skeleton(build):
    """L'armature, os couchés dans les membres."""
    joints = _joints(build)
    data = bpy.data.armatures.new("squelette")
    rig = bpy.data.objects.new("squelette", data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (start, end, parent) in joints.items():
        bone = data.edit_bones.new(name)
        bone.head, bone.tail = start, end
        bone.parent = data.edit_bones.get(parent) if parent else None
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def attach(model, rig):
    model.parent = rig
    modifier = model.modifiers.new("Squelette", "ARMATURE")
    modifier.object = rig


def _joints(b):
    k = b.chin / REFERENCE_CHIN
    neck = b.chin - 0.075
    joints = {"hips": ((0, 0, 0.93 * k), (0, 0, 1.02 * k), None), "spine": ((0, 0, 1.02 * k), (0, 0, 1.20 * k), "hips"),
              "chest": ((0, 0, 1.20 * k), (0, 0, neck), "spine"), "pack": ((0, -0.16, 1.42 * k), (0, -0.16, 1.10 * k), "chest"), "head": ((0, -0.01, neck), (0, -0.01, b.chin + 0.22), "chest")}
    for side, s in (("r", 1), ("l", -1)):
        at = lambda p: (p[0] * s, p[1], p[2])
        shoulder, elbow, wrist = Vector(at(b.shoulder)), Vector(at(b.elbow)), Vector(at(b.wrist))
        joints[f"upper_arm_{side}"] = (shoulder, elbow, "chest")
        joints[f"forearm_{side}"] = (elbow, wrist, f"upper_arm_{side}")
        joints[f"hand_{side}"] = (wrist, wrist + (wrist - elbow).normalized() * 0.10, f"forearm_{side}")
        start, down = hand_axis(b, s)
        knuckle, middle = start + down * KNUCKLE_M, start + down * MIDDLE_M
        joints[f"fingers_{side}"] = (knuckle, middle, f"hand_{side}")
        joints[f"tips_{side}"] = (middle, middle + down * 0.05, f"fingers_{side}")
        x = s * b.hip
        joints[f"thigh_{side}"] = ((x, 0, 0.86 * k), (x, 0.005, b.knee), "hips")
        joints[f"shin_{side}"] = ((x, 0.005, b.knee), (x, -0.02, 0.10), f"thigh_{side}")
        joints[f"foot_{side}"] = ((x, -0.02, 0.10), (x, 0.12, 0.03), f"shin_{side}")
    return joints


def _ramp(value, start, end):
    t = min(1.0, max(0.0, (value - start) / (end - start)))
    return t * t * (3 - 2 * t)


def _chain(bones, steps):
    """`steps[i]` : passage (0 à 1) de l'os i au suivant."""
    weights, left = {}, 1.0
    for bone, step in zip(bones, [*steps, 0.0]):
        weights[bone] = weights.get(bone, 0.0) + left * (1 - step)
        left *= step
    return weights


def _head(p, b, side):
    return {"head": 1.0}


def _chest(p, b, side):
    return {"chest": 1.0}


def _hips(p, b, side):
    return {"hips": 1.0}


def _thigh(p, b, side):
    return {"thigh_r" if side > 0 else "thigh_l": 1.0}


def _coat(p, b, side):
    """Manteau long : le bas suit les cuisses en partie, et passe d'une jambe à l'autre en douceur."""
    up = _torso(p, b, side)
    follow = 0.75 * (1 - _ramp(p.z, 0.70 * b.chin / REFERENCE_CHIN, 0.92 * b.chin / REFERENCE_CHIN))
    right = _ramp(p.x, -0.14, 0.14)
    kept = {bone: weight for bone, weight in up.items() if not bone.startswith("thigh")}
    total = sum(kept.values())
    return {**{bone: weight / total * (1 - follow) for bone, weight in kept.items()}, "thigh_r": follow * right, "thigh_l": follow * (1 - right)}


def _pack(p, b, side):
    return {"pack": 1.0}


def _finger(p, b, side):
    s = "r" if side > 0 else "l"
    start, down = hand_axis(b, side)
    reach = (p - start).dot(down)
    return _chain((f"hand_{s}", f"fingers_{s}", f"tips_{s}"), (_ramp(reach, KNUCKLE_M - 0.008, KNUCKLE_M + 0.008), _ramp(reach, MIDDLE_M - 0.006, MIDDLE_M + 0.006)))


def _torso(p, b, side):
    k = b.chin / REFERENCE_CHIN
    up = _chain(("hips", "spine", "chest", "head"), (_ramp(p.z, 0.94 * k, 1.05 * k), _ramp(p.z, 1.12 * k, 1.26 * k), _ramp(p.z, b.chin - 0.10, b.chin + 0.01)))
    low = 1 - _ramp(p.z, 0.76 * k, 0.88 * k)  # sous la ceinture : le tissu suit les cuisses
    right = _ramp(p.x, -0.05, 0.05)
    up["hips"] *= 1 - low * 0.85
    up["thigh_r"], up["thigh_l"] = low * 0.85 * right, low * 0.85 * (1 - right)
    return up


def _arm(p, b, side):
    s = "r" if side > 0 else "l"
    shoulder, elbow, wrist = (Vector((q[0] * side, q[1], q[2])) for q in (b.shoulder, b.elbow, b.wrist))
    upper, lower = (elbow - shoulder).normalized(), (wrist - elbow).normalized()
    return _chain(("chest", f"upper_arm_{s}", f"forearm_{s}", f"hand_{s}"),
                  (_ramp((p - shoulder).dot((upper + Vector((side, 0, 0))).normalized()), -0.07, 0.05), _ramp((p - elbow).dot((upper + lower).normalized()), -0.05, 0.05),
                   _ramp((p - wrist).dot(lower), -0.02, 0.02)))


def _leg(p, b, side):
    s = "r" if side > 0 else "l"
    k = b.chin / REFERENCE_CHIN
    return _chain(("hips", f"thigh_{s}", f"shin_{s}", f"foot_{s}"),
                  (1 - _ramp(p.z, 0.78 * k, 0.88 * k), 1 - _ramp(p.z, b.knee - 0.06, b.knee + 0.06), 1 - _ramp(p.z, 0.10, 0.15)))
