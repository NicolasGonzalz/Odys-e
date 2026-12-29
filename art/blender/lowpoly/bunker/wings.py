"""Les deux murs en aile qui retiennent la butte : une seule pente adoucie, un fruit au pied, une bordure
arrondie, des joints et un bout écroulé."""
from mathutils import Vector

from ..materials import flat_material
from ..rock import rock
from . import WING_M, wing_point, wing_top
from .portal import concretes

STEP_M = 0.5
FOOT_M = 0.36                       # fruit du mur, vers l'entaille
CAP_M = 0.62                        # demi-largeur de la bordure


def wings(quads, rng):
    parts = []
    for side in (-1, 1):
        _wall(quads, side, rng)
        parts += _rubble(side, rng)
    return parts


def _profile(side, along, top):
    """Coupe du mur, de son pied côté entaille à son dos dans la terre."""
    points = [(-0.40 - FOOT_M, -0.6), (-0.44, top - 0.42), (-CAP_M, top - 0.36), (-CAP_M, top - 0.12), (-CAP_M + 0.14, top),
              (CAP_M - 0.14, top + 0.02), (CAP_M, top - 0.12), (CAP_M, top - 1.2)]
    return [Vector((*wing_point(side, along, out), z)) for out, z in points]


def _wall(quads, side, rng):
    plain, dark, light = concretes()
    count = int(WING_M / STEP_M)
    tops = [wing_top(k * STEP_M) + (rng.uniform(-0.22, 0.04) if k > count - 9 else 0) for k in range(count + 1)]
    rows = [_profile(side, k * STEP_M, tops[k]) for k in range(count + 1)]
    for k in range(count):
        a, b = rows[k], rows[k + 1]
        for i in range(len(a) - 1):
            normal = (b[i] - a[i]).cross(a[i + 1] - a[i]) * side
            quads.face([a[i], b[i], b[i + 1], a[i + 1]], normal, plain if i == 0 else light)
        if k % 8 == 0 and k:  # joint de coffrage
            quads.beam(a[0] + (a[0] - a[-1]) * 0.002, a[1] + (a[0] - a[-1]) * 0.002, 0.05, dark)
    last = rows[-1]
    quads.face(last, last[1] - rows[-2][1], dark)


def _rubble(side, rng):
    """Le bout du mur s'est effrité : blocs à son pied, et rochers le long de l'entaille."""
    broken, stone = flat_material("eboulis", (0.52, 0.50, 0.45)), flat_material("rocher", (0.42, 0.42, 0.38))
    parts = []
    for i, (along, out, size) in enumerate(((15.9, -0.6, 0.55), (16.6, 0.3, 0.75), (17.3, -0.5, 0.40), (14.6, -1.2, 0.35),
                                            (16.9, 1.3, 0.50), (9.3, -0.95, 0.42), (5.6, -0.9, 0.36), (2.2, -0.85, 0.40))):
        x, y = wing_point(side, along, out)
        stone_here = rock(f"eboulis_{side}_{i}", (size, size * rng.uniform(0.7, 1.0), size * rng.uniform(0.55, 0.8)),
                          broken if i < 5 else stone, seed=60 + i * 2 + side)
        stone_here.location = (x, y, size * 0.25 + (0.25 if along < 15 else 0.0))
        stone_here.rotation_euler = (0, 0, rng.uniform(0, 6.28))
        parts.append(stone_here)
    return parts
