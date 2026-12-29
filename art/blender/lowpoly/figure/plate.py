"""Plaques et nappes : revers de col, coques, manteau ouvert devant."""
import math
import random

import bmesh
from mathutils import Vector

from ..limb import Slice, limb, link
from ..materials import flat_material
from .cloth import tint


def plate(name, points, depth, color):
    """Polygone plein dans l'espace, épaissi du vecteur `depth`."""
    bm = bmesh.new()
    front = [bm.verts.new(Vector(p)) for p in points]
    back = [bm.verts.new(v.co + Vector(depth)) for v in front]
    bm.faces.new(front)
    bm.faces.new(back[::-1])
    for k in range(len(front)):
        n = (k + 1) % len(front)
        bm.faces.new((front[k], back[k], back[n], front[n]))
    return link(name, bm, [flat_material(name, color)])


def hoop(name, center, radius, thick, color, tall=1.0, sides=14):
    """Anneau de face (monture de lunettes, boucle)."""
    points = [(center[0] + math.cos(a) * radius, center[1], center[2] + math.sin(a) * radius * tall) for a in (2 * math.pi * k / sides for k in range(sides + 1))]
    return limb(name, [Slice(p, thick, thick) for p in points], (0, 1, 0), [flat_material(name, color)])


def band_outline(start, end, width):
    """Contour d'une bande droite, pour `decal` : de (x, z) à (x, z)."""
    a, b = Vector(start), Vector(end)
    side = Vector((-(b - a).y, (b - a).x)).normalized() * width / 2
    return [tuple(p) for p in (a + side, b + side, b - side, a - side)]


def open_coat(name, rows, color, lining, torn=0.0, seed=0, fold=0.03, columns=17, thick=0.012):
    """Pan de tissu ouvert devant : `rows` = [(z, y, demi-largeur, demi-profondeur, demi-ouverture)…] de haut en bas."""
    rng = random.Random(seed)
    bm = bmesh.new()
    outer, inner = [], []
    for i, (z, y, wide, deep, gap) in enumerate(rows):
        first = math.asin(min(0.95, gap / wide))
        line, lined = [], []
        for k in range(columns):
            a = first + (2 * math.pi - 2 * first) * k / (columns - 1)
            wave = 1 + (fold * rng.uniform(-1, 1) if 0 < k < columns - 1 else 0)
            s, c = math.sin(a), math.cos(a)
            x, forward = math.copysign(abs(s) ** 0.8, s) * wide * wave, math.copysign(abs(c) ** 0.8, c) * deep * wave
            drop = torn * rng.uniform(0, 1.4) * (1 if k % 2 else 0.2) if i == len(rows) - 1 else 0
            line.append(bm.verts.new((x, y + forward, z - drop)))
            shrink = 1 - thick / max(wide, deep)
            lined.append(bm.verts.new((x * shrink, y + forward * shrink, z - drop)))
        outer.append(line)
        inner.append(lined)
    _sheet(bm, outer, 0)
    _sheet(bm, inner, 1)
    rims = [(outer[0], inner[0]), (outer[-1], inner[-1]), ([r[0] for r in outer], [r[0] for r in inner]), ([r[-1] for r in outer], [r[-1] for r in inner])]
    for edge, other in rims:
        for k in range(len(edge) - 1):
            bm.faces.new((edge[k], edge[k + 1], other[k + 1], other[k])).material_index = 0
    return link(name, bm, [flat_material(name, color), flat_material(f"{name}_doublure", lining or tint(color, 0.5))])


def _sheet(bm, rows, material):
    for low, high in zip(rows, rows[1:]):
        for k in range(len(low) - 1):
            quad = (low[k], low[k + 1], high[k + 1], high[k])
            halves = ((quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])) if k % 2 else ((quad[0], quad[1], quad[3]), (quad[1], quad[2], quad[3]))
            for corners in halves:
                bm.faces.new(corners).material_index = material
