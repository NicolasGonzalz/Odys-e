"""Manteau de peau : la chaleur qu'il faut pour monter au Site des Portes (docs/GAMEPLAY.md § 8).

Pas sur les planches : peaux cousues d'un survivant, dans leur style. Il tient droit comme sur un cintre :
corps évasé ouvert devant, manches qui pendent, gros col et bas de fourrure, ceinture de cuir à boucle, lacets
et une pièce cousue. 0,62 × 0,3 m, 0,82 m de haut.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import two_tone
from lowpoly.shapes import blob, box, roughen
from lowpoly.tool_parts import material

SOFT_DEG = 58
ICON = True
VIEW = (0.45, -1.0, 0.25)

HIDE = (0.55, 0.37, 0.23)
HIDE_DARK = (0.39, 0.25, 0.16)
LINING = (0.30, 0.21, 0.15)
PATCH = (0.68, 0.52, 0.34)
BELT = (0.27, 0.18, 0.12)
FUR = (0.80, 0.73, 0.60)
FUR_DARK = (0.60, 0.52, 0.41)

# hauteur, demi-largeur, demi-épaisseur du corps, du bas aux épaules
BODY = ((0.05, 0.215, 0.130), (0.22, 0.190, 0.115), (0.40, 0.160, 0.095), (0.58, 0.178, 0.105), (0.69, 0.170, 0.095), (0.745, 0.095, 0.070))


def _size_at(z):
    for (low, w0, d0), (high, w1, d1) in zip(BODY, BODY[1:]):
        if z <= high:
            t = (z - low) / (high - low)
            return w0 + (w1 - w0) * t, d0 + (d1 - d0) * t
    return BODY[-1][1:]


def _around(z, angle, out=0.0):
    """Un point à la surface du corps : 0° à droite, 270° devant."""
    wide, deep = _size_at(z)
    return ((wide + out) * math.cos(angle), (deep + out) * math.sin(angle), z)


def _hide(part, seed):
    roughen(part, 0.004, seed=seed)
    return two_tone(part, HIDE, HIDE_DARK, "manteau_peau", dark_side=(0.5, 0.5, -0.4), threshold=0.2, spread=0.05, seed=seed)


def _body():
    from lowpoly.organic import _mesh_from_rings
    from mathutils import Vector
    sides = 16
    rings = [[Vector(_around(z, math.tau * k / sides)) for k in range(sides)] for z, *_ in BODY]
    return _hide(_mesh_from_rings("manteau", rings, flat_material("manteau_peau", HIDE)), 1)


def _sleeve(side):
    points = [(side * 0.135, 0.0, 0.690), (side * 0.205, 0.0, 0.625), (side * 0.245, -0.012, 0.50), (side * 0.262, -0.035, 0.36), (side * 0.268, -0.055, 0.27)]
    sleeve = _hide(tube(f"manche_{side}", points, [0.070, 0.074, 0.062, 0.056, 0.058], flat_material("manteau_peau", HIDE), sides=10), 5 + side)
    cuff = [_tuft(f"poignet_{side}_{k}", (side * 0.268 + 0.040 * math.cos(math.tau * k / 6), -0.058 + 0.040 * math.sin(math.tau * k / 6), 0.262), 0.030, 40 + k) for k in range(6)]
    return [sleeve] + cuff


def _tuft(name, at, size, seed):
    tuft = blob(name, 1.0, flat_material("manteau_fourrure", FUR), subdivisions=1, scale=(size, size, size * 0.95), location=at)
    roughen(tuft, size * 0.18, seed=seed)
    return two_tone(tuft, FUR, FUR_DARK, "manteau_fourrure", dark_side=(0.4, 0.4, -0.6), threshold=0.1, seed=seed)


def _furs():
    """Le bas, puis le col : deux tours de touffes, ouverts devant."""
    parts = []
    for k in range(17):
        angle = math.radians(285 + 330 * k / 16)
        parts.append(_tuft(f"bas_{k}", _around(0.055, angle, -0.006), 0.044, 60 + k))
    for k in range(11):
        angle = math.radians(300 + 300 * k / 10)
        x, y, z = _around(0.735, angle, 0.012)
        parts.append(_tuft(f"col_{k}", (x, y, z + 0.018 * math.sin(angle)), 0.052, 90 + k))
    return parts


def _opening():
    """Le devant : la doublure entre les deux pans, leurs lacets."""
    parts = []
    seam = [_around(z, math.radians(270), 0.001) for z in (0.08, 0.22, 0.40, 0.58, 0.69)]
    parts.append(tube("ouverture", seam, [0.013] * 5, flat_material("manteau_doublure", LINING), sides=5, flatten=0.8))
    for k, z in enumerate((0.27, 0.34, 0.50, 0.57, 0.64)):
        x, y, _ = _around(z, math.radians(270), 0.012)
        parts.append(tube(f"lacet_{k}", [(-0.034, y + 0.010, z - 0.008), (0.0, y - 0.004, z), (0.034, y + 0.010, z + 0.008)], [0.0055] * 3, material("corde"), sides=5))
    return parts


def _belt():
    ring = [_around(0.415, math.tau * k / 16, 0.006) for k in range(17)]
    belt = tube("ceinture", ring, [0.020] * 17, flat_material("manteau_ceinture", BELT), sides=6, flatten=0.45)
    x, y, z = _around(0.415, math.radians(270), 0.016)
    return [belt, box("boucle", (0.052, 0.014, 0.050), material("metal_clair"), location=(x, y, z)),
            box("boucle_creux", (0.030, 0.016, 0.028), flat_material("manteau_ceinture", BELT), location=(x, y - 0.001, z))]


def _patch():
    x, y, z = _around(0.20, math.radians(305), 0.001)
    return [box("piece", (0.085, 0.012, 0.080), flat_material("manteau_piece", PATCH), location=(x, y, z), rotation_deg=(6, 7, 26))]


def build():
    return [_body()] + _sleeve(-1) + _sleeve(1) + _furs() + _opening() + _belt() + _patch()
