"""L'esplanade : dalles éclatées sur la terre, les deux battants de la porte blindée, fûts, caisse, lampadaires."""
import math

from mathutils import Vector

from ..materials import flat_material
from ..organic import tube
from ..shapes import bevel, box, cylinder
from . import FLOOR_Z, FRONT_X, MOUTH_X, ORIGIN_M

PLATE_M = 2.0
START_X, END_X = MOUTH_X + 1.0, 5.5
UP = Vector((0, 0, 1))


def forecourt(quads, rng):
    _earth(quads)
    _threshold(quads)
    _plates(quads, rng)
    _open_leaf(quads)
    _torn_leaf(quads)
    return _drums() + _crate() + _street_lamp(1) + _street_lamp(-1)


def _threshold(quads):
    """Seuil de béton entre le couloir et les dalles."""
    quads.box((MOUTH_X + 0.75, 0, 0.05), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.5, 4.5, 0.505), flat_material("seuil", (0.47, 0.46, 0.42)))


def half_width(x):
    """Demi-largeur de l'esplanade : elle s'évase entre les murs en aile."""
    return 5.7 + max(0.0, x - START_X) * 0.76


def _earth(quads):
    """La terre et la mousse sous les dalles, visibles dans les joints."""
    soil = flat_material("terre_joint", (0.36, 0.37, 0.21))
    a, b = half_width(START_X), half_width(END_X)
    quads.face([(START_X, -a, 0.17), (END_X, -b, 0.17), (END_X, b, 0.17), (START_X, a, 0.17)], UP, soil)
    for k in range(24):  # la terre a coulé devant les dalles, en langues inégales
        y0, y1 = -b + 2 * b * k / 24, -b + 2 * b * (k + 1) / 24
        reach = [1.7 + 0.8 * math.sin(y * 1.3) + 0.5 * math.sin(y * 2.9 + 1) for y in (y0, y1)]
        quads.face([(END_X, y0, 0.17), (END_X, y1, 0.17), (END_X + reach[1], y1, -0.03), (END_X + reach[0], y0, -0.03)], (0.1, 0, 1), soil)


def _corner(i, j):
    """Coin de la grille des dalles, bousculé (toujours pareil d'une dalle à sa voisine)."""
    a, b = math.sin(i * 12.9 + j * 78.2) * 43758.5, math.sin(i * 39.3 + j * 11.1) * 24634.6
    x = START_X + i * PLATE_M + (a - math.floor(a) - 0.5) * 0.7
    return Vector((max(START_X, min(END_X, x)), j * PLATE_M + (b - math.floor(b) - 0.5) * 0.7, 0))


def _plates(quads, rng):
    shades = [flat_material(f"dalle_{i}", (c, c * 0.975, c * 0.9)) for i, c in enumerate((0.55, 0.58, 0.61))]
    rows = int((END_X - START_X) / PLATE_M) + 1
    for i in range(rows):
        for j in range(-10, 10):
            corners = [_corner(i, j), _corner(i + 1, j), _corner(i + 1, j + 1), _corner(i, j + 1)]
            center = sum(corners, Vector()) / 4
            edge = abs(center.y) / half_width(center.x)
            if edge > 0.97 or rng.random() < 0.04 + 0.22 * max(0.0, edge - 0.6) + 0.25 * (i == rows - 1):
                continue
            pieces = [corners] if rng.random() < 0.55 else [[corners[0], corners[1], corners[2]], [corners[0], corners[2], corners[3]]]
            for piece in pieces:
                _plate(quads, piece, rng, rng.choice(shades))


def _plate(quads, corners, rng, material):
    """Une dalle : dessus un peu penché, arête chanfreinée, tranche."""
    center = sum(corners, Vector()) / len(corners)
    height = 0.30 + rng.uniform(-0.05, 0.01)
    lean = (rng.uniform(-0.016, 0.016), rng.uniform(-0.016, 0.016))
    ring = lambda gap, drop: [Vector((p.x, p.y, height - drop + (p.x - center.x) * lean[0] + (p.y - center.y) * lean[1]))  # noqa: E731
                              for p in (c + (center - c).normalized() * gap for c in corners)]
    top, edge, base = ring(0.13, 0.0), ring(0.07, 0.035), ring(0.06, 0.25)
    quads.face(top, UP, material)
    for k in range(len(corners)):
        n = (k + 1) % len(corners)
        out = (corners[k] + corners[n]) / 2 - center
        quads.face([top[k], top[n], edge[n], edge[k]], out.normalized() + UP, material)
        quads.face([edge[k], edge[n], base[n], base[k]], out, material)


# --- Porte blindée --------------------------------------------------------------------------------

def _leaf(quads, origin, wide, high, out, size):
    """Un battant : plaque, cadre, nervures, rivets, roue. `origin` : le milieu de la plaque."""
    steel, dark, rust = flat_material("porte", (0.36, 0.40, 0.38)), flat_material("porte_sombre", (0.25, 0.28, 0.27)), flat_material("rouille", (0.45, 0.24, 0.14))
    axes, (w, h) = (wide, high, out), size
    at = lambda u, v, d: origin + wide * u + high * v + out * d  # noqa: E731
    quads.box(origin, axes, (w, h, 0.20), steel)
    for u in (-1, 1):
        quads.box(at(u * (w / 2 - 0.12), 0, 0), axes, (0.24, h, 0.32), dark)
    for v in (-1, 1):
        quads.box(at(0, v * (h / 2 - 0.12), 0), axes, (w, 0.24, 0.32), dark)
    for v in (-0.26, 0.26):
        quads.box(at(0, v * h, 0), axes, (w - 0.3, 0.16, 0.28), rust)
    for face in (-1, 1):
        rim = [at(math.cos(a) * 0.40, math.sin(a) * 0.40, face * 0.27) for a in (k * math.pi / 8 for k in range(16))]
        for k in range(16):
            quads.beam(rim[k], rim[(k + 1) % 16], 0.055, rust)
        quads.box(at(0, 0, face * 0.18), axes, (0.16, 0.16, 0.24), dark)  # le moyeu du volant
        for k in (0, 5, 11):
            quads.beam(at(0, 0, face * 0.26), rim[k], 0.05, rust)
        for u in (-0.36, -0.12, 0.12, 0.36):
            for v in (-1, 1):
                quads.box(at(u * w, v * (h / 2 - 0.12), face * 0.17), axes, (0.09, 0.09, 0.05), rust)


def _open_leaf(quads):
    """Battant ouvert, rabattu contre la façade (volume « battant ouvert »)."""
    _leaf(quads, Vector((30.42 - ORIGIN_M, -3.65, FLOOR_Z + 1.55)), Vector((0, 1, 0)), UP, Vector((1, 0, 0)), (3.0, 3.1))
    hinge = flat_material("porte_sombre", (0.25, 0.28, 0.27))
    for z in (0.7, 1.9, 3.0):
        quads.box((FRONT_X + 0.12, -5.22, z + 0.1), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.3, 0.3, 0.34), hinge)


def _torn_leaf(quads):
    """Battant arraché, à plat sur les dalles."""
    turn = math.radians(-28)
    wide, high = Vector((math.cos(turn), math.sin(turn), 0.03)).normalized(), Vector((-math.sin(turn), math.cos(turn), 0.0))
    _leaf(quads, Vector((35.0 - ORIGIN_M, 3.0, 0.52)), wide, high, wide.cross(high), (3.1, 2.4))


# --- Ce qui traîne --------------------------------------------------------------------------------

def _drums():
    parts = []
    for k, (x, y) in enumerate(((41.0, -9.0), (41.9, -9.7), (40.8, -10.1))):
        paint = flat_material(f"fut_{k}", ((0.50, 0.27, 0.15), (0.24, 0.36, 0.33), (0.55, 0.40, 0.16))[k])
        rim = flat_material("fut_cercle", (0.33, 0.21, 0.14))
        spot = (x - ORIGIN_M, -y)
        parts.append(cylinder("fut", 0.34, 0.98, paint, vertices=18, location=(*spot, 0.79)))
        parts += [cylinder("fut_cercle", 0.365, 0.05, rim, vertices=18, location=(*spot, z)) for z in (0.33, 0.62, 0.95, 1.27)]
    return parts


def _crate():
    wood, dark = flat_material("caisse", (0.48, 0.34, 0.20)), flat_material("caisse_cadre", (0.34, 0.23, 0.13))
    x, y, turn = 38.5 - ORIGIN_M, 8.0, math.radians(-12)
    at = lambda u, v, z: (x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn), z)  # noqa: E731
    parts = [box("caisse", (1.10, 1.10, 1.10), wood, location=at(0, 0, 0.87), rotation_deg=(0, 0, -12))]
    for u in (-0.54, 0.54):
        for v in (-0.54, 0.54):
            parts.append(box("montant", (0.14, 0.14, 1.20), dark, location=at(u, v, 0.90), rotation_deg=(0, 0, -12)))
        for z in (0.36, 1.43):
            parts.append(box("traverse", (0.13, 1.1, 0.13), dark, location=at(u, 0, z), rotation_deg=(0, 0, -12)))
            parts.append(box("traverse", (1.1, 0.13, 0.13), dark, location=at(0, u, z), rotation_deg=(0, 0, -12)))
    return [bevel(part, 0.02) for part in parts]


def _street_lamp(side):
    """Lampadaire à col de cygne, un peu penché ; son globe est mort."""
    steel, glass = flat_material("lampadaire", (0.25, 0.30, 0.29)), flat_material("verre_mort", (0.55, 0.56, 0.48))
    x, y = 43.0 - ORIGIN_M, 13.0 * side
    path = [(x, y, 0), (x, y, 1.2), (x + 0.04, y, 3.6), (x + 0.07, y - 0.08 * side, 4.7), (x + 0.08, y - 0.45 * side, 5.25),
            (x + 0.08, y - 1.0 * side, 5.35), (x + 0.08, y - 1.35 * side, 5.15)]
    return [tube("mat", path, [0.10, 0.085, 0.07, 0.06, 0.055, 0.05, 0.05], steel, sides=10),
            cylinder("mat_socle", 0.22, 0.55, steel, vertices=12, location=(x, y, 0.45), radius_top=0.13),
            cylinder("abat_jour", 0.34, 0.22, steel, vertices=14, location=(x + 0.08, y - 1.38 * side, 5.08), radius_top=0.10),
            cylinder("globe", 0.16, 0.16, glass, vertices=12, location=(x + 0.08, y - 1.38 * side, 4.93))]
