"""Vêtements : des tubes de tissu ouverts, dont les tranches ondulent pour faire des plis taillés par plans."""
import math
import random

import bmesh
from mathutils import Vector

from ..limb import link
from ..materials import flat_material

SIDES = 14
BOXY = 2.5  # 2 : ellipse ; au-delà, des faces plus plates


def tint(color, k):
    return tuple(min(1.0, c * k) for c in color)


def cloth(name, slices, color, across=(1, 0, 0), fold=0.05, torn=(0.0, 0.0), seed=0, sides=SIDES, boxy=BOXY):
    """Tube de tissu : `slices` = [(centre, demi-largeur le long de `across`, demi-épaisseur)…].
    `torn` : profondeur des déchirures au premier et au dernier bord (m)."""
    rng = random.Random(seed)
    points = [Vector(s[0]) for s in slices]
    bm = bmesh.new()
    rings = []
    for i, (_, wide, deep) in enumerate(slices):
        along = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        side = (Vector(across) - along * Vector(across).dot(along)).normalized()
        rip = torn[0] if i == 0 else torn[1] if i == len(slices) - 1 else 0.0
        rings.append(_ring(bm, points[i], along, side, wide, deep, rng, fold, rip, sides, boxy))
    for near, far in zip(rings, rings[1:]):
        _bridge(bm, near, far, 0)
    _hem(bm, rings[0], points[1] - points[0])
    _hem(bm, rings[-1], points[-2] - points[-1])
    return link(name, bm, [flat_material(name, color), flat_material(f"{name}_dedans", tint(color, 0.45))])


def _ring(bm, center, along, side, wide, deep, rng, fold, rip, sides, boxy):
    front = side.cross(along)
    ring = []
    for k in range(sides):
        a = 2 * math.pi * (k + 0.5) / sides
        c, s = math.cos(a), math.sin(a)
        wave = 1 + fold * (rng.uniform(-1, 1) + 0.6 * math.sin(3 * a + center.z * 30))
        jag = rip * rng.uniform(-1.0, 0.7) * (1 if k % 2 else 0.25)
        ring.append(bm.verts.new(center + side * (math.copysign(abs(c) ** (2 / boxy), c) * wide * wave)
                                 + front * (math.copysign(abs(s) ** (2 / boxy), s) * deep * wave) + along * jag))
    return ring


def _bridge(bm, near, far, material):
    count = len(near)
    for k in range(count):
        n = (k + 1) % count
        flip = k % 2 == 0
        first = (near[k], near[n], far[n]) if flip else (near[k], near[n], far[k])
        second = (near[k], far[n], far[k]) if flip else (near[n], far[n], far[k])
        for corners in (first, second):
            bm.faces.new(corners).material_index = material


def _hem(bm, rim, inward):
    """Épaisseur du tissu puis fond sombre en retrait."""
    center = sum((v.co for v in rim), Vector()) / len(rim)
    inward = inward.normalized()
    rings = [[bm.verts.new(center + (v.co - center) * k + inward * d) for v in rim] for k, d in ((0.93, 0.002), (0.88, 0.022))]
    _bridge(bm, rings[0], rim, 0)
    _bridge(bm, rings[1], rings[0], 1)
    bm.faces.new(rings[1]).material_index = 1
