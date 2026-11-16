"""Peau (ressource) : obtenue en dépeçant un animal au couteau. Tissu, cuir, sacs, vêtements.

D'après l'icône de l'interface (Gemini) : peau de cerf étalée au sol, presque carrée, quatre
pattes aux coins, cou en haut, queue courte en bas ; fourrure fauve claire, veines plus sombres.
~70 cm.
"""
import math

from lowpoly.finish import posed
from lowpoly.materials import flat_material
from lowpoly.profile import profile_solid
from lowpoly.shading import blotches, two_tone
from lowpoly.shapes import roughen

ICON = True
VIEW = (0.1, -0.5, 1.3)
PREVIEW_ROTATION_DEG = (0, 0, 90)  # le cou en haut, comme sur l'icône

FUR = (0.74, 0.46, 0.24)         # fauve
FUR_DARK = (0.62, 0.37, 0.19)
BACK = (0.50, 0.29, 0.15)        # veines sombres du dos
LEATHER = (0.86, 0.74, 0.58)     # bord du cuir, côté chair

# Moitié haute du contour (x, z), du cou (x > 0) à la queue ; la moitié basse en est le miroir,
# légèrement déformée pour ne pas faire « découpé au gabarit ».
HALF = [(0.33, 0.04), (0.29, 0.08), (0.27, 0.15), (0.31, 0.24), (0.24, 0.27), (0.17, 0.19),
        (0.08, 0.2), (-0.06, 0.2), (-0.16, 0.19), (-0.25, 0.27), (-0.3, 0.23), (-0.27, 0.14),
        (-0.3, 0.06), (-0.36, 0.025)]
LOWER_SHIFT = [(0.0, 0.0), (0.01, -0.005), (-0.02, 0.01), (0.01, -0.012), (0.0, 0.0), (0.0, 0.0),
               (0.0, 0.008), (0.01, 0.0), (0.0, 0.0), (0.015, -0.01), (0.0, 0.006), (0.0, 0.0),
               (0.0, 0.0), (0.0, 0.0)]


def _outline():
    upper = HALF + [(-0.38, 0.0)]
    lower = [(x + dx, -(z + dz)) for (x, z), (dx, dz) in zip(reversed(HALF), reversed(LOWER_SHIFT))]
    return upper + lower[1:] if lower[0] == upper[-1] else upper + lower


def _folds(hide):
    """Plis doux : la peau ondule au lieu d'être une planche plate (y = vers le haut une fois posée)."""
    for vertex in hide.data.vertices:
        x, z = vertex.co.x, vertex.co.z
        vertex.co.y += 0.008 * math.sin(5 * x + 1.5) + 0.006 * math.sin(6 * z)
    hide.data.update()


def build():
    hide = profile_solid("peau", _outline(), lambda _: 0.012,
                         [flat_material("peau_fourrure", FUR)], lambda _: 0,
                         cuts_x=(-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.28), chamfer=0.004)
    _folds(hide)
    roughen(hide, 0.005, seed=4)  # bord ondulé, peau qui ne tombe pas à plat
    two_tone(hide, FUR, FUR_DARK, "peau_fourrure", dark_side=(0.3, 0.8, -0.5), threshold=0.5,
             spread=0.06, seed=4)
    blotches(hide, flat_material("peau_dos", BACK), count=7, radius=0.04, seed=7)
    blotches(hide, flat_material("peau_cuir", LEATHER), count=3, radius=0.025, seed=11)
    return posed([hide], (90, 0, 0), (0, 0, 0.006))
