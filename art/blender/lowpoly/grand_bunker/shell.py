"""La coque des salles : murs de plaques de béton, sols à joints, plafonds à poutres, passages encadrés, garde-corps, néons."""
import math

from mathutils import Vector

from ..quads import UP
from .plan import plan
from .side import SIDES, Side, chip, rust_patch, side_of

AXES = ((1, 0, 0), (0, 1, 0), UP)
PANEL_M, ROW_M, OUT, JOINT = 4.0, 4.6, 0.09, 0.05


def room(quads, colors, space, rng, rust=0.5, beams="x"):
    for name in SIDES:
        side = side_of(space, name)
        for start, end, low, high in plan.spans(space, name):
            wall(quads, colors, side, (start, end), (low, high), rng, rust)
        for opening in plan.openings(space, name):
            frame(quads, colors, side, opening)
    floor(quads, colors, space)
    ceiling(quads, colors, space, beams)
    for lamp in space.lamps:
        fixture(quads, colors, lamp, _support(space, lamp))


def _support(space, lamp):
    """Ce à quoi la lampe pend : la passerelle du hall si elle est dessous, sinon le plafond."""
    x, y, z, _kind = lamp
    under_deck = space is plan.HALL and z < plan.DECK_Z and any(a <= x <= b and c <= y <= d for (a, b), (c, d) in plan.DECKS)
    return plan.DECK_Z - 0.1 if under_deck else space.z + space.high


def wall(quads, colors, side, u, z, rng, rust=0.5):
    """Un pan : le fond sombre, puis des plaques en relief séparées de joints creux, éclats et rouille."""
    side.plate(quads, u, z, 0.0, colors["dark"])
    columns, rows = max(1, round((u[1] - u[0]) / PANEL_M)), max(1, round((z[1] - z[0]) / ROW_M))
    wide, tall = (u[1] - u[0]) / columns, (z[1] - z[0]) / rows
    for column in range(columns):
        for row in range(rows):
            a, low = u[0] + column * wide, z[0] + row * tall
            _panel(quads, colors, side, (a + JOINT, a + wide - JOINT), (low + JOINT * (row > 0), low + tall - JOINT), rng, rust)


def _panel(quads, colors, side, u, z, rng, rust):
    side.block(quads, u, z, (0.0, OUT), colors["wall"][rng.choice((0, 0, 1, 2))])
    wide, tall = u[1] - u[0], z[1] - z[0]
    if wide < 1.2 or tall < 1.2:
        return
    for _ in range(rng.randrange(0, 4)):
        chip(quads, colors, side, rng.uniform(u[0] + 0.3, u[1] - 0.3), rng.uniform(z[0] + 0.3, z[1] - 0.3), rng.uniform(0.07, 0.2), OUT + 0.012, rng)
    if rng.random() < rust and tall > 2:
        reach = min(wide - 0.4, rng.uniform(0.7, 1.7))
        middle = rng.uniform(u[0] + reach / 2 + 0.15, u[1] - reach / 2 - 0.15)
        rust_patch(quads, colors, side, middle, z[1] - 0.03, reach, rng.uniform(0.8, tall * 0.6), OUT + 0.02, rng)


def hazard(quads, colors, side, u, z, out=OUT + 0.03, step=0.6):
    """Une bande de danger à rayures penchées, jaunes sur fond noir."""
    side.plate(quads, u, z, out, colors["black"])
    tall, count = z[1] - z[0], int((u[1] - u[0] - (z[1] - z[0])) / step)
    for k in range(count + 1):
        a = u[0] + k * step
        quads.face([side.point(a, z[0], out + 0.012), side.point(a + step / 2, z[0], out + 0.012), side.point(a + step / 2 + tall, z[1], out + 0.012), side.point(a + tall, z[1], out + 0.012)], side.normal, colors["yellow"])


def frame(quads, colors, side, opening):
    """L'encadrement d'acier d'un passage : montants, linteau rayé."""
    start, end, low, high = opening
    for edge, way in ((start, -1), (end, 1)):
        a, b = sorted((edge, edge + way * 0.4))
        side.block(quads, (a, b), (low, high + 0.4), (0.0, 0.26), colors["iron"])
    side.block(quads, (start, end), (high, high + 0.4), (0.0, 0.26), colors["iron"])
    if end - start > 1.6:
        hazard(quads, colors, side, (start, end), (high + 0.06, high + 0.34), 0.275, 0.45)


def floor(quads, colors, space):
    """Une dalle d'un seul ton, ses joints, et la fosse des voies s'il y en a une."""
    (x0, x1), (y0, y1), pit = space.x, space.y, plan.pit_of(space)
    for a, b in [(x0, x1)] if pit is None else [(x0, pit[0]), (pit[1], x1)]:
        quads.face([(a, y0, space.z), (b, y0, space.z), (b, y1, space.z), (a, y1, space.z)], UP, colors["floor"])
        for k in range(1, math.ceil((b - a) / 4)):
            quads.box((a + 4 * k, (y0 + y1) / 2, space.z), AXES, (0.06, y1 - y0, 0.02), colors["joint"])
        for k in range(1, math.ceil((y1 - y0) / 4)):
            quads.box(((a + b) / 2, y0 + 4 * k, space.z), AXES, (b - a, 0.06, 0.016), colors["joint"])
    if pit:
        _pit(quads, colors, pit, (y0, y1))


def _pit(quads, colors, x, y):
    """La fosse : ses bords rayés, le ballast, deux rails sur traverses."""
    depth, middle = -plan.PIT, (y[0] + y[1]) / 2
    quads.face([(x[0], y[0], depth), (x[1], y[0], depth), (x[1], y[1], depth), (x[0], y[1], depth)], UP, colors["joint"])
    for at, way in ((x[0], 1), (x[1], -1)):
        quads.face([(at, y[0], depth), (at, y[1], depth), (at, y[1], 0), (at, y[0], 0)], Vector((way, 0, 0)), colors["dark"])
    for at, way in ((y[0], 1), (y[1], -1)):
        quads.face([(x[0], at, depth), (x[1], at, depth), (x[1], at, 0), (x[0], at, 0)], Vector((0, way, 0)), colors["dark"])
    for k in range(int((y[1] - y[0]) / 1.2)):
        quads.box((sum(x) / 2, y[0] + 0.6 + 1.2 * k, depth + 0.06), AXES, (2.7, 0.3, 0.14), colors["wood_dark"])
    for way in (-1, 1):
        quads.box((sum(x) / 2 + way * 0.8, middle, depth + 0.2), AXES, (0.12, y[1] - y[0], 0.16), colors["rust"])
    long, stripe = y[1] - y[0], 0.7
    quads.box((x[1] + 0.3, middle, 0.005), AXES, (0.5, long, 0.03), colors["black"])
    for k in range(int(long / (2 * stripe))):
        a = y[0] + 2 * stripe * k
        quads.face([(x[1] + 0.05, a, 0.03), (x[1] + 0.55, a + 0.4, 0.03), (x[1] + 0.55, a + 0.4 + stripe, 0.03), (x[1] + 0.05, a + stripe, 0.03)], UP, colors["yellow"])


def ceiling(quads, colors, space, beams):
    (x0, x1), (y0, y1), top = space.x, space.y, space.z + space.high
    quads.face([(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)], -UP, colors["ceiling"])
    deep = 0.25 + space.high * 0.03
    along = (x0, x1) if beams == "x" else (y0, y1)
    count = max(1, round((along[1] - along[0]) / 5))
    for k in range(count):
        at = along[0] + (k + 0.5) * (along[1] - along[0]) / count
        center, size = ((at, (y0 + y1) / 2, top - deep / 2), (0.35, y1 - y0, deep)) if beams == "x" else (((x0 + x1) / 2, at, top - deep / 2), (x1 - x0, 0.35, deep))
        quads.box(center, AXES, size, colors["steel"])


def throat(quads, colors, passage, rng):
    """Le passage entre deux salles : sol, plafond, deux murs, une bande rayée à hauteur de hanche."""
    (x0, x1), (y0, y1), low, high = passage.x, passage.y, passage.z, passage.z + passage.high
    quads.face([(x0, y0, low), (x1, y0, low), (x1, y1, low), (x0, y1, low)], UP, colors["worn"])
    quads.face([(x0, y0, high), (x1, y0, high), (x1, y1, high), (x0, y1, high)], -UP, colors["ceiling"])
    ends, sides = (passage.x, passage.y) if passage.along == "x" else (passage.y, passage.x)
    for at, inside in ((sides[0], 1), (sides[1], -1)):
        side = Side(passage.along, at, inside)
        wall(quads, colors, side, ends, (low, high), rng, 0.4)


def fixture(quads, colors, lamp, top):
    """Le luminaire de chaque lampe du plan, pendu au plafond quand il en est loin."""
    x, y, z, kind = lamp
    if kind in ("gaia", "ecran", "stase", "glace", "wagon", "spores"):
        return
    glow = colors[{"neon": "neon", "projecteur": "neon", "alerte": "red"}[kind]]
    size = {"neon": (0.35, 2.2, 0.16), "projecteur": (1.3, 1.3, 0.5), "alerte": (0.35, 0.35, 0.3)}[kind]
    quads.box((x, y, z + 0.14 + size[2] / 2), AXES, (size[0] + 0.14, size[1] + 0.14, size[2]), colors["iron_dark"])
    quads.box((x, y, z + 0.1), AXES, (size[0], size[1], 0.12), glow)
    for way in (-1, 1):
        quads.beam((x, y + way * size[1] * 0.35, z + 0.14 + size[2]), (x, y + way * size[1] * 0.35, top + 0.02), 0.05, colors["iron_dark"])


def rail(quads, colors, start, end, solid=False):
    """Un garde-corps d'acier rouillé, d'un point à l'autre (pentes comprises)."""
    a, b = Vector(start), Vector(end)
    bays = max(1, round((b - a).length / 2.2))
    for k in range(bays + 1):
        foot = a.lerp(b, k / bays)
        quads.beam(foot - UP * 0.12, foot + UP * 1.08, 0.08, colors["steel"])
    for height in (0.55, 1.08):
        quads.beam(a + UP * height, b + UP * height, 0.07, colors["rust" if height > 1 else "steel"])


def deck(quads, colors, x, y, z):
    """Une passerelle de caillebotis sur ses longerons."""
    quads.box((sum(x) / 2, sum(y) / 2, z - 0.05), AXES, (x[1] - x[0], y[1] - y[0], 0.1), colors["iron"])
    across = x[1] - x[0] < y[1] - y[0]
    long = (y if across else x)
    for edge in (x if across else y):
        inner = edge + math.copysign(0.09, sum(x if across else y) / 2 - edge)
        center, size = ((inner, sum(y) / 2, z - 0.2), (0.16, y[1] - y[0], 0.32)) if across else ((sum(x) / 2, inner, z - 0.2), (x[1] - x[0], 0.16, 0.32))
        quads.box(center, AXES, size, colors["rust"])
    for k in range(int((long[1] - long[0]) / 1.5)):
        at = long[0] + 0.75 + 1.5 * k
        center, size = ((sum(x) / 2, at, z - 0.16), (x[1] - x[0] - 0.3, 0.1, 0.14)) if across else ((at, sum(y) / 2, z - 0.16), (0.1, y[1] - y[0] - 0.3, 0.14))
        quads.box(center, AXES, size, colors["steel"])


def flight(quads, colors, axis, start, across, bottom, steps, run, way=1):
    """Une volée d'acier qui monte le long de `axis` (`way` : vers + ou vers -), limons et garde-corps compris."""
    def at(u, v, z):
        return Vector((u, v, z)) if axis == "x" else Vector((v, u, z))
    middle, wide = sum(across) / 2, across[1] - across[0]
    size = (run, wide, 0.07) if axis == "x" else (wide, run, 0.07)
    for k in range(steps):
        quads.box(at(start + way * run * (k + 0.5), middle, bottom + plan.STEP * (k + 1) - 0.035), AXES, size, colors["iron"])
    end = start + way * run * steps
    for edge, inside in ((across[0], 0.06), (across[1], -0.06)):
        quads.beam(at(start, edge + inside, bottom), at(end, edge + inside, bottom + steps * plan.STEP - 0.15), 0.2, colors["rust"])
        rail(quads, colors, at(start + way * run, edge + inside, bottom + plan.STEP), at(end, edge + inside, bottom + steps * plan.STEP))
