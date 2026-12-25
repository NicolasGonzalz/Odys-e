"""La salle de contrôle, la chambre de la Porte éteinte et le tunnel que les racines ont pris."""
import math
import random

from mathutils import Vector

from ..organic import tube
from ..quads import UP, Quads
from ..shapes import cylinder
from .colors import palette
from .growth import egg, ivy, root, shelf_fungus, toadstool
from .plan import plan
from .props import crate, papers, pipe, sign
from .shell import AXES, deck, flight, hazard, rail, room, throat
from .side import side_of

SEGMENTS = 32


def gate_parts():
    rng, quads, colors = random.Random(48), Quads(), palette()
    quads.box((70, 0, -plan.FOOT + 0.1), AXES, (30, 30, 0.2), colors["dark"])
    room(quads, colors, plan.CONTROL, rng, 0.35)
    room(quads, colors, plan.GATE, rng, 0.28)
    room(quads, colors, plan.TUNNEL, rng, 0.8)
    for passage in plan.PARTS["grand_bunker_porte"].throats:
        throat(quads, colors, passage, rng)
    _window(quads, colors)
    _desks(quads, colors, rng)
    _balcony(quads, colors)
    _dais(quads, colors)
    parts = _ring(quads, colors) + _life(colors, rng) + _tunnel(colors, rng)
    signs = [sign(quads, colors, side_of(plan.GATE, "nord"), 67, 14, "PORTE 07", 2.0, 14, -90), sign(quads, colors, side_of(plan.CONTROL, "ouest"), 5.4, plan.DECK_Z + 3.6, "MURAILLE EST", 0.42, 4.2, 0)]
    return [quads.build("porte"), *signs, *parts]


def _window(quads, colors):
    """La grande baie de la salle de contrôle : montants d'acier, vitres tombées."""
    _x, (y0, y1), low, high = plan.WINDOW.x, plan.WINDOW.y, plan.WINDOW.z, plan.WINDOW.z + plan.WINDOW.high
    for k in range(5):
        y = y0 + 0.08 + (y1 - y0 - 0.16) * k / 4
        quads.box((48.5, y, (low + high) / 2), AXES, (0.16, 0.16, high - low), colors["iron_dark"])
    for z in (low + 0.06, high - 0.06):
        quads.box((48.5, (y0 + y1) / 2, z), AXES, (0.2, y1 - y0, 0.12), colors["iron_dark"])
    for y, reach in ((y0 + 0.9, 0.7), (y0 + 5.0, 0.5), (y1 - 1.0, 0.9)):       # des éclats restés dans les angles
        quads.face([(48.5, y - 0.6, low + 0.1), (48.5, y + 0.7, low + 0.1), (48.5, y - 0.2, low + 0.1 + reach)], Vector((-1, 0, 0)), colors["glass"])
        quads.face([(48.52, y - 0.6, low + 0.1), (48.52, y + 0.7, low + 0.1), (48.52, y - 0.2, low + 0.1 + reach)], Vector((1, 0, 0)), colors["glass"])


def _desks(quads, colors, rng):
    """Trois pupitres face à la baie, un écran encore en veille ; le grand levier au milieu."""
    z = plan.DECK_Z
    for k, (x, y) in enumerate(plan.DESKS):
        quads.box((x, y, z + 0.45), AXES, (1.1, 3.9, 0.9), colors["iron"])
        lean = Vector((0.5, 0, 0.87))
        quads.box((x, y, z + 0.98), (Vector((0.87, 0, 0.5)), Vector((0, 1, 0)), Vector((-0.5, 0, 0.87))), (1.15, 3.8, 0.1), colors["iron_dark"])
        for j in range(3):
            tone = "screen" if (k, j) in ((1, 1), (0, 2)) else "black"
            quads.box((x + 0.42, y - 1.25 + 1.25 * j, z + 1.52), AXES, (0.1, 1.0, 0.66), colors["iron_dark"])
            quads.box((x + 0.355, y - 1.25 + 1.25 * j, z + 1.52), AXES, (0.04, 0.88, 0.54), colors[tone])
            quads.box((x + 0.42, y - 1.25 + 1.25 * j, z + 1.18), AXES, (0.08, 0.12, 0.3), colors["iron_dark"])
        for j in range(8):
            quads.box((x - 0.24, y - 1.6 + 0.45 * j, z + 0.9), AXES, (0.1, 0.1, 0.08), colors[("red", "yellow", "paper")[j % 3]])
        quads.box((x - 1.3, y + 0.4, z + 0.5), AXES, (0.5, 0.5, 0.1), colors["cloth"])
        quads.box((x - 1.55, y + 0.4, z + 0.9), AXES, (0.08, 0.48, 0.7), colors["cloth"])
        quads.box((x - 1.3, y + 0.4, z + 0.225), AXES, (0.12, 0.12, 0.45), colors["iron_dark"])
    _lever(quads, colors)
    papers(quads, colors, 38, -5, z, 14, 1.2, rng)


def _lever(quads, colors):
    """Le socle du levier de la muraille : ce qu'on est venu chercher. Le bras lui-même est posé par le client, qui l'anime."""
    (x, y), z = plan.LEVER, plan.DECK_Z
    quads.box((x, y, z + 0.4), AXES, (0.9, 0.9, 0.8), colors["iron"])
    quads.box((x, y, z + 0.82), AXES, (1.0, 1.0, 0.08), colors["yellow"])
    for way in (-0.2, 0.2):
        quads.box((x, y + way, z + 0.98), AXES, (0.5, 0.1, 0.3), colors["iron_dark"])
    quads.box((x, y, z + 0.006), AXES, (2.0, 2.0, 0.02), colors["yellow"])
    quads.box((x, y, z + 0.016), AXES, (1.7, 1.7, 0.02), colors["black"])


def _balcony(quads, colors):
    (x, y), z = plan.BALCONY, plan.DECK_Z
    deck(quads, colors, x, y, z)
    rail(quads, colors, (52.95, -18, z), (52.95, 9, z))
    rail(quads, colors, (52.95, 9, z), (52.75, 9, z))
    for at in (-15, -8, -1, 6):
        quads.beam((50, at, z - 2.6), (52.6, at, z - 0.3), 0.24, colors["steel"])
    across, (y0, y1) = plan.GATE_STAIR
    flight(quads, colors, "y", y1, across, 0.0, plan.GATE_STEPS, 0.3, way=-1)


def _dais(quads, colors):
    below = 0.0
    for (x0, x1), half, top in plan.DAIS:
        quads.box(((x0 + x1) / 2, 0, (top + below) / 2 - 0.05), AXES, (x1 - x0, 2 * half, top - below + 0.1), colors["wall"][0])
        quads.box((x0 + 0.12, 0, top + 0.005), AXES, (0.24, 2 * half, 0.02), colors["yellow"])
        below = top


def _ring(quads, colors):
    """La Porte éteinte : un anneau d'acier sombre à crans, sa bande de lumière morte, deux massifs qui le tiennent."""
    x, radius, z = plan.RING_X, plan.RING_R, plan.RING_Z
    def at(k, r, dx):
        a = math.tau * k / SEGMENTS
        return Vector((x + dx, math.cos(a) * r, z + math.sin(a) * r))
    for k in range(SEGMENTS):
        tone = colors["iron" if k % 4 else "steel"]
        inner, outer, half = radius - 0.9, radius + (0.5 if k % 4 else 0.85), 0.8 if k % 4 else 1.0
        out = at(k + 0.5, 1, 0) - Vector((x, 0, z))
        for dx, normal in ((-half, Vector((-1, 0, 0))), (half, Vector((1, 0, 0)))):
            quads.face([at(k, inner, dx), at(k + 1, inner, dx), at(k + 1, outer, dx), at(k, outer, dx)], normal, tone)
            quads.face([at(k, inner + 0.35, dx * 1.03), at(k + 1, inner + 0.35, dx * 1.03), at(k + 1, inner + 0.7, dx * 1.03), at(k, inner + 0.7, dx * 1.03)], normal, colors["glass" if k % 7 else "stasis"])
        for r, normal in ((inner, -out), (outer, out)):
            quads.face([at(k, r, -half), at(k + 1, r, -half), at(k + 1, r, half), at(k, r, half)], normal, tone)
        for edge in (k, k + 1):
            quads.face([at(edge, inner, -half), at(edge, outer, -half), at(edge, outer, half), at(edge, inner, half)], (at(edge + (0.25 if edge > k else -0.25), radius, 0) - at(edge, radius, 0)).normalized(), tone)
    for way in (-1, 1):
        y = way * (radius + 0.6)
        quads.box((x, y, 4.5), AXES, (3.0, 3.4, 9.0), colors["wall"][2])
        quads.box((x, y, 9.1), AXES, (3.3, 3.7, 0.4), colors["steel"])
        hazard(quads, colors, _face(x - 1.5), (y - 1.7, y + 1.7), (1.4, 2.2), 0.02, 0.8)
    parts = []
    for way in (-1, 1):
        for k, high in enumerate((3.0, 5.5)):
            sag = [(x + 0.6 * k - t, way * (10.9 + 7.1 * t), high + t + 1.8 * (4 * t * t - 4 * t)) for t in (j / 8 for j in range(9))]
            parts.append(pipe(f"cable_{way}_{k}", sag, 0.2, colors["iron_dark"], 7))
    return parts


def _face(x):
    from .side import Side
    return Side("y", x, -1)


def _life(colors, rng):
    """Gaïa a gagné la salle : de grosses racines passent dans l'anneau et le long des murs, des champignons luisent."""
    paths = [[(83.6, 15, 9), (80, 11, 11), (76.4, 7.4, 13.8), (74, 3, 17.4), (71, 1.5, 22.9)], [(83.6, -9, 5), (80, -8, 3), (77.4, -5.5, 2.2), (74.6, -4, 1.2), (69, -5.5, 0.2), (63, -4.4, 0.05)],
             [(83.5, 6, 14), (83, 2, 9), (81, 0.5, 3.5), (78, 1.5, 1.2), (73.5, 1.0, 0.95), (68.4, 3, 0.6), (62, 6.5, 0.05)], [(82, 17.6, 22), (81, 17.5, 15), (83, 17.3, 8), (80, 17, 3), (76, 16.4, 0.1)],
             [(70, -17.6, 23), (72, -17.5, 15), (69.4, -17.4, 8), (71, -17, 2), (68, -15, 0.05)], [(83.7, 11, 8), (83.4, 9.5, 5.3), (82.5, 7.4, 2.4), (80, 6.4, 0.9)]]
    parts = [root(f"racine_porte_{k}", path, (0.62, 0.55, 0.6, 0.5, 0.5, 0.4)[k], colors["bark"], rng) for k, path in enumerate(paths)]
    for k, (at, out) in enumerate((((83.9, 13.8, 6.6), (-1, 0, 0)), ((83.9, 4.6, 7.0), (-1, 0, 0)), ((83.9, -7, 6.5), (-1, 0, 0)), ((80, 17.9, 6), (0, -1, 0)), ((71.8, -17.9, 5), (0, 1, 0)), ((83.9, -12.6, 3), (-1, 0, 0)))):
        parts += shelf_fungus(f"polypore_{k}", at, out, 2.0, colors, rng)
    for k, (x, y, z, tall) in enumerate(((66.4, -10.6, 0, 0.7), (65.4, -11.2, 0, 0.45), (82.8, 7, 0, 0.9), (79, 14.6, 0, 0.8), (80.4, 14, 0, 0.5), (62.6, 8.4, 0, 0.5), (72, 9.7, 0, 0.7), (83, -14.6, 0, 1.0), (82, -15.6, 0, 0.6))):
        parts += toadstool(f"champignon_{k}", x, y, z, tall, colors, rng)
    for k, (x, y, high) in enumerate(((81.6, 15.4, 1.5), (82.6, -11.4, 1.7), (80.4, -13.2, 1.1))):
        parts += egg(f"oeuf_{k}", x, y, 0, high, colors, rng)
    parts.append(ivy("lierre_porte", [((76, 0, 18.0), (-1, 0, 0), 2.2, 4.0, 260), ((74.4, 9.2, 9.2), (-1, 0, 0), 1.0, 5.0, 200), ((74.4, -9.2, 9.2), (-1, 0, 0), 1.0, 3.0, 150), ((66, 17.8, 21), (0, -1, 0), 2.6, 5.0, 240),
                                      ((52.9, -3, 7.0), (1, 0, 0), 1.6, 3.0, 160), ((83.8, 11, 6.4), (-1, 0, 0), 2.2, 2.6, 220)], rng))
    return parts


def _tunnel(colors, rng):
    """Le béton disparaît sous les racines à mesure qu'on avance ; au bout, un enchevêtrement qui ferme encore le passage."""
    (x0, x1), (y0, y1), high = plan.TUNNEL.x, plan.TUNNEL.y, plan.TUNNEL.high
    parts = []
    for k in range(20):
        x, side, up = x0 + 1 + 1.45 * k, y0 if k % 2 else y1, rng.uniform(0.5, 1.0)
        way = 1 if side == y0 else -1
        path = [(x, side + way * 0.05, 0.02), (x + rng.uniform(0.2, 1.4), side + way * 0.2, high * 0.5), (x + rng.uniform(0.3, 2), side + way * 0.4, high - 0.35), (x + rng.uniform(0.5, 2.4), side + way * (1.6 + 1.6 * up), high + 0.1)]
        parts.append(root(f"racine_tunnel_{k}", [(min(p[0], x1), p[1], p[2]) for p in path], 0.14 + 0.014 * k, colors["bark"], rng))
    for k in range(16):                                    # le bouchon
        a, b = rng.uniform(y0, y1), rng.uniform(y0, y1)
        x = x1 - rng.uniform(0.4, 2.8)
        parts.append(root(f"bouchon_{k}", [(x, a, -0.1), (x - rng.uniform(-0.3, 0.6), (a + b) / 2, high / 2), (x + rng.uniform(-0.2, 0.4), b, high + 0.1)], rng.uniform(0.35, 0.6), colors["bark"], rng))
    for k in range(9):
        x, side = x0 + 2.5 + 3 * k, y0 if k % 2 == 0 else y1
        parts += shelf_fungus(f"polypore_t{k}", (x, side, rng.uniform(1.4, 2.6)), (0, 1 if side == y0 else -1, 0), 1.4, colors, rng)
        parts += toadstool(f"champignon_t{k}", x + 1.2, side + (0.5 if side == y0 else -0.5), 0, rng.uniform(0.35, 0.9), colors, rng)
    parts += egg("oeuf_tunnel", x1 - 4.2, y1 - 1.0, 0, 1.4, colors, rng) + egg("oeuf_tunnel_b", x1 - 7.6, y0 + 0.8, 0, 1.0, colors, rng)
    parts.append(ivy("lierre_tunnel", [((x, y, 4.5), (0, 1 if y < 11 else -1, 0), 1.3, 2.4, 110) for x, y in ((98, y0 + 0.1), (105, y1 - 0.1), (110, y0 + 0.1), (114, y1 - 0.1))], rng))
    return parts
