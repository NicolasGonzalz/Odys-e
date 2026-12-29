"""Équipement sanglé : bandes autour d'un membre, coques de protection rivetées."""
from .anatomy import sleeve, trouser
from .cloth import tint
from .decal import decal


def leg_band(build, side, shape, z, height, color, name="sangle_jambe"):
    """Sangle autour de la jambe dont `shape` donne les tranches (voir anatomy.trouser)."""
    rows = []
    for at, grow in ((z + height / 2, 0.003), (z + height / 2 - 0.003, 0.009), (z - height / 2 + 0.003, 0.009), (z - height / 2, 0.003)):
        high, low = next(((a, b) for a, b in zip(shape, shape[1:]) if a[0] >= at >= b[0]), (shape[-2], shape[-1]))
        t = (high[0] - at) / (high[0] - low[0])
        wide, deep, shift = (h + (l - h) * t for h, l in zip(high[1:], low[1:]))
        rows.append((at, wide + grow, deep + grow, shift))
    return trouser(build, side, rows, color, name=name, fold=0.0)


def arm_band(build, side, t, width, radius, color, name="sangle_bras"):
    return sleeve(build, side, [(t, radius - 0.004), (t + 0.01, radius), (t + width - 0.01, radius), (t + width, radius - 0.004)], color, name=name, fold=0.0)


def shell_pad(target, origin, size, pad, steel, toward=(0, -1, 0)):
    """Coque : semelle sombre à pans coupés, plaque métallique dessus, quatre rivets."""
    outline = lambda k: [(-0.62 * k, 1.0 * k), (0.62 * k, 1.0 * k), (0.92 * k, 0.55 * k), (0.86 * k, -0.45 * k), (0.45 * k, -1.0 * k), (-0.45 * k, -1.0 * k), (-0.86 * k, -0.45 * k), (-0.92 * k, 0.55 * k)]
    parts = [decal("coque_semelle", [target], outline(size), pad, 0.012, toward=toward, origin=origin, grid=0.03),
             decal("coque", [target], outline(size * 0.76), steel, 0.024, toward=toward, origin=origin, grid=0.03),
             decal("coque_reflet", [target], [(-0.42 * size, 0.62 * size), (0.42 * size, 0.62 * size), (0.26 * size, 0.0), (-0.26 * size, 0.0)], tint(steel, 1.15), 0.0255, toward=toward, origin=origin, grid=0.04)]
    for a, b in ((-0.5, 0.45), (0.5, 0.45), (-0.42, -0.42), (0.42, -0.42)):
        dot = [(size * a + 0.005 * x, size * b + 0.005 * z) for x, z in ((-1, 0), (0, 1), (1, 0), (0, -1))]
        parts.append(decal("rivet", [target], dot, tint(steel, 0.5), 0.027, toward=toward, origin=origin))
    return parts
