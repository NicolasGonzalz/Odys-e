"""Les trois ailes du hall : les casernes, les générateurs pris dans la glace, les capsules de stase."""
import math
import random

from mathutils import Vector

from ..organic import tube
from ..quads import UP, Quads
from ..shapes import cylinder
from ..snowy import drift, icicles
from .colors import palette
from .growth import ivy, root
from .plan import plan
from .props import barrel, crate, papers, pipe, sign, suitcase, text
from .shell import AXES, room, throat
from .side import side_of


def wings_parts():
    rng, quads, colors = random.Random(33), Quads(), palette()
    quads.box((0, 0, -plan.FOOT + 0.1), AXES, (36, 60, 0.2), colors["dark"])
    for space, rust, beams in ((plan.BARRACKS, 0.4, "x"), (plan.POWER, 0.7, "y"), (plan.STASIS, 0.35, "x")):
        room(quads, colors, space, rng, rust, beams)
    for passage in plan.PARTS["grand_bunker_ailes"].throats:
        throat(quads, colors, passage, rng)
    parts = [*_barracks(quads, colors, rng), *_power(quads, colors, rng), *_stasis(quads, colors, rng)]
    return [quads.build("ailes"), *parts]


# --- Les casernes -------------------------------------------------------------------------------------

def _barracks(quads, colors, rng):
    for x, y in plan.BUNKS:
        _bunk(quads, colors, x, y, rng)
    for k, (x, y) in enumerate(plan.LOCKERS):
        _locker(quads, colors, x, y, ajar=k in (2, 6))
    for x, y in plan.TABLES:
        _table(quads, colors, x, y)
    for x, y in ((-20, 23), (-12, 24), (-4, 24)):
        papers(quads, colors, x, y, 0, 8, 1.2, rng)
    for k, (x, y) in enumerate(((-25, 21.4), (-21.4, 25), (-8.2, 25.6), (-1.6, 24.8))):
        suitcase(quads, colors, x, y, k, ("cloth", "leather", "blue", "cloth_red")[k], k % 2 == 0)
    west = side_of(plan.BARRACKS, "ouest")
    return [sign(quads, colors, west, 23, 3.4, "ÉQUIPE DE GARDE", 0.45, 5.4, 0)]


def _bunk(quads, colors, x, y, rng):
    """Un lit de camp à deux étages, couverture défaite."""
    for dx in (-0.46, 0.46):
        for dy in (-1.0, 1.0):
            quads.box((x + dx, y + dy, 0.95), AXES, (0.07, 0.07, 1.9), colors["iron_dark"])
    head = 1 if y > 23 else -1
    for z in (0.45, 1.45):
        quads.box((x, y, z), AXES, (0.96, 2.06, 0.08), colors["iron_dark"])
        quads.box((x, y, z + 0.12), AXES, (0.84, 1.94, 0.16), colors["paper"])
        quads.box((x, y + head * 0.75, z + 0.24), AXES, (0.6, 0.34, 0.1), colors["snow"])
        cover = rng.uniform(0.9, 1.3)
        quads.box((x + rng.uniform(-0.04, 0.04), y - head * (0.99 - cover / 2), z + 0.17), AXES, (0.92, cover, 0.12), colors[rng.choice(("cloth", "cloth", "blue"))])


def _locker(quads, colors, x, y, ajar):
    quads.box((x, y, 1.0), AXES, (0.88, 0.56, 2.0), colors["iron_dark" if ajar else "iron"])
    if ajar:
        axis = Vector((math.cos(1.9), math.sin(1.9), 0))
        quads.box(Vector((x - 0.4, y + 0.3, 1.0)) + axis * 0.4, (axis, Vector((-axis.y, axis.x, 0)), UP), (0.8, 0.04, 1.86), colors["iron"])
        quads.box((x, y + 0.29, 1.2), AXES, (0.7, 0.02, 0.03), colors["steel"])
        return
    quads.box((x, y + 0.29, 1.0), AXES, (0.78, 0.03, 1.86), colors["blue"])
    for k in range(4):
        quads.box((x, y + 0.31, 1.6 + 0.08 * k), AXES, (0.5, 0.02, 0.03), colors["black"])
    quads.box((x + 0.28, y + 0.32, 1.0), AXES, (0.05, 0.05, 0.2), colors["rust"])


def _table(quads, colors, x, y):
    quads.box((x, y, 0.76), AXES, (2.4, 1.0, 0.08), colors["wood"])
    for dx in (-1.05, 1.05):
        quads.box((x + dx, y, 0.36), AXES, (0.1, 0.8, 0.72), colors["iron_dark"])
    for dx, dy, tone in ((-0.6, 0.1, "rust"), (0.1, -0.2, "iron"), (0.7, 0.2, "yellow")):
        quads.box((x + dx, y + dy, 0.87), AXES, (0.14, 0.14, 0.15), colors[tone])
    for dx in (-0.6, 0.6):
        quads.box((x + dx, y - 0.85, 0.44), AXES, (0.42, 0.42, 0.06), colors["wood_dark"])
        quads.box((x + dx, y - 0.85, 0.21), AXES, (0.3, 0.3, 0.42), colors["iron_dark"])


# --- Les générateurs ----------------------------------------------------------------------------------

def _power(quads, colors, rng):
    """Trois turbines couchées, éteintes ; le givre et les stalactites, un pupitre où tout remettre en route."""
    parts = []
    for k, (x, y) in enumerate(plan.TURBINES):
        parts += _turbine(quads, colors, k, x, y)
    top, (x0, x1), (y0, y1) = plan.POWER.high, plan.POWER.x, plan.POWER.y
    for y in (18.5, 23.5, 28.5, 33.5):
        icicles(quads, (x0 + 1, y, top - 0.5), (x1 - 1, y, top - 0.5), 26, 2.2, rng)
    for x, y, wide in ((5.4, 34, 2.4), (13.8, 34.6, 2.8), (26.2, 34.6, 2.4), (30.6, 34, 2.4), (30.8, 18, 2.0)):
        drift(quads, (x, y, -0.05), (wide, wide, 0.7), rng)
    _panel(quads, colors, 17.0, 35.5)
    return parts + [sign(quads, colors, side_of(plan.POWER, "nord"), 17, 6.2, "COURANT COUPÉ", 0.7, 7.6, -90)]


def _turbine(quads, colors, k, x, y):
    radius, long = plan.TURBINE_R, plan.TURBINE_L
    z = radius + 0.4
    ends = [(x, y - long / 2, z), (x, y - long / 2 + 0.7, z), (x, y + long / 2 - 0.7, z), (x, y + long / 2, z)]
    parts = [tube(f"turbine_{k}", ends, [radius * 0.72, radius, radius, radius * 0.72], colors["iron"], sides=14)]
    for dy in (-3.4, -1.1, 1.2, 3.5):
        parts.append(tube(f"cercle_{k}_{dy}", [(x, y + dy - 0.16, z), (x, y + dy + 0.16, z)], [radius * 1.05] * 2, colors["rust" if dy != 1.2 else "yellow"], sides=14))
    for dy in (-3.4, 3.5):
        quads.box((x, y + dy, 0.6), AXES, (radius * 1.9, 0.9, 1.2), colors["wall"][1])
    parts.append(pipe(f"echappement_{k}", [(x, y + 2, z + radius * 0.8), (x, y + 2, 7.4), (x, 36, 7.4)], 0.4, colors["rust_dark"], 8))
    quads.box((x, y - long / 2 - 0.05, z), AXES, (0.9, 0.14, 0.9), colors["iron_dark"])
    quads.box((x, y - long / 2 - 0.13, z + 0.1), AXES, (0.4, 0.04, 0.16), colors["red"])
    return parts


def _panel(quads, colors, x, y):
    """Le tableau électrique : armoires, manettes baissées, voyants rouges."""
    for k in range(4):
        at = x - 2.4 + 1.6 * k
        quads.box((at, y, 1.2), AXES, (1.5, 0.8, 2.4), colors["iron"])
        quads.box((at, y - 0.42, 1.35), AXES, (1.2, 0.04, 1.6), colors["iron_dark"])
        for j in range(3):
            quads.box((at - 0.35 + 0.35 * j, y - 0.45, 1.9), AXES, (0.12, 0.05, 0.12), colors["red"])
        quads.beam((at, y - 0.42, 1.2), (at, y - 0.75, 0.85), 0.09, colors["yellow"])


# --- Les capsules de stase ----------------------------------------------------------------------------

def _stasis(quads, colors, rng):
    """Des rangées de capsules sur deux étages : presque toutes éteintes, quelques-unes ouvertes, d'autres vertes de mousse."""
    for y in plan.STASIS_ROWS:
        way = 1 if plan.STASIS_ROWS.index(y) % 2 else -1
        for near, far in ((-19.4, -5.4), (4.6, 18.6)):
            for z in (2.62, 5.3):
                quads.box(((near + far) / 2, y, z), AXES, (far - near, 1.5, 0.14), colors["steel"])
            for x in (near + 0.06, far - 0.06):
                quads.box((x, y, 2.7), AXES, (0.14, 1.5, 5.4), colors["steel"])
        for x in plan.STASIS_X:
            for z in (0.0, 2.7):
                _capsule(quads, colors, x, y, z, way, rng.choices(("eteinte", "vive", "mousse", "vide"), (12, 2, 2, 2))[0])
    parts = [pipe(f"froid_{k}", [(x, y, 5.55), (-x, y, 5.55)], 0.2, colors["iron"], 8) for k, (x, y) in enumerate((19.8, y) for y in plan.STASIS_ROWS)]
    parts.append(ivy("lierre_stase", [((x, y - 0.85, 5.4), (0, -1, 0), 1.0, 3.0, 120) for x, y in ((-12, -20.4), (9, -25.8), (15, -31.2))], rng))
    parts += [root("racine_stase", [(17, -37.6, 8), (15, -34, 5.6), (14, -33.4, 0.2), (9, -34, 0.1)], 0.35, colors["bark"], rng)]
    return parts


def _capsule(quads, colors, x, y, z, way, state):
    """Une cuve debout aux angles coupés, la vitre vers l'allée."""
    outline = [(-0.8, -0.65), (0.8, -0.65), (0.8, 0.25), (0.5, 0.62), (-0.5, 0.62), (-0.8, 0.25)]
    corners = [Vector((x + a, y + way * b, 0)) for a, b in outline]
    for k in range(6):
        a, b = corners[k], corners[(k + 1) % 6]
        out = Vector(((b - a).y, -(b - a).x, 0)) * way
        quads.face([a + UP * z, b + UP * z, b + UP * (z + 2.4), a + UP * (z + 2.4)], out.normalized(), colors["iron"])
    quads.face([c + UP * (z + 2.4) for c in corners], UP, colors["iron_dark"])
    glass = {"eteinte": "glass", "vive": "stasis", "mousse": "moss", "vide": "black"}[state]
    quads.box((x, y + way * 0.63, z + 1.35), AXES, (0.86, 0.05, 1.6), colors[glass])
    for dx in (-0.47, 0.47):
        quads.box((x + dx, y + way * 0.62, z + 1.35), AXES, (0.08, 0.1, 1.76), colors["iron_dark"])
    if state != "eteinte":
        quads.box((x, y + way * 0.66, z + 0.35), AXES, (0.3, 0.05, 0.08), colors["stasis" if state == "vive" else "red"])
