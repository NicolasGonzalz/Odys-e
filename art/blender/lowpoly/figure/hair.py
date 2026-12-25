"""Cheveux : une calotte qui suit le crâne, et des mèches taillées en pointe posées dessus (cotes de head.py, cm)."""
import bmesh
from mathutils import Vector

from ..limb import Slice, limb, link
from ..materials import flat_material
from .cloth import tint
from .head import CROWN, RINGS, shaped


def tones(color):
    return [flat_material(f"cheveux_{i}", tint(color, k)) for i, k in enumerate((0.72, 1.0, 1.35))]


def cap(look, hairline, puff=0.7, dome=False):
    """Calotte : `hairline` = hauteur (cm) du bord des cheveux pour chacune des sept colonnes, du front à la nuque.
    `dome` : sommet bien rond, pour un crâne que rien d'autre ne recouvre."""
    bm = bmesh.new()
    columns = [[shaped(look, RINGS[r][c]) for r in range(len(RINGS))] for c in range(7)]
    grid = [_column(points, low, puff) for points, low in zip(columns, hairline)]
    full = grid + [[Vector((-p.x, p.y, p.z)) for p in column] for column in grid[5:0:-1]]
    peak = Vector(CROWN) + Vector((0, 0, puff * (0.7 if dome else 1.4)))
    if dome:
        full = [[*column, column[-1].lerp(peak, 0.48) + Vector((0, 0, 0.75))] for column in full]
    rows = [[bm.verts.new(p) for p in column] for column in full]
    top = bm.verts.new(peak)
    for k, column in enumerate(rows):
        following = rows[(k + 1) % len(rows)]
        for i in range(len(column) - 1):
            bm.faces.new((column[i], following[i], following[i + 1], column[i + 1])).material_index = 1
        bm.faces.new((column[-1], following[-1], top)).material_index = 1
    bm.faces.new([column[0] for column in rows][::-1]).material_index = 0
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    return link("calotte", bm, tones(look.hair))


def _column(points, low, puff):
    """La colonne du crâne au-dessus de `low`, gonflée, en quatre points."""
    high = points[-1].z
    column = []
    for i in range(4):
        z = low + (high - low) * i / 3
        a, b = next(((p, q) for p, q in zip(points, points[1:]) if p.z <= z <= q.z), (points[-2], points[-1]))
        at = a.lerp(b, min(1.0, max(0.0, (z - a.z) / max(0.01, b.z - a.z))))
        out = Vector((at.x, at.y + 0.8, (at.z - 12) * 0.5)).normalized()
        column.append(at + out * puff * (0.35 if i == 0 else 1.0))
    return column


def lock(look, base, bend, tip, width, tone=1, thick=0.45):
    """Une mèche : large à la racine, en lame, qui finit en pointe."""
    base, bend, tip = Vector(base), Vector(bend), Vector(tip)
    mid = base.lerp(bend, 0.55)
    outward = Vector((bend.x, bend.y + 0.8, (bend.z - 10) * 0.6)).normalized()
    along = (tip - base).normalized()
    across = along.cross(outward).normalized()
    slices = [Slice(tuple(base), width * 0.75, width * thick, tone), Slice(tuple(mid), width, width * thick, tone),
              Slice(tuple(bend), width * 0.85, width * thick * 0.8, tone), Slice(tuple(bend.lerp(tip, 0.6)), width * 0.45, width * thick * 0.5, tone),
              Slice(tuple(tip), width * 0.05, width * 0.05, tone)]
    return limb("meche", slices, tuple(across), tones(look.hair), bevel=0.3)
