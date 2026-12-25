"""Ce qu'on voit dans la cave de décontamination : murs, plancher crevé, douches, cuves, tuyaux, champignons.
Les dimensions (`d`) viennent de modeles/ruines/cave_decontamination.py."""
import math
import random

from mathutils import Vector

from .materials import flat_material
from .organic import tube
from .quads import UP, Quads
from .shapes import blob, cylinder

AXES = ((1, 0, 0), (0, 1, 0), UP)


def cellar_parts(d):
    rng, quads = random.Random(30), Quads()
    c = _colors()
    _shell(quads, d, c, rng)
    _floor(quads, d, c, rng)
    _slab(quads, d, c, rng)
    _stairs(quads, d, c)
    _pillars(quads, d, c)
    _showers(quads, c)
    _debris(quads, c, rng)
    return [quads.build("cave"), *_tanks(d, c), *_pipes(d, c), *_growth(d, rng)]


def _colors():
    paint = {"tile": (0.62, 0.62, 0.48), "tile_old": (0.52, 0.53, 0.40), "tile_dark": (0.38, 0.40, 0.33), "floor": (0.36, 0.38, 0.35), "floor_old": (0.30, 0.33, 0.30),
             "slab": (0.50, 0.49, 0.50), "broken": (0.62, 0.60, 0.58), "steel": (0.33, 0.35, 0.40), "rust": (0.50, 0.27, 0.16), "yellow": (0.80, 0.58, 0.14), "black": (0.13, 0.13, 0.14)}
    made = {name: flat_material(f"cave_{name}", color) for name, color in paint.items()}
    made["ooze"] = flat_material("cave_fuite", (0.48, 0.95, 0.25), emission=1.3)
    made["lamp"] = flat_material("cave_lampe", (1.0, 0.80, 0.40), emission=1.8)
    return made


def _shell(quads, d, c, rng):
    """Quatre murs carrelés, une bande de danger à hauteur d'épaule. Seules les faces intérieures existent."""
    x, y = d.LONG / 2, d.WIDE / 2
    walls = [(Vector((-x, -y, 0)), Vector((1, 0, 0)), d.LONG, Vector((0, 1, 0)), False), (Vector((-x, y, 0)), Vector((1, 0, 0)), d.LONG, Vector((0, -1, 0)), False),
             (Vector((-x, -y, 0)), Vector((0, 1, 0)), d.WIDE, Vector((1, 0, 0)), False), (Vector((x, -y, 0)), Vector((0, 1, 0)), d.WIDE, Vector((-1, 0, 0)), True)]
    for foot, along, length, inside, door in walls:
        columns = round(length)
        for k in range(columns):
            for z0, z1, band in ((0, 1.2, 0), (1.2, 1.55, 1), (1.55, 3.0, 0), (3.0, 4.5, 0), (4.5, d.HIGH, 0)):
                middle = abs(k + 0.5 - length / 2)
                if door and middle < d.STAIR_W / 2 and z0 < d.DOOR_H:
                    continue
                a, b = foot + along * k * length / columns, foot + along * (k + 1) * length / columns
                tone = c["yellow" if k % 2 else "black"] if band else c[rng.choices(("tile", "tile_old", "tile_dark"), (5, 3, 1))[0]]
                quads.face([a + UP * z0, b + UP * z0, b + UP * z1, a + UP * z1], inside, tone)


def _floor(quads, d, c, rng):
    """Dalles, une rigole en croix et le puisard central où luit ce qui reste du produit."""
    for i in range(13):
        for j in range(9):
            x, y = -d.LONG / 2 + 2 * i, -d.WIDE / 2 + 2 * j
            quads.face([(x, y, 0), (x + 2, y, 0), (x + 2, y + 2, 0), (x, y + 2, 0)], UP, c[rng.choices(("floor", "floor_old"), (2, 1))[0]])
    quads.box((0, 0, 0.0), AXES, (d.LONG - 3, 0.3, 0.03), c["black"])
    quads.box((0, 0, 0.0), AXES, (0.3, d.WIDE - 3, 0.03), c["black"])
    ring = [Vector((math.cos(a) * 1.9 * rng.uniform(0.75, 1.2), math.sin(a) * 1.5 * rng.uniform(0.75, 1.2), 0.03)) for a in (2 * math.pi * k / 9 for k in range(9))]
    quads.face(ring, UP, c["ooze"])


def _slab(quads, d, c, rng):
    """Le plancher de la serre, vu de dessus comme de dessous, et son trou aux bords cassés."""
    hx, hy = d.HOLE_X / 2, d.HOLE_Y / 2
    x, y = d.LONG / 2, d.WIDE / 2
    for x0, x1, y0, y1 in ((-x, -hx, -y, y), (hx, x, -y, y), (-hx, hx, -y, -hy), (-hx, hx, hy, y)):
        for z, normal, tone in ((d.HIGH, -UP, "tile_dark"), (d.TOP, UP, "slab")):
            quads.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], normal, c[tone])
    for way in (-1, 1):
        quads.face([(way * hx, -hy, d.HIGH), (way * hx, hy, d.HIGH), (way * hx, hy, d.TOP), (way * hx, -hy, d.TOP)], Vector((-way, 0, 0)), c["broken"])
        quads.face([(-hx, way * hy, d.HIGH), (hx, way * hy, d.HIGH), (hx, way * hy, d.TOP), (-hx, way * hy, d.TOP)], Vector((0, -way, 0)), c["broken"])
    for _ in range(26):
        around = rng.uniform(0, 2 * math.pi)
        px, py = max(-hx, min(hx, math.cos(around) * 5)), max(-hy, min(hy, math.sin(around) * 4.4))
        inward = Vector((-px, -py, 0)).normalized()
        start = Vector((px, py, d.HIGH + rng.uniform(0.1, 0.5)))
        quads.beam(start - inward * 0.2, start + inward * rng.uniform(0.3, 1.1) - UP * rng.uniform(0.0, 0.7), 0.05, c["rust"])


def _stairs(quads, d, c):
    """L'escalier de service, entre deux murets, jusqu'à l'air libre."""
    half = d.STAIR_W / 2
    end = d.STAIR_X + d.STEPS * d.RUN
    for k in range(d.STEPS):
        x, z = d.STAIR_X + d.RUN * k, d.RISE * k
        quads.face([(x, -half, z), (x, half, z), (x, half, z + d.RISE), (x, -half, z + d.RISE)], Vector((-1, 0, 0)), c["floor_old"])
        quads.face([(x, -half, z + d.RISE), (x + d.RUN, -half, z + d.RISE), (x + d.RUN, half, z + d.RISE), (x, half, z + d.RISE)], UP, c["floor"])
    for way in (-1, 1):
        quads.box(((d.STAIR_X + d.OPEN_X) / 2, way * (half + 0.2), d.TOP / 2 - 0.05), AXES, (d.OPEN_X - d.STAIR_X, 0.4, d.TOP - 0.1), c["slab"])
        quads.box(((d.OPEN_X + end) / 2, way * (half + 0.2), (d.TOP + 0.9) / 2), AXES, (end - d.OPEN_X, 0.4, d.TOP + 0.9), c["slab"])
        quads.box(((d.OPEN_X + end + d.CURB) / 2, way * (half + 0.4 + d.CURB / 2), d.TOP - 0.15), AXES, (end + d.CURB - d.OPEN_X, d.CURB, 0.3), c["tile_dark"])
        quads.box((d.STAIR_X - 0.25, way * (half + 0.12), d.DOOR_H / 2), AXES, (0.7, 0.24, d.DOOR_H), c["yellow"])
    quads.box((end + d.CURB / 2, 0, d.TOP - 0.15), AXES, (d.CURB, d.STAIR_W + 0.8, 0.3), c["tile_dark"])
    quads.box((d.STAIR_X - 0.25, 0, d.DOOR_H + 0.12), AXES, (0.7, d.STAIR_W + 0.5, 0.24), c["yellow"])
    quads.box((d.STAIR_X - 0.65, 0, d.DOOR_H + 0.6), AXES, (0.12, 0.9, 0.22), c["lamp"])


def _pillars(quads, d, c):
    for x, y in d.PILLARS:
        quads.box((x, y, d.HIGH / 2), AXES, (0.95, 0.95, d.HIGH), c["tile_old"])
        for k in range(4):
            quads.box((x, y, 0.35 + 0.35 * k), AXES, (1.0, 1.0, 0.35), c["yellow" if k % 2 else "black"])
        quads.box((x, y, d.HIGH - 0.8), AXES, (1.15, 1.15, 0.22), c["steel"])
        quads.box((x - math.copysign(0.56, x), y, 3.4), AXES, (0.12, 0.30, 0.55), c["lamp"])


def _showers(quads, c):
    """Le portique où l'on rinçait les combinaisons."""
    for x in (-4.6, 4.6):
        for y in (-2.6, 2.6):
            quads.beam((x, y, 0), (x, y, 3.1), 0.16, c["steel"])
        quads.beam((x, -2.6, 3.1), (x, 2.6, 3.1), 0.16, c["steel"])
        for y in (-1.6, -0.5, 0.6, 1.7):
            quads.box((x, y, 2.88), AXES, (0.3, 0.3, 0.14), c["rust"])


def _debris(quads, c, rng):
    """Ce qui est tombé avec le plancher : plaques et barres, assez bas pour marcher dessus."""
    for _ in range(16):
        x, y = rng.uniform(-3.4, 3.4), rng.uniform(-3, 3)
        turn = rng.uniform(0, math.pi)
        axes = (Vector((math.cos(turn), math.sin(turn), 0)), Vector((-math.sin(turn), math.cos(turn), 0)), UP)
        quads.box((x, y, 0.06), axes, (rng.uniform(0.4, 1.3), rng.uniform(0.3, 0.9), 0.16), c["broken" if rng.random() < 0.6 else "slab"])
    for _ in range(8):
        at = Vector((rng.uniform(-3.5, 3.5), rng.uniform(-3, 3), 0.1))
        quads.beam(at, at + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 0.4))), 0.05, c["rust"])


def _tanks(d, c):
    """Quatre cuves debout, leur jauge qui luit encore."""
    parts = []
    for i, (x, y) in enumerate(d.TANKS):
        parts.append(tube(f"cuve_{i}", [(x, y, z) for z in (0, 0.3, 3.7, 4.2)], [1.25, 1.4, 1.4, 0.9], flat_material("cave_cuve", (0.50, 0.53, 0.50)), sides=12))
        for z in (0.9, 2.1, 3.3):
            parts.append(cylinder(f"cercle_{i}_{z}", 1.45, 0.14, c["rust"] if z == 2.1 else c["steel"], vertices=12, location=(x, y, z)))
        inward = Vector((-x, -y, 0)).normalized()
        at = Vector((x, y, 0)) + inward * 1.42
        parts.append(tube(f"jauge_{i}", [at + UP * 0.7, at + UP * 2.9], [0.14, 0.14], c["ooze"], sides=6))
    return parts


def _pipes(d, c):
    """De gros tuyaux courent sous le plafond et descendent aux cuves."""
    y, z = d.WIDE / 2 - 0.8, d.HIGH - 0.6
    parts = []
    for way in (-1, 1):
        parts.append(tube(f"tuyau_{way}", [(-d.LONG / 2, way * y, z), (d.LONG / 2, way * y, z)], [0.28, 0.28], c["steel"], sides=8))
        parts.append(tube(f"tuyau_jaune_{way}", [(-d.LONG / 2, way * (y - 0.7), z + 0.2), (d.LONG / 2, way * (y - 0.7), z + 0.2)], [0.15, 0.15], c["yellow"], sides=6))
        parts.append(tube(f"descente_{way}", [(0, way * y, z), (0, way * y, 4.1)], [0.24, 0.24], c["steel"], sides=8))
        parts.append(tube(f"descente_b_{way}", [(-10.6, way * y, z), (-10.6, way * 6.6, 4.1)], [0.24, 0.24], c["steel"], sides=8))
    return parts


def _growth(d, rng):
    """L'infection : mycélium et champignons contre les murs, dans les angles."""
    caps = [flat_material("cave_chapeau_violet", (0.70, 0.36, 1.0), emission=0.55), flat_material("cave_chapeau_ocre", (0.95, 0.62, 0.16), emission=0.55)]
    stem = flat_material("cave_pied", (0.62, 0.58, 0.50))
    parts = []
    for k in range(34):
        side = rng.randrange(4)
        x = rng.uniform(-d.LONG / 2 + 0.6, d.LONG / 2 - 0.6) if side < 2 else (-1) ** side * (d.LONG / 2 - rng.uniform(0.3, 0.9))
        y = (-1) ** side * (d.WIDE / 2 - rng.uniform(0.3, 0.9)) if side < 2 else rng.uniform(2.4, d.WIDE / 2 - 0.6) * rng.choice((-1, 1))
        tall, wide = rng.uniform(0.25, 1.3), rng.uniform(0.18, 0.5)
        parts.append(tube(f"pied_{k}", [(x, y, 0), (x + 0.05, y, tall)], [wide * 0.28, wide * 0.18], stem, sides=5))
        parts.append(blob(f"chapeau_{k}", wide, caps[k % 2], subdivisions=1, scale=(1, 1, 0.45), location=(x + 0.05, y, tall)))
    return parts
