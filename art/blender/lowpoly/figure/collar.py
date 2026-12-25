"""Col de chemise ouvert : il monte contre le cou, se replie et retombe en deux pointes."""
import bmesh
from mathutils import Vector

from ..limb import link
from ..materials import flat_material
from .cloth import tint

# De la pointe (devant) à la nuque : pied, pliure, bord rabattu, dessous (m, menton à 1,45).
SHIRT = (
    ((0.022, 0.104, 1.300), (0.028, 0.118, 1.318), (0.066, 0.134, 1.246), (0.052, 0.118, 1.256)),
    ((0.044, 0.070, 1.352), (0.052, 0.082, 1.376), (0.096, 0.106, 1.292), (0.084, 0.092, 1.298)),
    ((0.054, 0.015, 1.376), (0.062, 0.018, 1.408), (0.104, 0.030, 1.350), (0.090, 0.024, 1.350)),
    ((0.048, -0.045, 1.380), (0.055, -0.054, 1.416), (0.094, -0.080, 1.336), (0.080, -0.064, 1.340)),
    ((0.000, -0.064, 1.380), (0.000, -0.076, 1.420), (0.000, -0.114, 1.334), (0.000, -0.094, 1.340)),
)


def collar(color, columns=SHIRT, lift=0.0, name="col"):
    half = [[Vector(p) + Vector((0, 0, lift)) for p in column] for column in columns]
    left = [[Vector((-p.x, p.y, p.z)) for p in column] for column in half[:-1]]
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in column] for column in half + left[::-1]]
    for near, far in zip(rings, rings[1:]):
        for band in range(len(near)):  # tour complet : le col a une épaisseur
            n = (band + 1) % len(near)
            bm.faces.new((near[band], far[band], far[n], near[n])).material_index = 1 if band == 1 else 0
    for tip in (rings[0], rings[-1][::-1]):
        bm.faces.new(tip)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return link(name, bm, [flat_material(name, tint(color, 0.72)), flat_material(f"{name}_clair", tint(color, 1.14))])
