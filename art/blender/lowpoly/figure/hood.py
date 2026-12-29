"""Capuche rabattue : un tissu mince qui se dresse autour du cou, ouvert en V devant, au bord effiloché."""
import random

import bmesh
from mathutils import Vector

from ..limb import link
from ..materials import flat_material
from .cloth import tint

# Du creux du V (devant) au milieu du dos : base posée sur l'épaule, ventre, bord, doublure (m, menton à 1,525).
COLUMNS = (
    ((0.000, 0.142, 1.300), (0.010, 0.156, 1.322), (0.014, 0.156, 1.350), (0.006, 0.130, 1.340)),
    ((0.052, 0.138, 1.362), (0.066, 0.146, 1.388), (0.056, 0.134, 1.420), (0.040, 0.100, 1.400)),
    ((0.112, 0.092, 1.418), (0.124, 0.098, 1.452), (0.096, 0.090, 1.488), (0.068, 0.060, 1.440)),
    ((0.146, 0.010, 1.440), (0.150, 0.006, 1.492), (0.116, 0.006, 1.540), (0.076, 0.000, 1.460)),
    ((0.132, -0.085, 1.440), (0.138, -0.094, 1.506), (0.102, -0.088, 1.572), (0.064, -0.070, 1.480)),
    ((0.074, -0.138, 1.430), (0.080, -0.158, 1.508), (0.058, -0.144, 1.586), (0.034, -0.098, 1.490)),
    ((0.000, -0.152, 1.425), (0.000, -0.176, 1.505), (0.000, -0.158, 1.590), (0.000, -0.108, 1.490)),
)
STEPS = 3  # plis entre deux colonnes


def hood(color, chin=1.525, seed=3):
    rng = random.Random(seed)
    half = _columns(rng)
    left = [[Vector((-p.x, p.y, p.z)) for p in column] for column in half[1:-1]]
    bm = bmesh.new()
    lift = Vector((0, 0, chin - 1.525))
    rings = [[bm.verts.new(p + lift) for p in column] for column in half + left[::-1]]
    for i, near in enumerate(rings):
        far = rings[(i + 1) % len(rings)]
        for band in range(3):
            face = bm.faces.new((near[band], far[band], far[band + 1], near[band + 1]))
            face.material_index = (i % 4 == 1) if band == 0 else 2 if band == 1 else 3
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return link("capuche", bm, [flat_material("capuche", color), flat_material("capuche_pli", tint(color, 0.80)),
                                flat_material("capuche_claire", tint(color, 1.14)), flat_material("capuche_dedans", tint(color, 0.50))])


def _columns(rng):
    """Colonnes intermédiaires : un pli sur deux rentre, le bord est irrégulier."""
    columns = []
    for near, far in zip(COLUMNS, COLUMNS[1:]):
        for step in range(STEPS):
            column = [Vector(a).lerp(Vector(b), step / STEPS) for a, b in zip(near, far)]
            if columns:
                pinch = 0.95 if step == 1 else 1.0
                column[1] = Vector((column[1].x * pinch, column[1].y * pinch, column[1].z - (0.006 if step == 1 else 0)))
                column[2].z += rng.uniform(-0.009, 0.007)
            columns.append(column)
    columns.append([Vector(p) for p in COLUMNS[-1]])
    return columns
