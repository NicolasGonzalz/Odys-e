"""Un pan de l'enceinte des Portes : 16 m de long, 18 m de haut, d'après la planche « La Grande Porte ». Grandes plaques de
béton clair, joints creux, éclats, rouille qui coule, contrefort coiffé de neige, garde-corps au sommet, lierre qui pend. Ce pan
a sa passerelle d'acier rouillé et l'escalier qui y monte ; l'autre (mur_enceinte_nu.py) a la petite porte blindée. La face regarde +x.

Référence : art/concepts/ambiances/zone-4-site-des-portes-lieux.jpeg (La Grande Porte).
"""
import math
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shade_at, shades
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.5, 0.35)
LONG, HIGH, THICK = 16.0, 18.0, 2.4
AXES = ((1, 0, 0), (0, 1, 0), UP)
SEED = 5
FACE = THICK / 2
LOWER_M = 6.4          # le soubassement, en saillie
DECK_M = 6.3           # la passerelle ; l'escalier monte de `STAIR` marches jusqu'à elle
DECK_FROM, DECK_TO, DECK_WIDE = -5.5, 1.4, 1.9
STAIR, RUN_M = 26, 0.24


def build(catwalk=True):
    rng = random.Random(SEED + catwalk)
    quads = Quads()
    colors = palette()
    _panels(quads, colors, rng)
    _buttress(quads, colors, -LONG / 2 + 1.1, rng)
    _parapet(quads, colors)
    clumps = [(4.8, HIGH + 0.6, 1.5, 5.2, 300), (-5.4, HIGH + 0.4, 0.5, 6.5, 120)]
    if catwalk:
        _catwalk(quads, colors)
        _stairs(quads, colors)
        _hatch(quads, colors)
        clumps.append((-1.9, DECK_M + 3.0, 0.7, 1.2, 90))
    else:
        _armored_door(quads, colors)
        clumps += [(3.2, 6.1, 1.0, 4.2, 280), (-0.9, 1.2, 0.5, 1.5, 60)]
    _drifts(quads, colors, rng)
    greens = shades("lierre_froid", (0.13, 0.27, 0.10), (0.40, 0.58, 0.20))
    cards = [card for clump in clumps for card in _ivy(rng, len(greens), *clump)]
    return [quads.build("enceinte"), leaf_cards("lierre", cards, greens)]


def palette():
    return {"wall": [flat_material(f"beton_froid_{i}", c) for i, c in enumerate(((0.56, 0.55, 0.57), (0.50, 0.50, 0.53), (0.61, 0.60, 0.61)))],
            "dark": flat_material("beton_ombre", (0.31, 0.32, 0.36)), "chip": flat_material("beton_eclat", (0.38, 0.38, 0.41)),
            "rust": flat_material("rouille", (0.56, 0.29, 0.15)), "rust_dark": flat_material("rouille_sombre", (0.40, 0.21, 0.13)),
            "steel": flat_material("acier_rouille", (0.36, 0.22, 0.17)), "door": flat_material("porte_acier", (0.40, 0.43, 0.47)),
            "snow": flat_material("neige", (0.90, 0.94, 0.99)), "snow_shade": flat_material("neige_ombre", (0.74, 0.81, 0.93))}


# --- Le béton -----------------------------------------------------------------------------------------

def _panels(quads, colors, rng):
    """Quatre travées, deux hauteurs de plaques sur un soubassement plus épais ; éclats et rouille par-dessus."""
    quads.box((-0.12, 0, HIGH / 2 - 0.5), AXES, (THICK - 0.24, LONG, HIGH + 1), colors["dark"])
    for column in range(4):
        y = -LONG / 2 + 2 + column * 4
        _slab(quads, colors, rng, y, -1.0, LOWER_M, 0.45)
        _slab(quads, colors, rng, y, LOWER_M + 0.1, 11.9, 0.24)
        _slab(quads, colors, rng, y, 12.0, HIGH, 0.24)
    quads.box((0.1, 0, HIGH + 0.2), AXES, (THICK + 0.7, LONG, 0.8), colors["wall"][1])
    quads.box((-0.2, 0, HIGH + 0.72), AXES, (THICK - 0.1, LONG, 0.26), colors["snow"])


def _slab(quads, colors, rng, y, low, high, out):
    quads.box((FACE - 0.24 + out / 2, y, (low + high) / 2), AXES, (out, 3.92, high - low), colors["wall"][rng.randrange(3)])
    x = FACE - 0.24 + out
    for _ in range(rng.randrange(2, 6)):
        _chip(quads, x + 0.012, y + rng.uniform(-1.6, 1.6), rng.uniform(max(low, 0.4) + 0.4, high - 0.4), rng.uniform(0.08, 0.24), rng, colors["chip"])
    slots = [-1.25, 0.0, 1.25]
    rng.shuffle(slots)
    for slot in slots[:rng.choice((1, 1, 2, 2))]:
        top = high - rng.choice((0.02, 0.02, rng.uniform(0.6, 2.0)))
        rust_run(quads, colors, x + 0.02, y + slot, top, rng.uniform(0.6, 1.7), rng.uniform(0.8, min(3.4, top - max(low, 0) - 0.3)), rng)


def _chip(quads, x, y, z, size, rng, material):
    corners = [(math.tau * k / 6, size * rng.uniform(0.6, 1.1)) for k in range(6)]
    quads.face([(x, y + math.cos(a) * r, z + math.sin(a) * r * 0.7) for a, r in corners], Vector((1, 0, 0)), material)


def rust_run(quads, colors, x, y, top, wide, fall, rng):
    """Une plaque de rouille aux bords rongés, d'où coulent deux ou trois traînées ; un cœur plus sombre."""
    for shrink, name, lift in ((1.0, "rust", 0.0), (0.5, "rust_dark", 0.012)):
        fingers = max(5, round(wide * shrink / 0.11))
        ys = [y + wide * shrink * (k / fingers - 0.5) for k in range(fingers + 1)]
        runs = {rng.randrange(1, fingers): rng.uniform(0.6, 1.0) for _ in range(max(1, fingers // 4))}
        tops, lows = [], []
        for k in range(fingers + 1):
            round_off = math.sin(math.pi * (k + 0.35) / (fingers + 0.7))  # la plaque s'arrondit aux deux bouts
            tops.append(top - 0.30 * (1 - round_off) - rng.uniform(0, 0.10) - 0.22 * (1 - shrink))
            lows.append(tops[-1] - 0.10 - shrink * fall * (0.30 * round_off * rng.uniform(0.6, 1.1) + 0.70 * runs.get(k, 0)))
        for k in range(fingers):
            quads.face([(x + lift, ys[k], lows[k]), (x + lift, ys[k + 1], lows[k + 1]), (x + lift, ys[k + 1], tops[k + 1]), (x + lift, ys[k], tops[k])],
                       Vector((1, 0, 0)), colors[name])


def _buttress(quads, colors, y, rng):
    """Le contrefort : plus haut que le mur, évasé au pied, une épaisse coiffe de neige."""
    x, top = FACE + 0.75, HIGH + 2.4
    quads.box((x, y, top / 2 - 0.5), AXES, (1.7, 2.1, top + 1), colors["wall"][2])
    quads.box((x, y, top + 0.2), AXES, (1.95, 2.35, 0.42), colors["snow"])
    quads.box((x, y, top + 0.5), AXES, (1.3, 1.6, 0.22), colors["snow"])
    front, foot = x + 0.85, x + 2.1
    for way in (-1, 1):
        side = y + way * 1.05
        quads.face([(front, side, -1), (foot, side, -1), (foot, side, 1.6), (front, side, 4.2)], Vector((0, way, 0)), colors["wall"][0])
    quads.face([(foot, y - 1.05, 1.6), (foot, y + 1.05, 1.6), (front, y + 1.05, 4.2), (front, y - 1.05, 4.2)], Vector((0.9, 0, 0.45)).normalized(), colors["wall"][0])
    quads.face([(foot, y - 1.05, -1), (foot, y + 1.05, -1), (foot, y + 1.05, 1.6), (foot, y - 1.05, 1.6)], Vector((1, 0, 0)), colors["wall"][0])
    quads.face([(foot + 0.06, y - 1.0, 1.75), (foot + 0.06, y + 1.0, 1.55), (front + 0.45, y + 0.9, 3.4), (front + 0.45, y - 0.7, 3.0)], Vector((0.8, 0, 0.6)).normalized(), colors["snow"])
    rust_run(quads, colors, front + 0.02, y + 0.2, top - 0.02, 1.0, 3.6, rng)
    rust_run(quads, colors, front + 0.02, y - 0.3, 9.5, 0.8, 2.4, rng)


def _parapet(quads, colors):
    """Le garde-corps au sommet du mur."""
    x, z = FACE + 0.15, HIGH + 0.6
    for k in range(7):
        quads.beam((x, -LONG / 2 + 2.6 + k * 2.2, z), (x, -LONG / 2 + 2.6 + k * 2.2, z + 1.15), 0.09, colors["steel"])
    for height in (0.6, 1.1):
        quads.beam((x, -LONG / 2 + 2.3, z + height), (x, LONG / 2, z + height), 0.07, colors["steel"])


# --- La passerelle et l'escalier ----------------------------------------------------------------------

def _catwalk(quads, colors):
    """Un caillebotis sur consoles, son garde-corps, la neige par plaques."""
    near, far, middle = FACE + 0.22, FACE + 0.22 + DECK_WIDE, (DECK_FROM + DECK_TO) / 2
    long = DECK_TO - DECK_FROM
    quads.box(((near + far) / 2, middle, DECK_M - 0.05), AXES, (DECK_WIDE, long, 0.1), colors["steel"])
    quads.box((far - 0.05, middle, DECK_M - 0.16), AXES, (0.16, long, 0.34), colors["rust"])
    for y, wide in ((-4.2, 1.9), (-0.9, 1.3)):
        quads.box((near + 0.75, y, DECK_M + 0.05), AXES, (1.3, wide, 0.1), colors["snow"])
    for y in (DECK_FROM + 0.4, middle, DECK_TO - 0.4):
        quads.beam((near - 0.1, y, DECK_M - 2.1), (far - 0.2, y, DECK_M - 0.25), 0.2, colors["steel"])
        quads.beam((near + 0.04, y, DECK_M - 2.3), (near + 0.04, y, DECK_M - 0.12), 0.18, colors["steel"])
    _rail(quads, colors, [(far - 0.05, DECK_FROM, DECK_M), (far - 0.05, DECK_TO, DECK_M)], 5)
    _rail(quads, colors, [(near + 0.1, DECK_FROM, DECK_M), (far - 0.05, DECK_FROM, DECK_M)], 1)


def _stairs(quads, colors):
    """L'escalier dans le prolongement de la passerelle, le long du mur."""
    near, far = FACE + 0.4, FACE + 0.22 + DECK_WIDE
    rise, end = DECK_M / STAIR, DECK_TO + STAIR * RUN_M
    for k in range(STAIR - 1):
        y, z = DECK_TO + RUN_M * (k + 0.5), DECK_M - rise * (k + 1)
        quads.box(((near + far) / 2, y, z - 0.03), AXES, (far - near - 0.1, RUN_M * 0.96, 0.06), colors["steel"])
        if k % 5 == 2:
            quads.box(((near + far) / 2 + 0.1, y, z + 0.04), AXES, (far - near - 0.5, RUN_M * 0.8, 0.08), colors["snow"])
    for x in (near, far):
        quads.beam((x, DECK_TO, DECK_M - 0.2), (x, end, -0.2), 0.2, colors["rust"])
        _rail(quads, colors, [(x, DECK_TO, DECK_M), (x, end - RUN_M, rise)], 5)
    quads.beam((far, DECK_TO + 0.05, -0.8), (far, DECK_TO + 0.05, DECK_M - 0.1), 0.2, colors["steel"])


def _rail(quads, colors, ends, bays):
    a, b = Vector(ends[0]), Vector(ends[1])
    for k in range(bays + 1):
        foot = a.lerp(b, k / bays)
        quads.beam(foot - Vector((0, 0, 0.1)), foot + Vector((0, 0, 1.1)), 0.08, colors["steel"])
    for height in (0.55, 1.08):
        quads.beam(a + Vector((0, 0, height)), b + Vector((0, 0, height)), 0.07, colors["steel"])


def _hatch(quads, colors):
    """La petite porte à hauteur de passerelle."""
    x, y, z = FACE, -1.9, DECK_M
    quads.box((x + 0.12, y, z + 1.25), AXES, (0.24, 1.7, 2.6), colors["wall"][1])
    quads.box((x + 0.25, y, z + 1.15), AXES, (0.08, 1.15, 2.1), colors["door"])
    quads.box((x + 0.31, y, z + 1.65), AXES, (0.05, 0.5, 0.3), colors["dark"])


# --- La petite porte blindée --------------------------------------------------------------------------

def _armored_door(quads, colors):
    """Encadrement de béton aux angles coupés, porte d'acier au cœur découpé, grille d'aération."""
    x, y = FACE + 0.21, 1.4
    outer, inner = _arch(2.9, 5.9, 1.1), _arch(1.95, 4.95, 0.8)
    front = x + 0.55
    for k in range(len(outer) - 1):
        (a, b), (c, d) = outer[k], outer[k + 1]
        (e, f), (g, h) = inner[k], inner[k + 1]
        quads.face([(front, y + a, b), (front, y + c, d), (front, y + g, h), (front, y + e, f)], Vector((1, 0, 0)), colors["wall"][2])
        out = Vector((0, (b - d) * -1, c - a)).normalized()
        out = out if out.dot(Vector((0, (a + c) / 2, (b + d) / 2 - 2))) > 0 else -out
        quads.face([(x - 0.3, y + a, b), (x - 0.3, y + c, d), (front, y + c, d), (front, y + a, b)], out, colors["wall"][1])
        quads.face([(x + 0.1, y + e, f), (x + 0.1, y + g, h), (front, y + g, h), (front, y + e, f)], -out, colors["dark"])
    quads.face([(x + 0.12, y + a, b) for a, b in inner], Vector((1, 0, 0)), colors["door"])
    quads.box((x + 0.17, y, 3.65), AXES, (0.1, 1.3, 0.7), colors["dark"])
    for k in range(4):
        quads.box((x + 0.24, y, 3.43 + k * 0.15), AXES, (0.05, 1.2, 0.06), colors["door"])
    for low, high, side in ((0.0, 1.3, -0.25), (1.3, 2.0, 0.2), (2.0, 3.1, -0.15)):  # la jointure en zigzag
        quads.box((x + 0.15, y + side, (low + high) / 2), AXES, (0.05, 0.07, high - low), colors["dark"])
    quads.box((x + 0.24, y - 1.3, 2.0), AXES, (0.26, 0.1, 0.7), colors["rust"])
    quads.box((x + 0.35, y, 5.98), AXES, (0.6, 3.5, 0.16), colors["snow"])


def _arch(half, high, cut):
    return [(-half, -0.6), (-half, high - cut), (-half + cut, high), (half - cut, high), (half, high - cut), (half, -0.6)]


def _drifts(quads, colors, rng):
    """La neige soufflée au pied du mur : des talus aux grandes facettes."""
    foot = FACE + 0.2
    heights = [rng.uniform(0.5, 1.7) for _ in range(9)]
    reach = [rng.uniform(1.4, 3.2) for _ in range(9)]
    for k in range(8):
        a, b = -LONG / 2 + 2 * k, -LONG / 2 + 2 * k + 2
        top = [(foot, a, heights[k]), (foot, b, heights[k + 1])]
        low = [(foot + reach[k], a, -0.25), (foot + reach[k + 1], b, -0.25)]
        normal = Vector((0.6, rng.uniform(-0.3, 0.3), 0.8)).normalized()
        quads.face([low[0], low[1], top[1], top[0]], normal, colors["snow" if k % 3 else "snow_shade"])


def _ivy(rng, count, center, top, spread, fall_m, number):
    """Une touffe accrochée en haut, qui s'effile en pendant."""
    cards = []
    for _ in range(number):
        fall = rng.random() ** 1.6
        y = center + max(-1.7, min(1.7, rng.gauss(0, 1))) * spread * (1.0 - 0.75 * fall)
        base = Vector((FACE + rng.uniform(0.25, 0.6), y, top + 0.3 - fall * fall_m))
        size = rng.uniform(0.28, 0.5)
        tip = base + Vector((0.25, rng.uniform(-0.5, 0.5), -1)).normalized() * size
        cards.append({"base": base, "tip": tip, "width": size * 0.45, "normal": Vector((1, 0, 0.3)).normalized(), "widest": 0.3,
                      "shade": shade_at(rng.uniform(0.2, 0.95) * (1.0 - 0.3 * fall), count)})
    return cards
