"""Avant-bras vu à la 1re personne : il part du poignet (l'origine) vers le coude, le long de -y.

La manche est un drapé taillé par plans : ses tranches ondulent, les plis serrent et bouffent.
"""
import math
import random
from dataclasses import dataclass

import bmesh
from mathutils import Vector

from .limb import Slice, limb, link
from .materials import flat_material

SIDES = 12


@dataclass
class SleeveLook:
    cloth: tuple
    kind: str              # torn (bord déchiré), strap (sangle), bands (deux bandes), rolled (retroussée)
    accent: tuple = (0.36, 0.22, 0.13)
    skin: tuple = (0.86, 0.60, 0.44)
    glove: tuple = (0.24, 0.21, 0.18)


def forearm(look):
    return {"torn": _torn, "strap": _strap, "bands": _bands, "rolled": _rolled}[look.kind](look)


def _torn(look):
    """Sweat à capuche : le bord-côte déchiré retombe sur la mitaine, la manche bouffe au-dessus."""
    return [_skin(look, 0.10),
            sleeve("poignet", [(-0.006, 0.0460), (-0.030, 0.0475), (-0.072, 0.0490)], _lit(look.cloth, 1.18), torn=0.020, seed=2, fold=0.03),
            sleeve("manche", [(-0.064, 0.0510), (-0.080, 0.0640), (-0.125, 0.0660), (-0.165, 0.0600), (-0.215, 0.0700), (-0.300, 0.0660),
                              (-0.400, 0.0760), (-0.60, 0.0800)], look.cloth, seed=5)]


def _strap(look):
    """Manteau : la chemise claire dépasse d'un large revers, tenu par une sangle de cuir à passant."""
    shirt = (0.78, 0.68, 0.55)
    parts = [_skin(look, 0.10),
             sleeve("chemise", [(-0.004, 0.0440), (-0.022, 0.0520), (-0.050, 0.0560)], shirt, torn=0.010, seed=3, fold=0.04),
             sleeve("revers", [(-0.030, 0.0690), (-0.040, 0.0730), (-0.090, 0.0700), (-0.130, 0.0690)], _lit(look.cloth, 1.08), torn=0.004, seed=1, fold=0.03),
             sleeve("sangle", [(-0.092, 0.0730), (-0.096, 0.0755), (-0.126, 0.0755), (-0.130, 0.0725)], look.accent, seed=1, fold=0.02),
             sleeve("manteau", [(-0.125, 0.0690), (-0.150, 0.0740), (-0.200, 0.0800), (-0.250, 0.0730), (-0.330, 0.0830), (-0.44, 0.0800), (-0.60, 0.0880)],
                    look.cloth, seed=7)]
    for angle in (1.9, 4.6):  # les passants
        at = Vector((math.cos(angle) * 0.0745, 0, math.sin(angle) * 0.0790))
        parts.append(limb("passant", [Slice((at.x, -0.084, at.z), 0.012, 0.004), Slice((at.x, -0.138, at.z), 0.012, 0.004)],
                          Vector((0, 1, 0)).cross(at), [flat_material("revers", _lit(look.cloth, 1.08))]))
    return parts


def _bands(look):
    """Uniforme : poignet ourlé, liseré clair, deux bandes noires sous le coude."""
    parts = [_skin(look, 0.08),
             sleeve("ourlet", [(0.000, 0.0470), (-0.006, 0.0500), (-0.030, 0.0510), (-0.034, 0.0490)], _lit(look.cloth, 1.08), seed=1, fold=0.02),
             sleeve("lisere", [(-0.033, 0.0495), (-0.036, 0.0515), (-0.054, 0.0525), (-0.058, 0.0500)], (0.42, 0.42, 0.46), seed=1, fold=0.02),
             sleeve("manche", [(-0.054, 0.0500), (-0.066, 0.0560), (-0.130, 0.0590), (-0.190, 0.0650), (-0.250, 0.0640), (-0.34, 0.0710), (-0.44, 0.0700), (-0.60, 0.0780)],
                    look.cloth, seed=3, fold=0.04)]
    for i, y in enumerate((-0.215, -0.285)):
        parts.append(sleeve(f"bande_{i}", [(y + 0.004, 0.0670 + 0.003 * i), (y, 0.0700 + 0.003 * i), (y - 0.034, 0.0710 + 0.003 * i), (y - 0.038, 0.0680 + 0.003 * i)],
                            look.accent, seed=3, fold=0.02))
    return parts


def _rolled(look):
    """Gant à manchette évasée, avant-bras nu, manche roulée au coude."""
    return [_skin(look, 0.42),
            sleeve("manchette", [(0.006, 0.0375), (-0.024, 0.0390), (-0.052, 0.0520), (-0.060, 0.0530)], look.glove, seed=1, fold=0.03, flip=True),
            sleeve("revers", [(-0.222, 0.0640), (-0.230, 0.0750), (-0.275, 0.0790), (-0.300, 0.0770)], _lit(look.cloth, 1.35), seed=4, fold=0.05),
            sleeve("manche", [(-0.290, 0.0720), (-0.350, 0.0800), (-0.440, 0.0760), (-0.60, 0.0850)], look.cloth, seed=6)]


def _lit(color, k):
    return tuple(min(1.0, c * k) for c in color)


def _skin(look, length):
    """Poignet fin, puis le muscle qui s'élargit vers le coude."""
    shape = [(0.012, 0.0250, 0.0310), (-0.030, 0.0265, 0.0320), (-0.090, 0.0330, 0.0375), (-0.170, 0.0430, 0.0460),
             (-0.250, 0.0500, 0.0520), (-0.420, 0.0520, 0.0540)]
    kept = [s for s in shape if -s[0] <= length + 1e-6]
    return limb("avant_bras", [Slice((0, y, 0), high, wide) for y, wide, high in kept], (0, 0, 1),
                [flat_material("peau", look.skin)], bevel=0.55)


def sleeve(name, slices, color, torn=0.0, seed=0, fold=0.07, flip=False):
    """Manche ouverte : [(y, rayon)…] du poignet au coude. `torn` : profondeur des déchirures du bord (m) ;
    `fold` : ampleur des plis ; `flip` : l'ouverture visible est côté coude (manchette)."""
    rng = random.Random(seed)
    materials = [flat_material(name, color), flat_material(f"{name}_dedans", tuple(c * 0.45 for c in color))]
    bm = bmesh.new()
    rings = [_ring(bm, y, radius, rng, fold, torn if i == 0 else 0.0) for i, (y, radius) in enumerate(slices)]
    for near, far in zip(rings, rings[1:]):
        _bridge(bm, near, far, 0)
    _close(bm, rings[-1 if flip else 0], 1 if flip else -1)
    return link(name, bm, materials)


def _ring(bm, y, radius, rng, fold, torn):
    ring = []
    for k in range(SIDES):
        a = 2 * math.pi * k / SIDES
        wave = 1 + fold * (math.sin(2 * a + y * 38) + rng.uniform(-0.6, 0.6))
        rip = torn * rng.uniform(-1.0, 0.6) * (1 if k % 2 else 0.3)
        ring.append(bm.verts.new((math.cos(a) * radius * wave * 0.94, y + rip, math.sin(a) * radius * wave * 1.04)))
    return ring


def _bridge(bm, near, far, material):
    for k in range(SIDES):
        n = (k + 1) % SIDES
        for corners in ((near[k], near[n], far[n]), (near[k], far[n], far[k])):
            bm.faces.new(corners).material_index = material


def _close(bm, rim, inward):
    """Épaisseur du tissu puis fond sombre, en retrait dans l'ouverture."""
    inner = [bm.verts.new((v.co.x * 0.90, v.co.y + inward * 0.002, v.co.z * 0.90)) for v in rim]
    deep = [bm.verts.new((v.co.x * 0.86, v.co.y + inward * 0.018, v.co.z * 0.86)) for v in rim]
    _bridge(bm, inner, rim, 0)
    _bridge(bm, deep, inner, 1)
    bm.faces.new(deep).material_index = 1
