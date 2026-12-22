"""Viande de gibier (ressource, grosse viande) : obtenue en dépeçant un cerf ou un grand animal.

D'après l'icône de l'interface (Gemini) : un steak épais en deux lobes (un gros, un petit, reliés
par une taille), dessus rouge rosé marbré de gras, bordé d'une bande de gras rose pâle qui fait
aussi tout le tour du flanc. ~22 cm, posé à plat. Sans contour noir, comme l'icône.
Rien à voir avec le pilon de la viande d'oiseau, pour qu'on ne les confonde pas.
"""
from lowpoly.finish import posed
from lowpoly.materials import flat_material
from lowpoly.profile import profile_solid
from lowpoly.shapes import roughen

ICON = True
OUTLINE = False
VIEW = (-0.15, -0.8, 1.0)

MEAT = (0.90, 0.36, 0.42)        # chair rouge rosé
MEAT_DEEP = (0.76, 0.25, 0.31)   # chair plus sombre au centre des lobes
FAT = (0.98, 0.73, 0.66)         # gras rose pâle (bord et flanc)
MARBLING = (0.99, 0.74, 0.76)    # veines de gras

THICKNESS = 0.03
TOP = THICKNESS / 2

# Contour (x, z) vu de dessus, z vers le fond : gros lobe en bas à gauche, petit en haut à droite.
OUTLINE_POINTS = [
    (-0.115, -0.02), (-0.105, 0.02), (-0.08, 0.045), (-0.045, 0.055), (-0.012, 0.048),
    (0.02, 0.058), (0.05, 0.075), (0.085, 0.076), (0.107, 0.056), (0.106, 0.025), (0.086, 0.002),
    (0.056, -0.01), (0.03, -0.032), (0.0, -0.062), (-0.04, -0.08), (-0.08, -0.075),
    (-0.106, -0.055),
]
CENTER = (-0.005, -0.002)


def _inset(points, k):
    cx, cz = CENTER
    return [(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in points]


def _slab(name, points, thickness, material, lift=0.0):
    cuts = (-0.06, 0.0, 0.05) if thickness > 0.003 else ()
    slab = profile_solid(name, points, lambda _: thickness, [material], lambda _: 0,
                         cuts_x=cuts, chamfer=min(0.004, thickness / 3), segments=2)
    for vertex in slab.data.vertices:
        vertex.co.y += lift
    slab.data.update()
    return slab


def _marbling():
    """Veines de gras plates posées sur la chair : un Y dans la taille, des filets sur les lobes."""
    material = flat_material("gibier_marbre", MARBLING)
    veins = [
        [(-0.03, -0.035), (-0.003, -0.01), (-0.024, 0.024), (-0.019, 0.027), (0.001, -0.002),
         (0.017, 0.024), (0.022, 0.021), (0.005, -0.006), (0.036, -0.01), (0.035, -0.015),
         (0.002, -0.013), (-0.025, -0.039)],
        [(-0.095, -0.025), (-0.08, -0.03), (-0.06, -0.05), (-0.072, -0.034), (-0.088, -0.022)],
        [(-0.082, 0.004), (-0.066, 0.024), (-0.046, 0.036), (-0.062, 0.03), (-0.076, 0.012)],
        [(0.052, 0.054), (0.07, 0.054), (0.09, 0.036), (0.072, 0.048)],
        [(-0.05, -0.06), (-0.03, -0.064), (-0.012, -0.058), (-0.03, -0.059)],
    ]
    return [_slab(f"veine_{i}", vein, 0.002, material, lift=TOP + 0.0035)
            for i, vein in enumerate(veins)]


def build():
    fat = _slab("gibier_gras", OUTLINE_POINTS, THICKNESS, flat_material("gibier_gras", FAT))
    meat = _slab("gibier_chair", _inset(OUTLINE_POINTS, 0.86), 0.006,
                 flat_material("gibier_chair", MEAT), lift=TOP)
    deep = _slab("gibier_coeur", _inset(OUTLINE_POINTS, 0.5), 0.004,
                 flat_material("gibier_coeur", MEAT_DEEP), lift=TOP + 0.0012)
    roughen(fat, 0.0012, seed=2)
    return posed([fat, meat, deep, *_marbling()], (90, 0, 0), (0, 0, TOP))
