"""Tête : un visage taillé par plans (mâchoire, pommettes, arcades), symétrique, décrit point par point.

Cotes en centimètres autour du crâne : x côté, y devant, z au-dessus du menton. `HeadLook` donne ce qui change
d'un survivant à l'autre.
"""
from dataclasses import dataclass, field

import bmesh
from mathutils import Vector

from ..limb import Slice, limb, link
from ..materials import flat_material
from .cloth import tint
from .decal import decal

CM = 0.01
# Une ligne par hauteur ; sept points du milieu du visage (x = 0) au milieu de la nuque.
RINGS = (
    ((0, 8.3, 0.0), (1.8, 8.0, 0.1), (3.6, 6.2, 0.9), (5.4, 2.8, 2.7), (6.1, -0.8, 4.4), (5.0, -5.0, 4.6), (0, -7.0, 4.2)),
    ((0, 9.1, 1.8), (1.8, 8.7, 1.9), (4.1, 6.7, 2.6), (6.0, 3.0, 4.2), (6.7, -0.8, 6.0), (5.7, -6.2, 6.4), (0, -8.6, 6.3)),
    ((0, 8.8, 3.1), (1.9, 8.5, 3.1), (4.5, 6.8, 3.9), (6.3, 3.2, 5.3), (7.0, -0.8, 7.4), (6.3, -6.8, 7.9), (0, -9.4, 8.0)),
    ((0, 9.8, 4.4), (2.0, 9.1, 4.4), (4.8, 6.9, 5.1), (6.6, 3.4, 6.6), (7.2, -0.8, 8.8), (6.8, -7.2, 9.4), (0, -9.9, 9.6)),
    ((0, 9.5, 6.2), (1.7, 9.2, 6.2), (5.2, 7.3, 7.0), (7.0, 3.8, 8.0), (7.5, -0.8, 10.0), (7.1, -7.5, 10.6), (0, -10.3, 10.8)),
    ((0, 9.4, 8.6), (1.6, 8.9, 8.6), (5.5, 7.4, 8.7), (7.3, 4.0, 9.2), (7.6, -0.8, 11.2), (7.3, -7.6, 11.8), (0, -10.5, 12.0)),
    ((0, 9.2, 10.4), (1.6, 8.3, 10.4), (5.0, 7.0, 10.4), (7.0, 4.0, 10.6), (7.6, -0.8, 12.2), (7.4, -7.7, 13.0), (0, -10.6, 13.2)),
    ((0, 10.0, 12.2), (1.9, 9.8, 12.2), (5.3, 8.2, 12.1), (7.2, 4.1, 12.2), (7.7, -0.8, 13.6), (7.4, -7.6, 14.4), (0, -10.4, 14.6)),
    ((0, 9.6, 15.6), (2.4, 9.3, 15.6), (5.2, 7.6, 15.4), (7.2, 3.6, 15.4), (7.6, -1.0, 15.9), (7.1, -7.3, 16.6), (0, -9.8, 16.8)),
    ((0, 7.2, 19.4), (2.2, 6.9, 19.4), (4.6, 5.4, 19.2), (6.1, 2.4, 19.2), (6.4, -1.4, 19.4), (5.7, -6.0, 19.4), (0, -8.0, 19.4)),
)
CROWN = (0, -0.8, 21.8)


@dataclass
class HeadLook:
    skin: tuple
    hair: tuple
    iris: tuple = (0.22, 0.14, 0.09)
    jaw: float = 1.0        # largeur de la mâchoire
    width: float = 1.0
    brow: float = 0.55      # épaisseur des sourcils (cm)
    brow_drop: float = 0.5  # les sourcils descendent vers le nez (sévère) ou remontent (< 0, triste)
    lips: float = 1.0       # épaisseur des lèvres
    lip_color: tuple = None
    lid: float = 0.0        # paupière tombante (cm)
    frown: float = 0.0      # les coins de la bouche tombent (cm)
    marks: list = field(default_factory=list)


def head(look, at, scale=1.0):
    """Toutes les pièces de la tête nue, menton à `at` (m)."""
    skull = _skull(look)
    parts = [skull, _nose(look)]
    for side in (-1, 1):
        parts += [_ear(look, side), *_eye(look, side), _brow(look, side)]
    parts += _mouth(look, skull)
    place(parts, at, scale)
    return parts


def place(parts, at, scale=1.0):
    """Des centimètres autour du crâne aux mètres du corps."""
    for obj in parts:
        for v in obj.data.vertices:
            v.co = Vector(at) + v.co * CM * scale


def shaped(look, point):
    """Applique la carrure du visage à un point du crâne moyen."""
    x, y, z = point
    low = max(0.0, 1 - z / 8.0)
    return Vector((x * look.width * (1 + (look.jaw - 1) * low), y, z))


def _skull(look):
    bm = bmesh.new()
    rows = []
    for ring in RINGS:
        right = [bm.verts.new(shaped(look, p)) for p in ring]
        left = [bm.verts.new(shaped(look, (-x, y, z))) for x, y, z in ring[1:-1]]
        rows.append(right + left[::-1])
    count = len(rows[0])
    for low, high in zip(rows, rows[1:]):
        for k in range(count):
            n = (k + 1) % count
            bm.faces.new((low[k], low[n], high[n], high[k]))
    crown = bm.verts.new(CROWN)
    for k in range(count):
        bm.faces.new((rows[-1][k], rows[-1][(k + 1) % count], crown))
    bm.faces.new(rows[0][::-1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    return link("crane", bm, [flat_material("peau", look.skin)])


def _nose(look):
    """Arête, deux flancs, dessous dans l'ombre."""
    bm = bmesh.new()
    top, tip, base = ((0, 9.5, 11.6), (0, 12.0, 7.3), (0, 10.3, 6.1))
    pts = [bm.verts.new(p) for p in (top, tip, base, (1.0, 8.6, 11.2), (0.75, 11.4, 7.7), (1.9, 9.2, 6.7), (-1.0, 8.6, 11.2), (-0.75, 11.4, 7.7), (-1.9, 9.2, 6.7))]
    t, p, b, r0, r1, r2, l0, l1, l2 = pts
    for corners, tone in (((t, r0, r1), 0), ((t, r1, p), 1), ((t, p, l1), 1), ((t, l1, l0), 0), ((r0, r2, r1), 0), ((l0, l1, l2), 0),
                          ((r1, r2, b, p), 2), ((l1, p, b, l2), 2), ((r0, l0, l2, b, r2), 2), ((t, l0, r0), 0)):
        bm.faces.new(corners).material_index = tone
    return link("nez", bm, [flat_material("peau", look.skin), flat_material("peau_claire", tint(look.skin, 1.08)),
                            flat_material("peau_ombre", tint(look.skin, 0.78))])


def _ear(look, side):
    x = 7.6 * look.width
    return limb("oreille", [Slice((side * (x - 0.6), 0.2, 9.6), 1.5, 0.5), Slice((side * (x + 0.1), -0.4, 9.7), 2.6, 0.9),
                            Slice((side * (x + 1.0), -1.4, 10.0), 2.7, 0.9), Slice((side * (x + 1.1), -2.2, 10.1), 1.9, 0.5)],
                (0, 0.15, 1), [flat_material("peau_oreille", tint(look.skin, 0.93))])


def _eye(look, side):
    """Œil en amande : blanc, iris, pupille, et la paupière en trait épais."""
    w, lid = look.width, look.lid
    y = lambda x: 9.0 - 0.42 * (abs(x) - 1.6)  # le plan de l'orbite, vu de dessus
    white = [(1.75, 10.1), (2.6, 10.95 - lid), (4.0, 11.0 - lid), (4.95, 10.45), (3.9, 9.65), (2.5, 9.65)]
    iris = [(2.65, 10.95 - lid), (3.95, 10.98 - lid), (4.05, 10.2), (3.6, 9.68), (2.95, 9.68), (2.55, 10.2)]
    pupil = [(2.98, 10.8 - lid), (3.62, 10.8 - lid), (3.62, 10.0), (2.98, 10.0)]
    line = [(1.55, 10.05), (2.5, 11.15 - lid), (4.1, 11.2 - lid), (5.35, 10.5), (4.95, 10.35), (4.0, 10.85 - lid), (2.62, 10.8 - lid), (1.8, 10.05)]
    under = [(2.4, 9.62), (4.0, 9.60), (3.9, 9.45), (2.5, 9.45)]
    layers = ((white, (0.90, 0.88, 0.84), 0.0), (iris, look.iris, 0.07), (pupil, (0.05, 0.04, 0.04), 0.12), (line, (0.08, 0.06, 0.06), 0.16),
              (under, tint(look.skin, 0.62), 0.02))
    return [_flat(f"oeil_{i}", [(side * x * w, y(x) + out, z) for x, z in shape], color) for i, (shape, color, out) in enumerate(layers)]


def _flat(name, points, color, depth=0.5):
    """Petite plaque pleine tournée vers l'avant."""
    bm = bmesh.new()
    front = [bm.verts.new(p) for p in points]
    back = [bm.verts.new((x, y - depth, z)) for x, y, z in points]
    bm.faces.new(front)
    bm.faces.new(back[::-1])
    for k in range(len(front)):
        n = (k + 1) % len(front)
        bm.faces.new((front[k], back[k], back[n], front[n]))
    return link(name, bm, [flat_material(name, color)])


def _brow(look, side):
    w, drop, t = look.width, look.brow_drop, look.brow
    at = lambda x, y, z: (side * x * w, y, z)
    return limb("sourcil", [Slice(at(1.3, 10.05, 12.0 - drop), t * 0.75, 0.30), Slice(at(3.0, 9.45, 12.45 - drop * 0.35), t, 0.35),
                            Slice(at(4.8, 8.65, 12.65), t * 0.85, 0.35), Slice(at(6.0, 7.3, 12.25), t * 0.35, 0.25)],
                (0, 0, 1), [flat_material("sourcil", tint(look.hair, 0.85))])


def _mouth(look, skull):
    lip = look.lip_color or (look.skin[0] * 0.86, look.skin[1] * 0.70, look.skin[2] * 0.68)
    k, f = look.lips, look.frown
    upper = [(-2.3, 4.45 - f), (-0.9, 4.75 + 0.35 * k), (0, 4.65 + 0.30 * k), (0.9, 4.75 + 0.35 * k), (2.3, 4.45 - f), (0, 4.45)]
    lower = [(-2.0, 4.35 - f * 0.8), (0, 4.4), (2.0, 4.35 - f * 0.8), (1.0, 3.85 - 0.45 * k), (-1.0, 3.85 - 0.45 * k)]
    line = [(-2.6, 4.32 - f * 1.3), (-1.0, 4.52), (1.0, 4.52), (2.6, 4.32 - f * 1.3), (1.0, 4.34), (-1.0, 4.34)]
    return [decal("levre_haut", [skull], upper, tint(lip, 0.92), 0.12, grid=9), decal("levre_bas", [skull], lower, lip, 0.18, grid=9),
            decal("bouche", [skull], line, (0.20, 0.10, 0.09), 0.24, grid=9)]
