"""Parabole rouillée sur son pylône à quatre pieds, plots de béton. 5,5 m de haut, elle vise vers +x.
Référence : art/concepts/decors/flore-gaia-industriel-neige.jpg."""
import math

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
SIDES, RADIUS = 14, 2.1
HUB = Vector((0.35, 0, 3.5))
AIM = Vector((0.86, 0, 0.51))
ACROSS = Vector((0, 1, 0))
RISE = AIM.cross(ACROSS)
AXES = ((1, 0, 0), (0, 1, 0), UP)


def build():
    quads = Quads()
    grey, dark, rust = flat_material("tole_parabole", (0.52, 0.51, 0.49)), flat_material("tole_sombre", (0.33, 0.35, 0.38)), flat_material("rouille", (0.55, 0.30, 0.18))
    _dish(quads, grey, dark, rust)
    for k in range(3):
        angle = math.pi / 2 + k * 2 * math.pi / 3
        quads.beam(_rim(angle, 0.80), HUB + AIM * 1.75, 0.09, dark)
    quads.beam(HUB + AIM * 1.55, HUB + AIM * 2.0, 0.28, rust)
    quads.beam(HUB - AIM * 0.55, HUB + AIM * 0.05, 0.55, dark)
    _legs(quads, dark, rust)
    return [quads.build("parabole")]


def _rim(angle, share):
    """Point de la coupe : `share` = 0 au centre, 1 au bord."""
    around = ACROSS * math.cos(angle) + RISE * math.sin(angle)
    return HUB + around * RADIUS * share + AIM * 0.62 * share * share


def _dish(quads, grey, dark, rust):
    for k in range(SIDES):
        a, b = (2 * math.pi * i / SIDES for i in (k, k + 1))
        for low, high in ((0.0, 0.5), (0.5, 0.93), (0.93, 1.0)):
            corners = [_rim(a, low), _rim(b, low), _rim(b, high), _rim(a, high)] if low else [_rim(a, 0), _rim(b, high), _rim(a, high)]
            middle = sum(corners, Vector()) / len(corners)
            normal = (AIM * 1.2 + (HUB - middle) * 0.45).normalized()
            metal = rust if low == 0.93 or (low == 0.5 and k in (3, 4, 9)) else grey
            quads.face(corners, normal, metal)
            quads.face([p - AIM * 0.09 for p in corners[::-1]], -normal, dark)


def _legs(quads, dark, rust):
    quads.box((0, 0, 1.75), AXES, (0.6, 0.6, 2.6), dark)
    for sx in (-1, 1):
        for sy in (-1, 1):
            foot, top = Vector((sx * 1.15, sy * 1.15, 0.3)), Vector((sx * 0.4, sy * 0.4, 2.9))
            quads.beam(foot, top, 0.18, dark)
            quads.box((sx * 1.15, sy * 1.15, 0.1), AXES, (0.62, 0.62, 0.6), flat_material("plot", (0.50, 0.50, 0.47)))
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        at = lambda c: Vector((c[0] * 0.83, c[1] * 0.83, 1.42))  # noqa: E731
        quads.beam(at(a), at(b), 0.12, rust)
    quads.box((0, 0, 3.0), AXES, (1.0, 1.0, 0.3), rust)
