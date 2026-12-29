"""Plis communs des vêtements : aplats sombres en dents de scie au coude, au genou, à la cheville et à l'entrejambe.
Cotes données pour un genou à 0,50 m, ramenées à la taille du survivant."""
import math
import random

from .cloth import tint
from .paint import paint

FRONT, BACK = (0, -1, 0), (0, 1, 0)


def sleeve_folds(build, sleeve, side, color, lowest=0.0):
    """Creux du coude, ombre sous le bras, usure plus claire ; rien sous la hauteur `lowest`."""
    dark, light = tint(color, 0.74), tint(color, 1.12)
    top = build.shoulder[2]
    folds = ((-0.062, [(-0.070, 0.030), (0.004, -0.050), (-0.070, -0.070)], dark), (-0.157, [(-0.075, 0.020), (0.030, -0.008), (-0.070, -0.022)], dark),
             (-0.227, [(0.080, 0.026), (-0.028, 0.002), (0.080, -0.014)], dark), (-0.287, [(-0.080, 0.018), (0.024, -0.006), (-0.076, -0.026)], dark),
             (-0.352, [(0.080, 0.020), (-0.020, -0.004), (0.080, -0.020)], dark), (-0.102, [(0.010, 0.030), (0.058, 0.004), (0.030, -0.040)], light))
    for toward in (FRONT, BACK):
        for drop, shape, tone in folds:
            if top + drop > lowest:
                origin = (side * (build.shoulder[0] - drop * 0.55), 0, top + drop)
                paint(sleeve, [(side * a, b) for a, b in shape], tone, toward=toward, origin=origin)


def leg_folds(build, leg, side, color, mud=None):
    """Éventail à l'entrejambe, cassures du genou et de la cheville ; `mud` : boue en bas."""
    dark, deep, light = tint(color, 0.78), tint(color, 0.64), tint(color, 1.22)
    front = [(0.800, [(-0.090, 0.040), (0.060, 0.000), (-0.080, -0.010)], dark), (0.745, [(-0.095, 0.020), (0.020, -0.030), (-0.090, -0.100)], deep),
             (0.450, [(-0.080, 0.016), (0.040, -0.004), (-0.080, -0.026)], dark), (0.545, [(0.090, 0.022), (-0.004, 0.004), (0.090, -0.012)], dark),
             (0.350, [(0.090, 0.060), (0.010, -0.070), (0.090, -0.100)], dark), (0.225, [(-0.080, 0.022), (0.036, 0.000), (-0.080, -0.016)], deep),
             (0.180, [(0.080, 0.018), (-0.020, -0.002), (0.080, -0.018)], dark), (0.700, [(0.010, 0.050), (0.044, 0.010), (0.022, -0.060), (-0.006, -0.020)], light),
             (0.390, [(-0.010, 0.030), (0.026, 0.020), (0.012, -0.050), (-0.022, -0.030)], light)]
    back = [(0.520, [(-0.090, 0.018), (0.050, 0.000), (-0.090, -0.018)], dark), (0.460, [(0.090, 0.018), (-0.040, -0.002), (0.090, -0.020)], deep),
            (0.300, [(-0.080, 0.050), (0.020, -0.020), (-0.080, -0.060)], dark)]
    if mud:
        front.append((0.135, [(-0.080, 0.006), (0.000, 0.022), (0.080, 0.002), (0.080, -0.040), (-0.080, -0.040)], mud))
        back.append((0.135, [(-0.080, 0.010), (0.010, 0.018), (0.080, 0.004), (0.080, -0.040), (-0.080, -0.040)], mud))
    k = build.knee / 0.50
    for toward, folds in ((FRONT, front), (BACK, back)):
        for z, shape, tone in folds:
            paint(leg, [(side * a, b) for a, b in shape], tone, toward=toward, origin=(side * build.hip * 1.04, 0, z * k))


def stains(target, spots, toward=FRONT):
    """Taches : `spots` = [(x, z, taille, couleur)…]. Chacune est faite de trois éclats anguleux qui se chevauchent."""
    for x, z, size, color in spots:
        rng = random.Random(f"{x:.3f} {z:.3f}")
        for _ in range(3):
            at = (x + rng.uniform(-0.7, 0.7) * size, 0, z + rng.uniform(-0.9, 0.9) * size)
            paint(target, _shard(rng, size), color, toward=toward, origin=at, name="tache")


def _shard(rng, size):
    """Quadrilatère allongé, penché au hasard."""
    lean, long, wide = rng.uniform(0, math.pi), size * rng.uniform(0.9, 1.5), size * rng.uniform(0.35, 0.65)
    corners = ((long, 0), (rng.uniform(-0.3, 0.3) * long, wide), (-long * 0.8, rng.uniform(-0.3, 0.3) * wide), (rng.uniform(-0.3, 0.3) * long, -wide))
    return [(a * math.cos(lean) - b * math.sin(lean), a * math.sin(lean) + b * math.cos(lean)) for a, b in corners]
