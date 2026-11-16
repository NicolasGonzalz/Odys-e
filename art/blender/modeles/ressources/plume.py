"""Plume (ressource) : tombe des oiseaux abattus. Sert à empenner les flèches.

D'après l'icône de l'interface (Gemini) : plume large et légèrement courbée, gris ardoise sombre
au bout, gris clair au milieu, blanche à la base, rachis ivoire. Une fente dans les barbes, pour
qu'on la reconnaisse d'un coup d'œil. Posée à plat, ~22 cm.
"""
from lowpoly.finish import posed
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.profile import profile_solid

ICON = True
VIEW = (0.1, -0.6, 1.2)
PREVIEW_ROTATION_DEG = (0, 0, 40)  # en diagonale : base en bas à gauche, bout en haut à droite

BASE = (0.93, 0.94, 0.95)        # duvet blanc
MIDDLE = (0.70, 0.73, 0.78)      # gris clair
TIP = (0.34, 0.38, 0.45)         # gris ardoise
QUILL = (0.95, 0.92, 0.82)
BEND = 0.5                       # courbure : z += BEND × x²

CUTS = (0.07, 0.13)              # base → milieu → bout

# Contour des barbes (x, z) : large et effilé, côté haut plus large, fente vers x = 0,11.
VANE_OUTLINE = [
    (0.015, 0.0), (0.03, 0.016), (0.06, 0.028), (0.095, 0.033), (0.108, 0.031), (0.112, 0.024),
    (0.118, 0.031), (0.15, 0.029), (0.18, 0.021), (0.205, 0.01), (0.215, 0.002),
    (0.205, -0.008), (0.18, -0.017), (0.14, -0.024), (0.09, -0.026), (0.05, -0.02),
    (0.025, -0.01),
]


def _material_index(x):
    return 0 if x < CUTS[0] else 1 if x < CUTS[1] else 2


def _bend(obj):
    for vertex in obj.data.vertices:
        vertex.co.z += BEND * vertex.co.x ** 2
    obj.data.update()
    return obj


def _vane():
    materials = [flat_material("plume_base", BASE), flat_material("plume_milieu", MIDDLE),
                 flat_material("plume_bout", TIP)]
    vane = profile_solid("barbes", VANE_OUTLINE, lambda _: 0.0025, materials, _material_index,
                         cuts_x=CUTS + (0.03, 0.1, 0.17, 0.195), chamfer=0.0008)
    return _bend(vane)


def _quill():
    """Rachis : dépasse en tuyau nu à la base, s'affine jusqu'au bout (suit la courbure)."""
    xs = (-0.03, 0.0, 0.07, 0.14, 0.21)
    points = [(x, 0, BEND * x * x) for x in xs]
    return tube("rachis", points, [0.003, 0.0028, 0.0021, 0.0015, 0.0008],
                flat_material("plume_rachis", QUILL), sides=5)


def build():
    return posed([_vane(), _quill()], (90, 0, 0), (0, 0, 0.003))
