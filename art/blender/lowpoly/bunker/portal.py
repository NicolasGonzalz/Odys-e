"""La coque de béton : façade aux épaules rondes, passage voûté cerclé d'acier, lampe, marquage, éclats."""
import math

from mathutils import Vector

from ..materials import flat_material
from ..shapes import box
from ..sign import lettering
from . import DOOR_HALF, DOOR_Z, FRONT_X, HOOD_BACK_X, HOOD_HALF, HOOD_Z, MOUTH_X, squircle

SIDES = 40
ANGLES = [math.pi * k / SIDES for k in range(SIDES + 1)]
EDGE_M = 0.45                       # arrondi entre la façade et la coque
RING_M = 0.42                       # cerclage du passage
OUTER, INNER = (HOOD_HALF, HOOD_Z, 4), (DOOR_HALF, DOOR_Z, 6)


def concretes():
    return (flat_material("beton", (0.58, 0.56, 0.51)), flat_material("beton_sombre", (0.40, 0.39, 0.36)),
            flat_material("beton_clair", (0.68, 0.66, 0.60)))


def _loop(x, shape, grow=0.0):
    half, height, power = shape
    return [Vector((x, *squircle(a, half + grow, height + grow, power))) for a in ANGLES]


def _outward(loop):
    """Normales d'une voûte, en travers."""
    found = []
    for i in range(len(loop)):
        along = loop[min(i + 1, SIDES)] - loop[max(i - 1, 0)]
        found.append(Vector((0, along.z, -along.y)).normalized())
    return found


def _bridge(quads, a, b, na, nb, material):
    """Relie deux voûtes ; `material(i)` choisit la couleur du pan."""
    for i in range(SIDES):
        normals = [na[i], na[i + 1], nb[i + 1], nb[i]]
        quads.face([a[i], a[i + 1], b[i + 1], b[i]], normals[0], material(i), normals)


def portal(quads, rng):
    _hood(quads)
    _passage(quads)
    _spalls(quads, rng)
    _cracks(quads, rng)
    return _lamp() + _marking()


def _hood(quads):
    """La façade, son arête arrondie, puis la coque qui s'abaisse et se referme dans la butte."""
    plain = lambda i: concretes()[0]  # noqa: E731
    ahead = [Vector((1, 0, 0))] * (SIDES + 1)
    face_in, face_out = _loop(FRONT_X, INNER, RING_M), _loop(FRONT_X, OUTER, -EDGE_M)
    middle = [a.lerp(b, 0.5) for a, b in zip(face_in, face_out)]
    _bridge(quads, face_in, middle, ahead, ahead, plain)
    _bridge(quads, middle, face_out, ahead, ahead, plain)
    out = _outward(_loop(0, OUTER))
    before, before_n = face_out, ahead
    for k in (1, 2, 3):
        turn = k * math.pi / 6
        ring = _loop(FRONT_X - EDGE_M * (1 - math.cos(turn)), OUTER, -EDGE_M * (1 - math.sin(turn)))
        normals = [n * math.sin(turn) + Vector((math.cos(turn), 0, 0)) for n in out]
        _bridge(quads, before, ring, before_n, normals, plain)
        before, before_n = ring, normals
    back = _loop(HOOD_BACK_X, (HOOD_HALF - 0.3, HOOD_Z - 0.6, 4))
    _bridge(quads, before, back, out, out, plain)
    end = _loop(HOOD_BACK_X - 0.6, (HOOD_HALF - 1.5, HOOD_Z - 2.2, 4))
    _bridge(quads, back, end, out, [Vector((-1, 0, 0))] * (SIDES + 1), plain)


def _passage(quads):
    """Cerclage d'acier à chevrons usés, voussure du passage et fond de l'imposte."""
    yellow, black = flat_material("chevron_jaune", (0.80, 0.60, 0.16)), flat_material("chevron_noir", (0.16, 0.16, 0.16))
    rust = flat_material("rouille", (0.45, 0.24, 0.14))
    plain, dark, _ = concretes()
    ahead = [Vector((1, 0, 0))] * (SIDES + 1)
    ring_x = FRONT_X + 0.10
    outer, inner = _loop(ring_x, INNER, RING_M), _loop(ring_x, INNER)
    away = _outward(_loop(0, INNER))
    inward = [-n for n in away]
    stripes = lambda i: rust if i in (6, 7, 23, 31) else yellow if i // 2 % 2 else black  # noqa: E731
    _bridge(quads, inner, outer, ahead, ahead, stripes)
    _bridge(quads, outer, _loop(FRONT_X - 0.05, INNER, RING_M), away, away, lambda i: rust)
    _bridge(quads, inner, _loop(MOUTH_X - 0.02, INNER), inward, inward, lambda i: dark)
    back = _loop(MOUTH_X + 0.03, INNER)
    for i in range(SIDES):  # au-dessus du plafond du couloir, plus bas que la voûte
        a, b = back[i], back[i + 1]
        if min(a.z, b.z) > 3.3:
            quads.face([a, b, (b.x, b.y, 3.3), (a.x, a.y, 3.3)], (1, 0, 0), plain)


def _lamp():
    """Lampe grillagée au-dessus du passage, encore allumée."""
    steel = flat_material("acier", (0.27, 0.29, 0.30))
    glow = flat_material("lampe", (1.0, 0.66, 0.30), emission=3.0)
    z = DOOR_Z + RING_M + 0.34
    parts = [box("lampe_socle", (0.14, 1.00, 0.34), steel, location=(FRONT_X + 0.06, 0, z)),
             box("lampe", (0.16, 0.80, 0.18), glow, location=(FRONT_X + 0.17, 0, z)),
             box("lampe_toit", (0.34, 1.06, 0.05), steel, location=(FRONT_X + 0.15, 0, z + 0.19))]
    parts += [box("lampe_grille", (0.03, 0.03, 0.30), steel, location=(FRONT_X + 0.27, y, z)) for y in (-0.3, -0.1, 0.1, 0.3)]
    return parts


def _marking():
    faded = (0.80, 0.77, 0.68)
    return [lettering("STASE 07", 1.05, faded, (FRONT_X - 0.015, 0, 6.05)),
            lettering("CENTRE DE CONSERVATION", 0.34, faded, (FRONT_X - 0.015, 0, 5.30))]


def _spalls(quads, rng):
    """Éclats : le béton a sauté, on voit le cœur sombre et les fers."""
    _, dark, _ = concretes()
    rust = flat_material("rouille", (0.45, 0.24, 0.14))
    for y, z, size in ((-4.6, 5.4, 0.95), (5.0, 2.6, 0.75), (3.6, 7.0, 0.6)):
        rim = [(FRONT_X + 0.012, y + math.cos(a) * size * r, z + math.sin(a) * size * r * 0.8)
               for a, r in ((k * math.pi / 5, rng.uniform(0.6, 1.1)) for k in range(10))]
        for i in range(10):
            quads.face([(FRONT_X + 0.012, y, z), rim[i], rim[(i + 1) % 10]], (1, 0, 0), dark)
        for k in range(3):
            across = y + (k - 1) * size * 0.42
            quads.beam((FRONT_X + 0.04, across, z - size * 0.6), (FRONT_X + 0.09, across + rng.uniform(-0.1, 0.1), z + size * 0.6), 0.035, rust)


def _cracks(quads, rng):
    """Fissures : lignes brisées qui s'affinent depuis le passage et les épaules."""
    dark = flat_material("fissure", (0.20, 0.20, 0.18))
    for y, z, dy, dz, length in ((2.3, 4.1, 0.6, 0.7, 3.2), (-2.5, 3.3, -0.8, 0.45, 2.8), (-6.2, 2.2, 0.5, -0.4, 1.8), (6.3, 5.2, -0.8, -0.1, 2.2)):
        at, steps = Vector((FRONT_X + 0.004, y, z)), 9
        for k in range(steps):
            to = at + Vector((0, dy + rng.uniform(-0.6, 0.6), dz + rng.uniform(-0.6, 0.6))) * length / steps
            quads.beam(at, to, 0.055 * (1 - k / steps) + 0.012, dark)
            at = to
