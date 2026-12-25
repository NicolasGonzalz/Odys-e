"""Le wagon fermé qui relie la Grande Porte au cœur de la montagne."""
from mathutils import Vector

from ..quads import UP
from .plan import plan
from .shell import AXES

EDGE = 0.2


def wagon(quads, colors, track_x):
    """Caisse d'acier, larges bandes de danger, porte ouverte côté quai ; dedans, deux bancs et une rampe lumineuse."""
    x, (wide, long, high), door = sum(track_x) / 2, plan.WAGON["size"], plan.WAGON["door"]
    left, right = x - wide / 2, x + wide / 2
    part = (long - door) / 2
    _box(quads, (left, right), (-long / 2, long / 2), (-0.35, 0.0), colors["iron_dark"])
    _box(quads, (left, right), (-long / 2, long / 2), (high - 0.2, high), colors["iron"])
    _box(quads, (left + 0.35, right - 0.35), (-long / 2 + 0.3, long / 2 - 0.3), (high, high + 0.18), colors["iron_dark"])
    _box(quads, (left, left + EDGE), (-long / 2, long / 2), (0.0, high - 0.2), colors["iron"])
    for way in (-1, 1):
        ys = sorted((way * door / 2, way * (door / 2 + part)))
        _box(quads, (right - EDGE, right), ys, (0.0, high - 0.2), colors["iron"])
        _box(quads, (right, right + 0.06), (ys[0] + 0.25, ys[1] - 0.25), (0.35, 0.75), colors["yellow"])
        _box(quads, (right, right + 0.05), (ys[0] + 0.6, ys[1] - 0.6), (1.45, 2.35), colors["glass"])
        _box(quads, (right, right + 0.09), sorted((way * door / 2, way * (door / 2 + 0.22))), (0.0, 3.0), colors["rust"])
        _box(quads, (left + EDGE, right - EDGE), sorted((way * long / 2, way * (long / 2 - EDGE))), (0.0, high - 0.2), colors["iron"])
        _box(quads, (left + 0.5, right - 0.5), sorted((way * long / 2, way * (long / 2 + 0.05))), (1.4, 2.5), colors["glass"])
        _box(quads, (left + EDGE, left + 0.7), sorted((way * 1.2, way * (long / 2 - 0.5))), (0.38, 0.5), colors["wood"])
        for y in (1.6, 3.4, long / 2 - 0.9):
            _box(quads, (left + 0.3, left + 0.6), sorted((way * y, way * (y + 0.12))), (0.0, 0.4), colors["iron_dark"])
    _box(quads, (x - 0.12, x + 0.12), (-long / 2 + 1, long / 2 - 1), (high - 0.3, high - 0.18), colors["neon"])
    _box(quads, (left + EDGE, left + EDGE + 0.03), (-long / 2 + 0.4, long / 2 - 0.4), (1.0, 1.25), colors["yellow"])
    for y in (-long * 0.33, long * 0.33):
        for way in (-0.8, 0.8):
            quads.box((x + way, y, -0.6), AXES, (0.16, 1.7, 0.55), colors["rust_dark"])
        quads.beam((x - 0.8, y, -0.6), (x + 0.8, y, -0.6), 0.2, colors["steel"])


def _box(quads, x, y, z, material):
    quads.box(Vector((sum(x) / 2, sum(y) / 2, sum(z) / 2)), (Vector((1, 0, 0)), Vector((0, 1, 0)), UP), (x[1] - x[0], y[1] - y[0], z[1] - z[0]), material)
