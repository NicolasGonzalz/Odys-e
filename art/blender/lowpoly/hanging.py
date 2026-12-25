"""Lianes qui pendent d'un bord (crête de barrage, passerelle, arche de racine) : une tige qui se balance et ses feuilles."""
from mathutils import Vector

from .foliage import shade_at
from .quads import UP


def hanging_vines(quads, cards, starts, rng, stem, count, longest=4.0):
    """`starts` : (point d'accroche, direction du dehors). La tige va dans `quads`, les feuilles dans `cards`."""
    for start, out in starts:
        at, out = Vector(start), Vector(out)
        sway = Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 0))
        for _ in range(max(3, round(rng.uniform(0.35, 1.0) * longest / 0.45))):
            below = at + Vector((0, 0, -0.45)) + sway * rng.uniform(-0.6, 1.0)
            quads.beam(at, below, 0.045, stem)
            for _ in range(3):
                cards.append(_leaf(at.lerp(below, rng.random()), out, rng, count))
            at = below


def ivy_patch(cards, spots, rng, count):
    """Du lierre à plat contre une paroi : `spots` = (point, normale de la paroi)."""
    for point, out in spots:
        cards.append(_leaf(Vector(point) + Vector(out) * rng.uniform(0.04, 0.2), Vector(out), rng, count, 1.25))


def _leaf(base, out, rng, count, size=1.0):
    long = rng.uniform(0.26, 0.46) * size
    tip = base + (Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), -0.9)) + out * 0.5).normalized() * long
    return {"base": base, "tip": tip, "width": long * 0.42, "normal": (out + UP * 0.3).normalized(), "widest": 0.3,
            "shade": shade_at(rng.uniform(0.1, 0.9), count)}
