"""Main ouverte au repos, doigts à demi pliés (le poing de la vue à la 1re personne est dans lowpoly/hand.py).

Repère de construction, main droite : poignet à l'origine, doigts vers -z, dos de la main en +x, pouce en +y (m)."""
import math

from mathutils import Matrix, Vector

from ..hand import DIM, GLOVE, LIT, SHADE, SKIN, _tint
from ..limb import Slice, limb
from ..materials import flat_material

FINGERS = ((0.030, 0.0100, 0.94), (0.0105, 0.0105, 1.02), (-0.0095, 0.0100, 0.96), (-0.0285, 0.0088, 0.80))


def open_hand(look, wrist, down, side):
    """Main droite (`side` = 1) ou gauche (-1), au bout d'un bras de direction `down`."""
    materials = [flat_material("peau", look.skin), flat_material("gant", look.glove), flat_material("gant_creux", _tint(look.glove, 0.62)),
                 flat_material("peau_claire", _tint(look.skin, 1.10)), flat_material("peau_ombre", (look.skin[0] * 0.84, look.skin[1] * 0.76, look.skin[2] * 0.76))]
    parts = [_palm(materials), _thumb(look, materials), _back(look), *(_finger(i, look, materials) for i in range(4))]
    for finger in parts[3:]:
        finger["os"] = "finger"  # voir rig.py : les doigts se referment sur l'outil
    _attach(parts, Vector(wrist), Vector(down).normalized(), side)
    return parts


def _palm(materials):
    return limb("paume", [Slice((0, 0, 0.012), 0.027, 0.020, GLOVE), Slice((0, 0, -0.012), 0.029, 0.0195, GLOVE), Slice((0.002, 0.001, -0.045), 0.040, 0.0175, GLOVE),
                          Slice((0.003, 0.001, -0.082), 0.0415, 0.0150, SHADE), Slice((0.001, 0.001, -0.092), 0.0390, 0.0120, SHADE)], (0, 1, 0), materials)


def _finger(index, look, materials):
    y, half, length = FINGERS[index]
    curl = 0.24 + 0.05 * index
    at, angle, slices = Vector((0.003, y, -0.078)), 0.10, []
    bare = look.fingerless
    for i, (step, size) in enumerate(((0.012, 1.05), (0.022, 1.08), (0.003, 0.96), (0.012, 1.02), (0.013, 0.95), (0.012, 0.95), (0.013, 0.85), (0.006, 0.5))):
        slices.append(Slice(tuple(at), half * size, half * size * 0.95, (GLOVE, SHADE, SKIN, LIT, SKIN, DIM, DIM, DIM)[i] if bare else GLOVE))
        at = at + Vector((-math.sin(angle), 0, -math.cos(angle))) * step * length
        angle += curl if i in (1, 3, 5) else curl * 0.25
    return limb(f"doigt_{index}", slices, (0, 1, 0), materials)


def _thumb(look, materials):
    bare = look.fingerless
    return limb("pouce", [Slice((-0.003, 0.014, -0.012), 0.017, 0.015, GLOVE), Slice((-0.010, 0.036, -0.036), 0.0165, 0.0145, GLOVE),
                          Slice((-0.015, 0.047, -0.056), 0.0135, 0.0125, SHADE if bare else GLOVE), Slice((-0.0155, 0.048, -0.059), 0.0120, 0.0112, SKIN if bare else GLOVE),
                          Slice((-0.018, 0.053, -0.076), 0.0122, 0.0108, LIT if bare else GLOVE), Slice((-0.021, 0.054, -0.094), 0.0100, 0.0085, SKIN if bare else GLOVE),
                          Slice((-0.022, 0.053, -0.102), 0.0055, 0.0045, SKIN if bare else GLOVE)], (1, 0.4, 0), materials)


def _back(look):
    color = look.skin if look.back == "hole" else look.accent
    thick = 0.005 if look.back == "plate" else 0.0014
    return limb("dos", [Slice((0.0178, 0.004, -0.028), 0.018, thick), Slice((0.0186, 0.003, -0.056 if look.back == "hole" else -0.066), 0.023, thick)],
                (0, 1, 0), [flat_material("dos_gant", color)], bevel=0.8)


SIZE = 1.12


def hand_axis(build, side):
    """Poignet et direction de la main, au bout de l'avant-bras."""
    elbow, wrist = (Vector((p[0] * side, p[1], p[2])) for p in (build.elbow, build.wrist))
    down = (wrist - elbow).normalized()
    return wrist + down * 0.012, (down + Vector((0, 0, -0.25))).normalized()


def _attach(parts, wrist, down, side):
    """Main droite construite vers -z : on la couche dans l'axe du bras, puis miroir pour la gauche."""
    aim = Vector((down.x * side, down.y, down.z))
    turn = Vector((0, 0, -1)).rotation_difference(aim).to_matrix().to_4x4()
    move = Matrix.Translation(wrist) @ Matrix.Scale(side, 4, (1, 0, 0)) @ turn @ Matrix.Scale(SIZE, 4)
    for obj in parts:
        obj.data.transform(move)
        if side < 0:
            obj.data.flip_normals()
