"""Ce que la crue a laissé contre un trottoir : caisses de bois, planches, un meuble éventré, un panneau tordu. 3 m de large."""
import math
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.7, 0.5)


def build():
    rng, quads = random.Random(8), Quads()
    woods = [flat_material("bois_caisse", (0.52, 0.34, 0.19)), flat_material("bois_mouille", (0.34, 0.24, 0.17))]
    hollow, metal, moss = flat_material("fond_sombre", (0.13, 0.11, 0.11)), flat_material("panneau_tordu", (0.44, 0.46, 0.44)), flat_material("mousse", (0.30, 0.40, 0.16))
    _crate(quads, (0.3, 0.2, 0.52), 1.0, 0.35, 0.10, woods, hollow)
    _crate(quads, (-0.75, -0.35, 0.36), 0.7, 1.1, -0.35, woods, hollow)
    _crate(quads, (0.15, 0.05, 1.28), 0.55, 0.9, 0.0, woods, hollow)
    for k in range(9):
        angle, at = rng.uniform(0, math.tau), Vector((rng.uniform(-1.5, 1.5), rng.uniform(-1.2, 1.2), rng.uniform(0.04, 0.12)))
        along = Vector((math.cos(angle), math.sin(angle), rng.uniform(-0.04, 0.12))).normalized()
        side = along.cross(UP).normalized()
        quads.box(at, (along, side, along.cross(side)), (rng.uniform(0.9, 2.1), rng.uniform(0.14, 0.26), 0.05), woods[k % 2])
    along = Vector((0.5, 0.75, 0.45)).normalized()
    side = along.cross(UP).normalized()
    quads.box((-0.4, 0.9, 0.35), (along, side, along.cross(side)), (1.5, 0.9, 0.04), metal)
    quads.box((0.32, 0.22, 1.03), ((1, 0, 0), (0, 1, 0), UP), (0.75, 0.6, 0.05), moss)
    return [quads.build("caisses")]


def _crate(quads, center, size, yaw, tilt, woods, hollow):
    along = Vector((math.cos(yaw), math.sin(yaw), tilt)).normalized()
    side = UP.cross(along).normalized()
    axes = (along, side, along.cross(side))
    center = Vector(center)
    quads.box(center, axes, (size * 0.92,) * 3, hollow)
    for k in range(3):
        for way in (-1, 1):
            out, across, run = axes[k], axes[(k + 1) % 3], axes[(k + 2) % 3]
            for j in range(4):
                spot = center + out * way * size * 0.48 + across * size * (-0.375 + 0.25 * j)
                quads.box(spot, (out, across, run), (0.05, size * 0.225, size), woods[(j + k) % 2])
