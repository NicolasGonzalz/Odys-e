"""La rame échouée le long du quai : on y entre par trois portes restées ouvertes."""
from ..materials import flat_material
from . import TRACK_Z
from .hall import AXES

X0, X1 = -9.0, 5.0
Y0, Y1 = 0.25, 2.95
FLOOR_Z, SILL_Z, HEAD_Z, ROOF_Z = 0.10, 0.95, 1.95, 2.45
WALL_M = 0.10
DOORS_X = (-6.5, -2.0, 2.5)         # milieu des portes
DOOR_HALF = 0.7


def carriage(quads, rng):
    paint = flat_material("rame_verte", (0.20, 0.38, 0.30))
    cream = flat_material("rame_creme", (0.74, 0.68, 0.50))
    rust = flat_material("rouille", (0.45, 0.24, 0.14))
    _shell(quads, paint, cream, rust, rng)
    _undercarriage(quads)
    _seats(quads, rng)


def _slab(quads, low, high, material):
    quads.box([(a + b) / 2 for a, b in zip(low, high)], AXES, [b - a for a, b in zip(low, high)], material)


def wall_spans():
    """Les pans pleins côté quai, entre les portes."""
    edges = [X0] + [x + way * DOOR_HALF for x in DOORS_X for way in (-1, 1)] + [X1]
    return list(zip(edges[::2], edges[1::2]))


def _shell(quads, paint, cream, rust, rng):
    _slab(quads, (X0, Y0, FLOOR_Z - 0.18), (X1, Y1, FLOOR_Z), flat_material("rame_sol", (0.33, 0.31, 0.27)))
    _slab(quads, (X0 - 0.1, Y0 - 0.05, ROOF_Z), (X1 + 0.1, Y1 + 0.05, ROOF_Z + 0.12), cream)
    _slab(quads, (X0 + 0.3, Y0 + 0.4, ROOF_Z + 0.12), (X1 - 0.3, Y1 - 0.4, ROOF_Z + 0.24), rust)
    for a, b in wall_spans():
        _side(quads, a, b, Y0, paint, cream, rust, rng)
    _side(quads, X0, X1, Y1 - WALL_M, paint, cream, rust, rng)
    for x in (X0, X1 - WALL_M):
        _slab(quads, (x, Y0, FLOOR_Z), (x + WALL_M, Y1, SILL_Z), paint)
        _slab(quads, (x, Y0, HEAD_Z), (x + WALL_M, Y1, ROOF_Z), cream)
        for y in (Y0, 1.1, 1.95, Y1 - 0.15):
            _slab(quads, (x, y, SILL_Z), (x + WALL_M, y + 0.15, HEAD_Z), cream)
    for x in DOORS_X:
        _slab(quads, (x - DOOR_HALF, Y0, 2.2), (x + DOOR_HALF, Y0 + WALL_M, ROOF_Z), cream)
        _slab(quads, (x - DOOR_HALF - 0.55, Y0 + 0.11, FLOOR_Z), (x - DOOR_HALF + 0.12, Y0 + 0.15, 2.2), rust)


def _side(quads, a, b, y, paint, cream, rust, rng):
    """Un pan : bas peint (taches de rouille), montants des fenêtres, bandeau."""
    _slab(quads, (a, y, FLOOR_Z - 0.35), (b, y + WALL_M, SILL_Z), paint)
    _slab(quads, (a, y, HEAD_Z), (b, y + WALL_M, ROOF_Z), cream)
    panes = max(1, round((b - a) / 1.25))
    for k in range(panes + 1):
        x = a + (b - a - 0.12) * k / panes
        _slab(quads, (x, y, SILL_Z), (x + 0.12, y + WALL_M, HEAD_Z), cream)
    for _ in range(int((b - a) * 1.6)):
        x, z = rng.uniform(a, b - 0.4), rng.uniform(FLOOR_Z - 0.3, SILL_Z - 0.3)
        _slab(quads, (x, y - 0.006, z), (x + rng.uniform(0.15, 0.4), y + WALL_M + 0.006, z + rng.uniform(0.1, 0.3)), rust)


def _undercarriage(quads):
    dark = flat_material("bogie", (0.15, 0.14, 0.13))
    _slab(quads, (X0 + 0.5, Y0 + 0.5, FLOOR_Z - 0.45), (X1 - 0.5, Y1 - 0.5, FLOOR_Z - 0.18), dark)
    for x in (X0 + 2.2, X1 - 2.2):
        _slab(quads, (x - 1.2, Y0 + 0.55, TRACK_Z + 0.15), (x + 1.2, Y1 - 0.55, FLOOR_Z - 0.4), dark)


def _seats(quads, rng):
    """Banquettes dos aux fenêtres du fond, une arrachée ; barres de maintien."""
    seat, leg = flat_material("banquette", (0.52, 0.20, 0.13)), flat_material("rame_barre", (0.62, 0.62, 0.56))
    for k, x in enumerate((-7.2, -5.2, -3.2, -1.2, 0.8)):
        if k == 2:
            continue
        _slab(quads, (x, Y1 - 0.62, FLOOR_Z + 0.36), (x + 1.6, Y1 - 0.12, FLOOR_Z + 0.46), seat)
        _slab(quads, (x, Y1 - 0.20, FLOOR_Z + 0.46), (x + 1.6, Y1 - 0.12, FLOOR_Z + 0.95), seat)
        _slab(quads, (x + 0.1, Y1 - 0.5, FLOOR_Z), (x + 1.5, Y1 - 0.2, FLOOR_Z + 0.36), leg)
    for x in (-4.2, 0.2):
        quads.beam((x, 1.5, FLOOR_Z), (x + rng.uniform(-0.1, 0.1), 1.5, ROOF_Z), 0.04, leg)
