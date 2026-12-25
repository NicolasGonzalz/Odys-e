"""La Grande Clé : un disque d'acier cranté, brisé en trois tiers que gardent les boss. Il regarde +x ; rayon 17 cm.

Chaque tiers a vécu : bandes de danger de la ville, racines du marais, glace du plateau (modeles/objets/fragment_*.py)."""
import math
import random

from mathutils import Vector

from .materials import flat_material
from .quads import Quads

INNER, BAND_IN, BAND_OUT, OUTER, TOOTH = 0.062, 0.092, 0.122, 0.150, 0.020
HALF = 0.016                 # demi-épaisseur
STEP_DEG = 7.5               # une dent sur deux pas
FRONT = Vector((1, 0, 0))


def at(degrees, radius, x):
    turn = math.radians(degrees)
    return Vector((x, math.cos(turn) * radius, math.sin(turn) * radius))


def metals():
    paint = {"steel": (0.46, 0.49, 0.54), "dark": (0.24, 0.26, 0.30), "break": (0.66, 0.67, 0.70), "yellow": (0.82, 0.58, 0.14), "black": (0.13, 0.13, 0.15),
             "rust": (0.52, 0.28, 0.16), "mossy": (0.33, 0.38, 0.27), "cold": (0.50, 0.58, 0.68), "gold": (0.78, 0.60, 0.30)}
    return {name: flat_material(f"cle_{name}", color) for name, color in paint.items()}


def glow(name, color):
    return flat_material(f"cle_lueur_{name}", color, emission=1.6)


def disc(quads, start, end, body, band, dark, broken, rng, second=None):
    """Le disque entre deux angles, en pas de STEP_DEG. `band` : la couronne en relief (alternée avec `second`) ;
    `broken` : la tranche cassée, irrégulière ; None pour un disque entier."""
    count = round((end - start) / STEP_DEG)
    jag = {0: [rng.uniform(-3, 3) for _ in range(4)], count: [rng.uniform(-3, 3) for _ in range(4)]} if broken else {}

    def corner(k, ring, radius, x):
        return at(start + k * STEP_DEG + (jag[k][ring] if k in jag else 0.0), radius, x)

    for k in range(count):
        tooth = OUTER + (TOOTH if k % 2 else 0.0)
        for ring, (inner, outer) in enumerate(((INNER, BAND_IN), (BAND_IN, BAND_OUT), (BAND_OUT, tooth))):
            raised = HALF + (0.006 if ring == 1 else 0.0)
            tone = (second if second and k // 2 % 2 else band) if ring == 1 else (dark if ring == 0 else body)
            for way in (-1, 1):
                x = way * raised
                quads.face([corner(k, ring, inner, x), corner(k + 1, ring, inner, x), corner(k + 1, ring + 1, outer, x), corner(k, ring + 1, outer, x)], FRONT * way, tone)
        _edges(quads, corner, k, tooth, body)
    if broken:
        for k, way in ((0, -1), (count, 1)):
            _break(quads, corner, k, OUTER + (TOOTH if (k - (k > 0)) % 2 else 0.0), way, broken, start + k * STEP_DEG)


def _edges(quads, corner, k, tooth, body):
    """La tranche : le cran dehors et ses flancs, le trou dedans, les deux marches de la couronne."""
    middle = (corner(k, 3, 1, 0) + corner(k + 1, 3, 1, 0)).normalized()
    quads.face([corner(k, 3, tooth, -HALF), corner(k + 1, 3, tooth, -HALF), corner(k + 1, 3, tooth, HALF), corner(k, 3, tooth, HALF)], middle, body)
    quads.face([corner(k, 0, INNER, -HALF), corner(k + 1, 0, INNER, -HALF), corner(k + 1, 0, INNER, HALF), corner(k, 0, INNER, HALF)], -middle, body)
    if tooth > OUTER:
        along = (corner(k + 1, 3, 1, 0) - corner(k, 3, 1, 0)).normalized()
        for edge, normal in ((k, -along), (k + 1, along)):
            quads.face([corner(edge, 3, OUTER, -HALF), corner(edge, 3, tooth, -HALF), corner(edge, 3, tooth, HALF), corner(edge, 3, OUTER, HALF)], normal, body)
    for way in (-1, 1):
        for ring, radius, normal in ((1, BAND_IN, -middle), (2, BAND_OUT, middle)):
            quads.face([corner(k, ring, radius, way * HALF), corner(k + 1, ring, radius, way * HALF), corner(k + 1, ring, radius, way * (HALF + 0.006)), corner(k, ring, radius, way * (HALF + 0.006))], normal, body)


def _break(quads, corner, k, tooth, way, broken, degrees):
    normal = at(degrees + 90 * way, 1, 0)
    for ring, (inner, outer, thick) in enumerate(((INNER, BAND_IN, HALF), (BAND_IN, BAND_OUT, HALF + 0.006), (BAND_OUT, tooth, HALF))):
        quads.face([corner(k, ring, inner, -thick), corner(k, ring + 1, outer, -thick), corner(k, ring + 1, outer, thick), corner(k, ring, inner, thick)], normal, broken)


def gem(quads, degrees, material, size=0.017):
    """Une pastille lumineuse sertie dans la couronne, visible des deux côtés."""
    middle, along, out = at(degrees, (BAND_IN + BAND_OUT) / 2, 0), at(degrees + 90, 1, 0), at(degrees, 1, 0)
    quads.box(middle, (FRONT, along, out), (2 * HALF + 0.026, size * 1.7, size), material)
