"""Le cœur de la montagne : le quai d'arrivée et le grand hall, ses huit piliers, ses passerelles, les trois ailes annoncées."""
import random

from ..quads import Quads
from ..snowy import icicles
from .colors import palette
from .growth import ivy, root, shelf_fungus
from .plan import plan
from .props import barrel, bench, crate, papers, pipe, sign, text
from .shell import AXES, deck, flight, hazard, rail, room, throat
from .side import Side, rust_patch, side_of
from .wagon import wagon


def hall_parts():
    rng, quads, colors = random.Random(21), Quads(), palette()
    quads.box((-10, 0, -plan.FOOT + 0.1), AXES, (80, 22, 0.2), colors["dark"])
    room(quads, colors, plan.ARRIVAL, rng, 0.5, beams="y")
    room(quads, colors, plan.HALL, rng, 0.45)
    throat(quads, colors, plan.PARTS["grand_bunker_hall"].throats[0], rng)
    letters = wagon(quads, colors, plan.ARRIVAL_TRACK_X)
    _columns(quads, colors, rng)
    _decks(quads, colors)
    for x, y, side, high in plan.CRATES:
        crate(quads, colors, x, y, side, high)
    for x, y in ((0, 0), (12, 5), (-18, 3), (22, -2), (-40, 3)):
        papers(quads, colors, x, y, 0, 9, 1.6, rng)
    for y in (-13, 13):
        for x in (-15, 5, 25):
            icicles(quads, (x - 3, y * 0.985, 20), (x + 3, y * 0.985, 20), 8, 1.3, rng)
    return [*letters, *_signs(quads, colors), quads.build("hall"), *_pipes(colors), *_life(colors, rng)]


def _columns(quads, colors, rng):
    """Des piliers carrés, cerclés d'acier, la base rayée, leur numéro peint."""
    half, high = plan.COLUMN / 2, plan.HALL.high
    for x, y in plan.COLUMNS:
        quads.box((x, y, high / 2), AXES, (plan.COLUMN - 0.08, plan.COLUMN - 0.08, high), colors["wall"][2])
        for z in (3.2, 10.0, 16.5):
            quads.box((x, y, z), AXES, (plan.COLUMN + 0.12, plan.COLUMN + 0.12, 0.35), colors["steel"])
        for way in (-1, 1):
            hazard(quads, colors, Side("x", y + way * half, way), (x - half, x + half), (0.05, 1.1), 0.0, 0.5)
            hazard(quads, colors, Side("y", x + way * half, way), (y - half, y + half), (0.05, 1.1), 0.0, 0.5)
            rust_patch(quads, colors, Side("x", y + way * half, way), x, high - 4, 1.0, 4.0, -0.02, rng)


def _decks(quads, colors):
    z = plan.DECK_Z
    for x, y in plan.DECKS:
        deck(quads, colors, x, y, z)
        for k in range(int((x[1] - x[0]) / 7) + 1 if x[1] - x[0] > 5 else 0):       # les consoles
            at, wall = x[0] + 1 + 7 * k, -13 if y[0] < 0 else 13
            if at < 27:
                quads.beam((at, wall, z - 2.4), (at, wall * 0.79, z - 0.3), 0.22, colors["steel"])
    rail(quads, colors, (-12, -10.05, z), (27, -10.05, z))
    rail(quads, colors, (-12, 10.05, z), (27, 10.05, z))
    rail(quads, colors, (27.05, -10, z), (27.05, 10, z))
    rail(quads, colors, (-11.95, 10, z), (-11.95, 13, z))
    (x0, _x1), across = plan.DECK_STAIR
    flight(quads, colors, "x", x0, across, 0.0, plan.DECK_STEPS, plan.DECK_RUN)
    for y in across:
        quads.beam((-12.2, y, 0), (-12.2, y, z - 0.3), 0.2, colors["steel"])


def _signs(quads, colors):
    south, north, west, east = (side_of(plan.HALL, name) for name in ("sud", "nord", "ouest", "est"))
    return [sign(quads, colors, north, -15, 4.9, "CASERNES", 0.75, 6, -90), sign(quads, colors, north, 17, 4.9, "GÉNÉRATEURS", 0.75, 7.4, -90),
            sign(quads, colors, south, 0, 5.2, "CAPSULES DE STASE", 0.7, 9.4, 90), sign(quads, colors, west, 0, 6.0, "QUAI", 0.75, 3.4, 0),
            sign(quads, colors, east, 0, 11.4, "CONTRÔLE", 0.8, 6, 180), sign(quads, colors, east, 0, 15.6, "ODYSSÉE", 2.4, 13, 180)]


def _pipes(colors):
    parts = []
    for y, radius, tone in ((-12.2, 0.42, "iron"), (-11.2, 0.22, "rust"), (12.2, 0.42, "rust_dark"), (11.3, 0.2, "yellow")):
        parts.append(pipe(f"conduite_{y}", [(-30, y, 17.6), (30, y, 17.6)], radius, colors[tone], 10))
    for x in (-27, 29):
        parts.append(pipe(f"descente_{x}", [(x, 12.3, 17.6), (x, 12.3, 0)], 0.3, colors["iron"], 8))
    return parts


def _life(colors, rng):
    """La vie entre par l'est : des racines percent le plafond du fond, du lierre pend aux passerelles."""
    parts = [part for k, (x, y) in enumerate(((-28.6, 11.6), (-27.8, 12.2), (-28.8, 10.6), (25, -7.2), (25.6, -6.4))) for part in barrel(f"hall_{k}", x, y, colors, k % 3 == 1)]
    for k, path in enumerate(([(28, 12.6, 20), (26, 12.4, 15), (28.4, 12.5, 10), (27.5, 12.3, 7.1)], [(24, -12.6, 20), (26, -12.5, 14), (23.5, -12.4, 9.5), (25, -12.2, 7.1)],
                              [(29.6, 8, 20), (29.5, 5.6, 16), (29.6, 7.5, 12.8)], [(29.6, -8, 20), (29.5, -6, 14), (29.6, -8.6, 9)])):
        parts.append(root(f"racine_{k}", path, 0.34, colors["bark"], rng))
    for k, (at, out) in enumerate((((29.8, 7.6, 11), (-1, 0, 0)), ((29.8, -8.2, 10), (-1, 0, 0)), ((26, -12.8, 9), (0, 1, 0)))):
        parts += shelf_fungus(f"polypore_{k}", at, out, 1.6, colors, rng)
    parts.append(ivy("lierre_hall", [((x, -9.95, 7.1), (0, 1, 0), 1.0, fall, 110) for x, fall in ((4, 2.2), (19, 3.2))] + [((x, 9.95, 7.1), (0, -1, 0), 1.0, fall, 110) for x, fall in ((-5, 1.8), (23, 3.4))]
                     + [((26.95, 4, 7.1), (-1, 0, 0), 1.2, 3.6, 150), ((29.7, 0, 19), (-1, 0, 0), 2.0, 3.0, 200)], rng))
    return parts
