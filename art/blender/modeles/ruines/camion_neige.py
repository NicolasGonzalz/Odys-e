"""Camion militaire abandonné sous la neige : capot fuyant, cabine à montants, vitres givrées en retrait dans leur cadre, bâche
affaissée, pneus à plat. 7 m de long, l'avant vers +x. Référence : zone-4-site-des-portes-lieux.jpeg (L'Avant-poste)."""
import math
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import Quads
from lowpoly.snowy import AXES, blanket, drift, icicles

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.8, 0.35)

BACK, DASH, NOSE = 0.70, 2.10, 3.46        # dos de la cabine, pied du pare-brise, calandre
SILL, ROOF, HALF = 1.66, 2.42, 1.02        # bas des vitres, bas du toit, demi-largeur
RAKE = 0.18                                # recul du haut du pare-brise
AXLES, WHEEL_Y, WHEEL_R = (2.75, -1.05, -2.45), 0.94, 0.52
ARCH = [(-1.16, 1.65), (-1.1, 2.45), (-0.62, 2.88), (0, 3.0), (0.62, 2.88), (1.1, 2.45), (1.16, 1.65)]


def build():
    rng, quads = random.Random(3), Quads()
    look = {"khaki": flat_material("kaki", (0.31, 0.36, 0.22)), "shade": flat_material("kaki_sombre", (0.23, 0.27, 0.18)),
            "canvas": flat_material("bache", (0.27, 0.31, 0.21)), "dark": flat_material("chassis", (0.17, 0.17, 0.18)),
            "glass": flat_material("vitre_givree", (0.42, 0.52, 0.58)), "rust": flat_material("rouille", (0.50, 0.27, 0.16)),
            "lamp": flat_material("phare_givre", (0.66, 0.74, 0.76))}
    _chassis(quads, look)
    _cabin(quads, look)
    _hood(quads, look)
    _nose(quads, look)
    for side in (-1, 1):
        _fender(quads, side, look)
        _door(quads, side, look)
    _bed(quads, look)
    _canvas(quads, look["canvas"])
    _snow(quads, rng)
    return [quads.build("camion")]


def _prism(quads, ring_a, ring_b, material):
    """Volume fermé entre deux contours qui ont autant de points."""
    a, b = [Vector(p) for p in ring_a], [Vector(p) for p in ring_b]
    middle = sum(a + b, Vector()) / (2 * len(a))
    count = len(a)
    faces = [a, b] + [[a[k], a[(k + 1) % count], b[(k + 1) % count], b[k]] for k in range(count)]
    for face in faces:
        normal = (face[1] - face[0]).cross(face[2] - face[0]).normalized()
        out = sum(face, Vector()) / len(face) - middle
        quads.face(face, normal if normal.dot(out) > 0 else -normal, material)


def _pane(quads, corners, border, frame, glass, inset=0.05):
    """Une vitre en retrait dans son cadre : le cadre, son épaisseur et la vitre se tiennent, sans jour."""
    outer = [Vector(c) for c in corners]
    middle = sum(outer, Vector()) / 4
    normal = (outer[1] - outer[0]).cross(outer[3] - outer[0]).normalized()
    normal = normal if normal.dot(middle - Vector((1.4, 0, 1.9))) > 0 else -normal
    along, up = (outer[1] - outer[0]).normalized() * border, (outer[3] - outer[0]).normalized() * border
    inner = [outer[0] + along + up, outer[1] - along + up, outer[2] - along - up, outer[3] + along - up]
    deep = [p - normal * inset for p in inner]
    for k in range(4):
        n = (k + 1) % 4
        quads.face([outer[k], outer[n], inner[n], inner[k]], normal, frame)
        quads.face([inner[k], inner[n], deep[n], deep[k]], (middle - (inner[k] + inner[n]) / 2).normalized(), frame)
    quads.face(deep, normal, glass)


def _chassis(quads, look):
    for y in (-0.42, 0.42):
        quads.box((-0.1, y, 0.78), AXES, (6.9, 0.14, 0.24), look["dark"])
    for x in AXLES:
        quads.beam((x, -WHEEL_Y, WHEEL_R - 0.06), (x, WHEEL_Y, WHEEL_R - 0.06), 0.16, look["dark"])
        quads.box((x, 0, 0.6), AXES, (0.34, 1.0, 0.26), look["dark"])  # lames de suspension
        for side in (-1, 1):
            _wheel(quads, x, side * WHEEL_Y, look)
    for side in (-1, 1):
        quads.box((0.1, side * 0.78, 0.76), AXES, (0.95, 0.62, 0.42), look["shade"])  # réservoirs
        quads.box((1.42, side * 0.86, 0.60), AXES, (0.9, 0.42, 0.07), look["dark"])   # marchepied
        for x in (1.05, 1.8):
            quads.box((x, side * 0.74, 0.72), AXES, (0.07, 0.3, 0.26), look["dark"])


def _cabin(quads, look):
    quads.box(((BACK + DASH) / 2, 0, (0.8 + SILL) / 2), AXES, (DASH - BACK, 2 * HALF, SILL - 0.8), look["khaki"])
    top = DASH - RAKE
    for side in (-1, 1):
        y = side * HALF
        _pane(quads, [(BACK, y, SILL), (DASH, y, SILL), (top, y, ROOF), (BACK, y, ROOF)], 0.13, look["khaki"], look["glass"])
        _pane(quads, [(DASH, y, SILL), (DASH, 0, SILL), (top, 0, ROOF), (top, y, ROOF)], 0.09, look["khaki"], look["glass"])
        quads.beam((DASH - 0.01, side * 0.2, SILL + 0.09), (DASH - 0.09, side * 0.72, SILL + 0.42), 0.035, look["dark"])  # essuie-glace
    quads.face([(BACK, -HALF, SILL), (BACK, HALF, SILL), (BACK, HALF, ROOF), (BACK, -HALF, ROOF)], (-1, 0, 0), look["khaki"])
    quads.box(((BACK + top) / 2 + 0.05, 0, ROOF + 0.05), AXES, (top - BACK + 0.24, 2 * HALF + 0.08, 0.12), look["shade"])


def _hood(quads, look):
    back = [(DASH - 0.02, -0.86, 0.85), (DASH - 0.02, 0.86, 0.85), (DASH - 0.02, 0.86, 1.62), (DASH - 0.02, 0.62, 1.74), (DASH - 0.02, -0.62, 1.74), (DASH - 0.02, -0.86, 1.62)]
    front = [(NOSE, -0.72, 0.85), (NOSE, 0.72, 0.85), (NOSE, 0.72, 1.44), (NOSE, 0.52, 1.56), (NOSE, -0.52, 1.56), (NOSE, -0.72, 1.44)]
    _prism(quads, back, front, look["khaki"])
    for side in (-1, 1):  # ouïes d'aération
        for k in range(4):
            x = 2.4 + 0.2 * k
            quads.box((x, side * (0.86 - 0.14 * (x - DASH) / (NOSE - DASH)), 1.36), AXES, (0.07, 0.05, 0.28), look["dark"])


def _nose(quads, look):
    quads.box((NOSE + 0.01, 0, 1.18), AXES, (0.06, 0.92, 0.54), look["dark"])
    for k in range(7):
        quads.box((NOSE + 0.05, -0.39 + 0.13 * k, 1.18), AXES, (0.05, 0.045, 0.56), look["shade"])
    quads.box((NOSE + 0.22, 0, 0.76), AXES, (0.16, 2.24, 0.28), look["shade"])
    for side in (-1, 1):
        quads.box((NOSE + 0.05, side * 0.42, 0.78), AXES, (0.3, 0.14, 0.18), look["dark"])  # le pare-chocs tient au châssis
        _disc(quads, (NOSE + 0.42 - 0.36, side * 0.94, 1.16), 0.15, 0.16, look["shade"], look["lamp"])


def _disc(quads, center, radius, depth, rim, face):
    """Un phare rond tourné vers l'avant."""
    x, y, z = center
    ring = [(math.cos(k * math.tau / 10), math.sin(k * math.tau / 10)) for k in range(10)]
    _prism(quads, [(x - depth, y + c * radius, z + s * radius) for c, s in ring], [(x, y + c * radius, z + s * radius) for c, s in ring], rim)
    quads.face([(x + 0.012, y + c * radius * 0.78, z + s * radius * 0.78) for c, s in ring], (1, 0, 0), face)


def _fender(quads, side, look):
    """L'aile : une bande coudée au-dessus de la roue, soudée au capot et à la cabine."""
    line = [(2.06, 0.62), (2.16, 1.02), (2.42, 1.24), (3.10, 1.24), (3.40, 1.06), (3.50, 0.86)]
    inner, outer, thick = side * 0.66, side * 1.14, 0.07
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        ring = lambda y: [(ax, y, az), (bx, y, bz), (bx, y, bz - thick), (ax, y, az - thick)]  # noqa: E731, B023
        _prism(quads, ring(inner), ring(outer), look["shade"])
    quads.face([(x, side * 0.70, z) for x, z in line], (0, side, 0), look["dark"])  # le fond du passage de roue
    quads.box((3.40, side * 0.84, 1.06), AXES, (0.14, 0.42, 0.18), look["shade"])   # le socle du phare


def _door(quads, side, look):
    y = side * (HALF + 0.004)
    for x in (0.86, 1.92):
        quads.box((x, y, 1.24), AXES, (0.025, 0.02, 0.80), look["dark"])
    quads.box((1.39, y, 0.85), AXES, (1.06, 0.02, 0.025), look["dark"])
    quads.box((1.04, side * (HALF + 0.02), 1.46), AXES, (0.18, 0.05, 0.05), look["dark"])
    foot, arm = Vector((1.98, side * HALF, 1.70)), Vector((2.10, side * 1.30, 1.95))
    quads.beam(foot, arm, 0.035, look["dark"])
    quads.beam(foot + Vector((-0.05, 0, 0.45)), arm + Vector((0, 0, 0.12)), 0.03, look["dark"])
    quads.box(arm + Vector((0, 0, 0.06)), AXES, (0.05, 0.20, 0.34), look["dark"])


def _bed(quads, look):
    quads.box((-1.55, 0, 1.02), AXES, (4.2, 2.3, 0.16), look["shade"])
    for x in (-3.2, -1.75, -0.2):
        quads.box((x, 0, 0.91), AXES, (0.12, 2.1, 0.1), look["dark"])
    for side in (-1, 1):
        quads.box((-1.55, side * 1.13, 1.38), AXES, (4.2, 0.07, 0.62), look["khaki"])
        for k in range(6):
            quads.box((-3.45 + 0.76 * k, side * 1.175, 1.36), AXES, (0.09, 0.05, 0.66), look["shade"])
        quads.box((-3.68, side * 0.9, 0.88), AXES, (0.06, 0.24, 0.14), look["rust"])  # feux arrière
    quads.box((0.50, 0, 1.38), AXES, (0.08, 2.3, 0.62), look["khaki"])
    quads.box((-3.64, 0, 1.30), AXES, (0.07, 2.3, 0.46), look["khaki"])


def _canvas(quads, canvas):
    """La bâche sur ses arceaux, creusée entre eux sous le poids de la neige."""
    spans = [-3.6, -2.9, -2.2, -1.5, -0.8, -0.1, 0.52]
    ring = lambda k: [Vector((spans[k], y, z - (0.10 if k % 2 else 0) * (z > 2))) for y, z in ARCH]  # noqa: E731
    for k in range(len(spans) - 1):
        for (a, b), (c, d) in zip(zip(ring(k), ring(k)[1:]), zip(ring(k + 1), ring(k + 1)[1:])):
            out = Vector((0, (a.y + b.y) / 2, (a.z + b.z) / 2 - 2.0)).normalized()
            quads.face([a, c, d, b], out, canvas)
            quads.face([b, d, c, a], -out, canvas)
    quads.face([Vector((0.52, y, z)) for y, z in ARCH], (1, 0, 0), canvas)
    quads.face([Vector((0.51, y, z)) for y, z in ARCH], (-1, 0, 0), canvas)


def _snow(quads, rng):
    top = ROOF + 0.10
    blanket(quads, [(0.62, -1.04, top), (2.06, -1.04, top), (2.06, 1.04, top), (0.62, 1.04, top)], 0.2, rng, (3, 3))
    blanket(quads, [(2.12, -0.62, 1.72), (3.42, -0.52, 1.55), (3.42, 0.52, 1.55), (2.12, 0.62, 1.72)], 0.17, rng, (3, 3))
    for side in (-1, 1):
        for (y0, z0), (y1, z1) in (((1.08, 2.38), (0.54, 2.86)), ((0.66, 2.78), (0.0, 2.92))):
            blanket(quads, [(-3.6, side * y0, z0), (0.52, side * y0, z0), (0.52, side * y1, z1), (-3.6, side * y1, z1)], 0.24, rng, (6, 1))
        blanket(quads, [(2.42, side * 0.82, 1.23), (3.10, side * 0.82, 1.23), (3.10, side * 1.12, 1.23), (2.42, side * 1.12, 1.23)], 0.09, rng, (2, 1))
    icicles(quads, (NOSE + 0.22, -1.0, 0.64), (NOSE + 0.22, 1.0, 0.64), 8, 0.3, rng)
    for side in (-1, 1):
        icicles(quads, (-3.4, side * 1.15, 1.08), (0.4, side * 1.15, 1.08), 9, 0.3, rng)
    drift(quads, (-1.75, -1.35, 0.03), (3.4, 1.5, 0.5), rng)
    drift(quads, (3.2, 1.25, 0.03), (1.9, 1.4, 0.38), rng)


def _wheel(quads, x, y, look):
    """Pneu à plat, jante creuse et moyeu."""
    out, wide = (1 if y > 0 else -1), 0.15
    turn = [(math.cos(k * math.tau / 14), math.sin(k * math.tau / 14)) for k in range(14)]
    height = lambda s, r: max(0.0, WHEEL_R - 0.06 + s * r)  # noqa: E731
    at = lambda r, side: [(x + c * r, side, height(s, r)) for c, s in turn]  # noqa: E731
    _prism(quads, at(WHEEL_R, y - wide), at(WHEEL_R, y + wide), look["dark"])
    outer = y + out * (wide + 0.012)
    quads.face(at(0.30, outer), (0, out, 0), look["rust"])
    quads.box((x, y + out * (wide + 0.03), WHEEL_R - 0.06), AXES, (0.17, 0.09, 0.17), look["shade"])
