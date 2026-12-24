"""Proportions communes (m) et pièces du corps partagées : cou, bras nus, jambes de pantalon."""
from dataclasses import dataclass

from mathutils import Vector

from ..limb import Slice, limb
from ..materials import flat_material
from .cloth import cloth, tint


@dataclass
class Build:
    """Carrure d'un survivant, pieds à 0."""
    chin: float = 1.525
    shoulder: tuple = (0.185, -0.010, 1.415)  # articulation droite
    elbow: tuple = (0.325, -0.030, 1.165)
    wrist: tuple = (0.435, 0.030, 0.945)
    hip: float = 0.090       # écart des jambes
    knee: float = 0.500


def side_of(point, side):
    return (point[0] * side, point[1], point[2])


def along(start, end, t, push=(0, 0, 0)):
    """Point à la fraction `t` d'un os."""
    return tuple(Vector(start).lerp(Vector(end), t) + Vector(push))


def neck(build, skin, radius=0.050):
    z = build.chin
    return limb("cou", [Slice((0, -0.022, z - 0.135), radius * 1.25, radius * 1.45), Slice((0, -0.018, z - 0.070), radius * 1.02, radius * 1.02),
                        Slice((0, -0.008, z + 0.045), radius, radius * 0.98)], (0, 1, 0), [flat_material("peau_cou", tint(skin, 0.86))])


def bare_forearm(build, side, skin, start=0.0, girth=1.0):
    elbow, wrist = side_of(build.elbow, side), side_of(build.wrist, side)
    shape = [(start, 0.046), (start + (1 - start) * 0.30, 0.046), (start + (1 - start) * 0.65, 0.036), (1.03, 0.027)]
    return limb("avant_bras", [Slice(along(elbow, wrist, t), r * girth, r * girth * 0.92) for t, r in shape], (0, 1, 0), [flat_material("peau", skin)])


def sleeve(build, side, slices, color, name="manche", torn=(0, 0), seed=0, fold=0.06):
    """Manche : `slices` = [(position le long du bras : -1 buste, 0 épaule, 1 coude, 2 poignet ; rayon)…]."""
    joints = [Vector(side_of(p, side)) for p in (build.shoulder, build.elbow, build.wrist)]
    root = Vector((side * 0.050, joints[0].y, joints[0].z - 0.030))  # sous l'emmanchure, caché dans le buste
    points = []
    for t, radius in slices:
        k = min(1, max(0, int(t)))
        at = joints[k] + (joints[k + 1] - joints[k]) * (t - k) if t >= 0 else joints[0].lerp(root, -t)
        points.append((tuple(at), radius, radius * 1.04))
    return cloth(name, points, color, across=(0.8 * side, 0, 0.6), torn=torn, seed=seed, fold=fold, sides=12)


def trouser(build, side, slices, color, name="pantalon", torn=(0, 0), seed=0, fold=0.05):
    """Jambe : [(z, demi-largeur, demi-profondeur, décalage avant)…]."""
    return cloth(name, [((side * build.hip * (1 + 0.10 * (1 - z / 0.9)), y, z), wide, deep) for z, wide, deep, y in slices], color,
                 torn=torn, seed=seed, fold=fold, sides=12)


def strap(name, points, half_width, thickness, color, across=(1, 0, 0)):
    """Sangle plate qui passe par `points`."""
    return limb(name, [Slice(tuple(p), half_width, thickness) for p in points], across, [flat_material(name, color)], bevel=0.75)


def block(name, center, size, color, up=(0, 0, 1), depth_axis=1, taper=0.92):
    """Poche, étui, sac : une boîte aux arêtes cassées, un peu resserrée en haut. `size` = (x, y, z) pleins."""
    x, y, z = center
    w, d, h = (s / 2 for s in size)
    slices = [Slice((x, y, z - h), w * 0.90, d * 0.80), Slice((x, y, z - h * 0.86), w, d), Slice((x, y, z + h * 0.80), w * taper, d * taper), Slice((x, y, z + h), w * taper * 0.90, d * taper * 0.80)]
    return limb(name, slices, (1, 0, 0), [flat_material(name, color)], bevel=0.80)
