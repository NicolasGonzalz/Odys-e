"""La neige et la glace posées sur les constructions du Site des Portes (zone 4) : couches épaisses à bord irrégulier, stalactites."""
from mathutils import Vector

from .materials import flat_material

AXES = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def snow():
    return flat_material("neige_posee", (0.84, 0.89, 0.97))


def ice():
    return flat_material("glace", (0.62, 0.78, 0.90))


def blanket(quads, corners, thick, rng, cells=(5, 3), gaps=0.0):
    """Une couche de neige sur un pan : `corners` = quatre coins (dans l'ordre), bosselée ; `gaps` : part de cases glissées."""
    a, b, c, d = map(Vector, corners)
    up = (b - a).cross(d - a).normalized()
    up = up if up.z > 0 else -up
    rows, cols = cells[1], cells[0]
    at = lambda i, j: a.lerp(b, i / cols).lerp(d.lerp(c, i / cols), j / rows)  # noqa: E731
    lift = {(i, j): thick * (rng.uniform(0.35, 0.6) if i in (0, cols) or j in (0, rows) else rng.uniform(0.8, 1.25)) for i in range(cols + 1) for j in range(rows + 1)}
    kept = {(i, j) for i in range(cols) for j in range(rows) if rng.random() >= gaps}
    for i, j in kept:
        ring = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        low, high = [at(*k) for k in ring], [at(*k) + up * lift[k] for k in ring]
        quads.face(high, up, snow())
        for k, step in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            if (i + step[0], j + step[1]) not in kept:
                n = (k + 1) % 4
                out = ((low[k] + low[n]) / 2 - sum(low, Vector()) / 4).normalized()
                quads.face([low[k], low[n], high[n], high[k]], out, snow())


def icicles(quads, start, end, count, longest, rng):
    """Des stalactites le long d'une arête."""
    start, end = Vector(start), Vector(end)
    for _ in range(count):
        top, drop, wide = start.lerp(end, rng.random()), rng.uniform(0.3, 1.0) * longest, rng.uniform(0.04, 0.09)
        tip = top - Vector((0, 0, drop))
        ring = [top + Vector(p) * wide for p in ((1, 0, 0), (-0.5, 0.87, 0), (-0.5, -0.87, 0))]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            quads.face([p, q, tip], ((p + q) / 2 - top).normalized(), ice())


def drift(quads, center, size, rng):
    """Une congère : un dôme bas de neige contre un mur."""
    import math
    center, steps = Vector(center), 9
    rings = [[center + Vector((math.cos(k * math.tau / steps) * size[0] / 2 * r, math.sin(k * math.tau / steps) * size[1] / 2 * r, size[2] * h * rng.uniform(0.85, 1.1)))
              for k in range(steps)] for r, h in ((1.0, -0.15), (0.62, 0.62))]
    top = center + Vector((0, 0, size[2]))
    for k in range(steps):
        n = (k + 1) % steps
        quads.face([rings[0][k], rings[0][n], rings[1][n], rings[1][k]], ((rings[0][k] + rings[0][n]) / 2 - center + Vector((0, 0, size[2]))).normalized(), snow())
        quads.face([rings[1][k], rings[1][n], top], ((rings[1][k] + rings[1][n]) / 2 - center + Vector((0, 0, size[0]))).normalized(), snow())
