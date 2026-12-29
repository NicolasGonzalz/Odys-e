"""Barque de pêcheur échouée, bordés disjoints, un banc cassé. 4 m (la proue vers +x).

Référence : art/concepts/ambiances/zones-1-3-5-lieux.jpeg (Les Villages sur pilotis).
"""
from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

CENTERED = False
# Du tableau arrière à la proue : (x, demi-largeur en haut, demi-largeur au fond, hauteur du bord, hauteur du fond)
RIBS = ((-2.0, 0.55, 0.38, 0.55, 0.04), (-1.1, 0.72, 0.48, 0.50, 0.0), (0.0, 0.76, 0.50, 0.50, 0.0), (1.1, 0.58, 0.34, 0.58, 0.02), (2.1, 0.05, 0.03, 0.82, 0.18))


def build():
    quads = Quads()
    out, mid, inside = (flat_material(n, c) for n, c in (("bordage", (0.40, 0.29, 0.23)), ("bordage_clair", (0.49, 0.36, 0.28)), ("barque_dedans", (0.29, 0.22, 0.20))))
    for a, b in zip(RIBS, RIBS[1:]):
        for side in (-1, 1):
            for low, high, tone in ((0.0, 0.48, out), (0.52, 1.0, mid)):
                corners = [_side(a, side, low), _side(b, side, low), _side(b, side, high), _side(a, side, high)]
                normal = Vector((0, side, 0.25)).normalized()
                quads.face(corners[::side], normal, tone)
                quads.face(corners[::-side], -normal, inside)
            quads.beam(_side(a, side, 1.0), _side(b, side, 1.0), 0.07, mid)
        quads.face([_side(a, -1, 0), _side(a, 1, 0), _side(b, 1, 0), _side(b, -1, 0)], UP, inside)
    stern = RIBS[0]
    quads.box((-2.0, 0, 0.31), ((1, 0, 0), (0, 1, 0), UP), (0.06, 1.0, 0.52), out)
    for x, wide in ((-1.2, 1.30), (0.35, 1.38)):
        quads.box((x, 0, stern[3] - 0.17), ((1, 0, 0), (0, 1, 0), UP), (0.26, wide, 0.04), mid)
    return [quads.build("barque")]


def _side(rib, side, up):
    x, top, bottom, high, low = rib
    return Vector((x, side * (bottom + (top - bottom) * up), low + (high - low) * up))
