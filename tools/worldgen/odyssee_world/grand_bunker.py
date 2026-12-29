"""Le grand bunker de la montagne (docs/ZONES.md) : le plan, source unique des modèles (art/blender/lowpoly/grand_bunker/), des
collisions (elements.json) et des lampes (decor.bin). Mètres.

Deux ensembles, reliés par un wagon fermé :
- « quai », sous le plateau, derrière la Grande Porte : +x regarde la porte ;
- « coeur », au fond de la montagne : arrivée, grand hall, trois ailes, salle de contrôle, chambre de la Porte éteinte, tunnel
  vers la zone 5. +x va vers l'est.
Repère de chaque ensemble : z = 0 au sol, y vers la gauche quand on regarde +x (repère de Blender).

    python3 -m odyssee_world.grand_bunker    # depuis tools/worldgen : récrit les volumes dans elements.json
"""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from .placement import Placement

WALL, SLAB = 0.6, 0.5
FOOT = 1.6                     # le dessous des modèles, sous le sol des salles
STEP = 0.25                    # la plus haute marche qu'on monte sans sauter

SITES = {"quai": {"pos": (588.0, 506.0), "floor_m": 164.0, "yaw_deg": 90.0},
         "coeur": {"pos": (1215.0, 520.0), "floor_m": 40.0, "yaw_deg": 0.0}}


@dataclass
class Room:
    name: str
    x: tuple
    y: tuple
    high: float
    z: float = 0.0
    lamps: tuple = ()          # (x, y, z, sorte)


@dataclass
class Throat:
    """Un passage dans les murs entre deux salles : `along` est l'axe qu'on suit."""
    along: str
    x: tuple
    y: tuple
    high: float
    z: float = 0.0


@dataclass
class Part:
    """Un modèle : ses salles, ses passages, et les volumes de ses meubles [(forme, taille, centre)]."""
    site: str
    rooms: list
    throats: list = field(default_factory=list)
    solids: list = field(default_factory=list)
    foot: float = FOOT         # le dessous du modèle, sous le sol des salles


# --- Le quai et l'escalier de la Grande Porte ---------------------------------------------------------

QUAY = Room("quai", (-12.0, 12.0), (-18.0, 18.0), 7.0, lamps=((-2, -11, 6.2, "neon"), (-2, 0, 6.2, "neon"), (-2, 11, 6.2, "alerte"), (7, -5, 6.2, "neon"), (7, 8, 6.2, "neon"), (-8.6, 0, 2.9, "wagon")))
TRACK_X, PIT = (-10.6, -6.6), 1.1          # la fosse des voies
SHAFT_W, SHAFT_H, SHAFT_STEPS, SHAFT_RUN = 8.0, 6.5, 64, 0.5
SHAFT_X = (12.0, 12.0 + SHAFT_STEPS * SHAFT_RUN)
PORCH_X = (SHAFT_X[1], 50.6)               # le palier, au niveau de la Grande Porte
APRONS = [(x, way * 6.0, 6.0, 3.2, 14.35 + 0.35 * k) for k, x in enumerate((26.0, 32.0, 38.0, 44.0, 49.0)) for way in (-1, 1)]   # la neige qui borde la casemate, là où le relief est percé
SHAFT_LAMPS = ((20, 0, 9.0, "neon"), (32, 0, 15.2, "alerte"), (46, 0, 21.5, "neon"))
WAGON = {"size": (3.4, 13.0, 3.5), "door": 3.0, "floor": 0.0}
BENCHES = [(4.0, -14.0), (4.0, -9.5), (4.0, 12.5), (8.6, 14.0)]
QUEUE = [(1.5, y) for y in (-6, -3, 0, 3, 6)]


def wagon_solids(track_x):
    """La caisse creuse du wagon : plancher, toit, cloisons, poste de commande, porte ouverte côté quai (+x)."""
    x, (wide, long, high), door = (track_x[0] + track_x[1]) / 2, WAGON["size"], WAGON["door"]
    side = (long - door) / 2
    return [("cube", (wide, long, 0.9), (x, 0, -0.45)), ("cube", (0.7, 1.3, 1.1), (x - wide / 2 + 0.35, 0, 0.55)), ("cube", (wide, long, 0.25), (x, 0, high - 0.12)),
            ("cube", (0.2, long, high), (x - wide / 2 + 0.1, 0, high / 2)),
            *[("cube", (0.2, side, high), (x + wide / 2 - 0.1, way * (door + side) / 2, high / 2)) for way in (-1, 1)],
            *[("cube", (wide, 0.2, high), (x, way * (long / 2 - 0.1), high / 2)) for way in (-1, 1)]]


def _shaft_solids():
    half, solids = SHAFT_W / 2, []
    for k in range(SHAFT_STEPS):
        top = STEP * (k + 1)
        solids.append(("cube", (SHAFT_RUN, SHAFT_W, 0.6), (SHAFT_X[0] + SHAFT_RUN * (k + 0.5), 0, top - 0.3)))
    for k in range(8):                       # murs et plafond, par tronçons de quatre mètres
        x, low = SHAFT_X[0] + 4 * k + 2, STEP * 8 * k
        solids += [("cube", (4.0, WALL, SHAFT_H + 3), (x, way * (half + WALL / 2), low + SHAFT_H / 2 + 1)) for way in (-1, 1)]
        solids.append(("cube", (4.0, SHAFT_W + 2 * WALL, SLAB), (x, 0, low + 2 + SHAFT_H + SLAB / 2)))
    middle, long, top = sum(PORCH_X) / 2, PORCH_X[1] - PORCH_X[0], SHAFT_STEPS * STEP
    solids += [("cube", (long, SHAFT_W + 2, 0.6), (middle, 0, top - 0.3)), ("cube", (long, SHAFT_W + 2 * WALL, SLAB), (middle, 0, top + SHAFT_H + 0.6 + SLAB / 2))]
    solids += [("cube", (long, WALL, SHAFT_H + 1), (middle, way * (half + WALL / 2), top + SHAFT_H / 2)) for way in (-1, 1)]
    return solids + [("cube", (long, wide, 1.2), (x, y, z - 0.6)) for x, y, long, wide, z in APRONS]


# --- Le cœur de la montagne ---------------------------------------------------------------------------

ARRIVAL = Room("arrivee", (-56.0, -33.0), (-10.0, 10.0), 6.0, lamps=((-45, -5, 5.2, "neon"), (-45, 5, 5.2, "alerte"), (-37, 0, 5.2, "neon"), (-52.6, 0, 2.9, "wagon")))
ARRIVAL_TRACK_X = (-54.6, -50.6)
HALL = Room("hall", (-30.0, 30.0), (-13.0, 13.0), 20.0, lamps=(
    (-20, 0, 13.5, "projecteur"), (0, 0, 13.5, "projecteur"), (20, 0, 13.5, "projecteur"), (-10.6, 11.6, 4.4, "alerte"), (22.4, 11.6, 4.4, "alerte"), (5.8, -11.6, 4.4, "alerte"), (26, 0, 11.0, "neon")))
DECK_Z, DECK_W = 7.0, 3.0
DECKS = [((-12.0, 30.0), (-13.0, -10.0)), ((27.0, 30.0), (-10.0, 10.0)), ((-12.0, 30.0), (10.0, 13.0))]     # passerelles : x, y
DECK_STEPS, DECK_RUN = 28, 0.45
DECK_STAIR = ((-12.0 - DECK_STEPS * DECK_RUN, -12.0), (-12.8, -10.4))                                       # l'escalier longe le mur sud
COLUMNS = [(x, y) for x in (-22.5, -7.5, 7.5, 22.5) for y in (-7.5, 7.5)]
COLUMN = 1.6
CRATES = [(-3.0, 3.4, 2.2, 1.6), (-0.4, 4.4, 1.6, 1.4), (12.0, -2.8, 2.6, 1.9), (14.6, -4.0, 1.5, 1.2), (-17.0, -4.6, 2.0, 1.5), (3.6, -5.8, 1.4, 1.1)]  # x, y, côté, hauteur

BARRACKS = Room("casernes", (-30.0, 0.0), (16.0, 30.0), 4.6, lamps=((-24, 23, 3.9, "neon"), (-15, 23, 3.9, "neon"), (-5, 23, 3.9, "alerte")))
BUNKS = [(x, y) for x in (-27.0, -23.4, -19.8) for y in (18.2, 27.8)] + [(-10.2, 27.8), (-6.6, 27.8), (-3.0, 27.8)]
LOCKERS = [(-10.4 + 0.92 * k, 16.5) for k in range(9)]
TABLES = [(-15.0, 22.0), (-7.0, 21.6)]
POWER = Room("generateurs", (4.0, 32.0), (16.0, 36.0), 9.0, lamps=((11, 22, 7.8, "neon"), (25, 22, 7.8, "alerte"), (18, 33, 5.0, "glace")))
TURBINES = [(9.5, 27.0), (18.0, 27.0), (26.5, 27.0)]          # couchées selon y
TURBINE_R, TURBINE_L = 2.1, 10.0
STASIS = Room("stase", (-20.0, 20.0), (-38.0, -16.0), 8.0, lamps=((-13, -27, 6.6, "stase"), (0, -27, 6.6, "stase"), (13, -27, 6.6, "stase"), (0, -18, 5.5, "alerte")))
STASIS_ROWS = [-20.4, -25.8, -31.2, -36.6]                     # y des rangées de capsules, sur deux étages
STASIS_X = [round(-18.4 + 2.0 * k, 2) for k in range(19) if not 7 <= k <= 11]
CONTROL = Room("controle", (33.0, 47.0), (-9.0, 9.0), 5.0, z=DECK_Z, lamps=((38, -4, 11.0, "alerte"), (38, 5, 11.0, "neon"), (44.5, 0, 9.4, "ecran")))
DESKS = [(44.2, -5.2), (44.2, 0.0), (44.2, 5.2)]
LEVER = (40.0, 0.0)
GATE = Room("porte", (50.0, 84.0), (-18.0, 18.0), 23.0, lamps=((58, -11, 16.0, "projecteur"), (58, 11, 16.0, "projecteur"), (80, 0, 9.0, "gaia"), (68, 0, 17.0, "stase"), (80, 13, 3.5, "gaia"), (81, -13, 3.0, "gaia")))
RING_X, RING_R, RING_Z = 76.0, 8.6, 9.6                        # la Porte éteinte : un anneau debout
DAIS = [((66.0, 82.0), 9.0, 0.25), ((67.0, 82.0), 8.2, 0.5), ((68.0, 82.0), 7.4, 0.75)]                     # x, demi-largeur, hauteur
BALCONY = ((50.0, 53.0), (-18.0, 9.0))                         # devant la salle de contrôle ; on en descend vers le nord
GATE_STEPS = 28
GATE_STAIR = ((50.3, 52.7), (9.0, 9.0 + 0.3 * GATE_STEPS))     # descend vers +y
TUNNEL = Room("tunnel", (87.0, 118.0), (8.0, 14.0), 4.6, lamps=((92, 11, 3.0, "spores"), (103, 11, 2.6, "spores"), (113, 11, 2.6, "gaia")))


# La galerie : du tunnel, un escalier de terre et de racines descend jusqu'au pied de la montagne, en zone 5. +z : le sol du tunnel.
GALLERY_Y, GALLERY_H = TUNNEL.y, 4.2
GALLERY_STEPS, GALLERY_RUN = 90, 0.62
GALLERY_X = (121.0, 121.0 + GALLERY_STEPS * GALLERY_RUN)
MOUTH_X, MOUTH_Z = (GALLERY_X[1], 192.2), -GALLERY_STEPS * STEP
GALLERY_LAMPS = ((127, 11, 1.0, "spores"), (141, 12.6, -5.2, "gaia"), (155, 9.4, -11.0, "spores"), (169, 12.6, -16.6, "gaia"), (182, 9.4, -19.6, "spores"))
DOORSTEPS = [(MOUTH_X[1] + 0.9 * k, MOUTH_X[1] + 0.9 * (k + 1), MOUTH_Z - 0.23 * (k + 1)) for k in range(3)]   # (x0, x1, dessus) : dehors, la pente est plus basse
PLUG_X = 119.5                                                 # là où les racines ferment le passage, tant que la muraille tient


def _gallery_solids():
    middle, wide, solids = sum(GALLERY_Y) / 2, GALLERY_Y[1] - GALLERY_Y[0], []
    for k in range(GALLERY_STEPS):
        solids.append(("cube", (GALLERY_RUN, wide, 0.8), (GALLERY_X[0] + GALLERY_RUN * (k + 0.5), middle, -STEP * (k + 1) - 0.4)))
    spans = [(GALLERY_X[0] + 9 * GALLERY_RUN * k, 9 * GALLERY_RUN, -STEP * 9 * (k + 1), 9 * STEP) for k in range(GALLERY_STEPS // 9)]
    for a, long, low, drop in spans + [(MOUTH_X[0], MOUTH_X[1] - MOUTH_X[0], MOUTH_Z, 0.0)]:
        solids += [("cube", (long, WALL, GALLERY_H + drop + 1), (a + long / 2, edge, low + (GALLERY_H + drop) / 2)) for edge in (GALLERY_Y[0] - WALL / 2, GALLERY_Y[1] + WALL / 2)]
        solids.append(("cube", (long, wide + 2 * WALL, SLAB), (a + long / 2, middle, low + drop + GALLERY_H + SLAB / 2 + 0.5)))
    solids += [("cube", (b - a, wide, 0.8), ((a + b) / 2, middle, top - 0.4)) for a, b, top in DOORSTEPS]
    return solids + [("cube", (MOUTH_X[1] - MOUTH_X[0], wide, 0.8), (sum(MOUTH_X) / 2, middle, MOUTH_Z - 0.4))]


def _deck(x, y, z):
    return ("cube", (x[1] - x[0], y[1] - y[0], 0.2), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z - 0.1))


def _rail(x, y, z):
    """Un garde-corps : une lame mince de 1,1 m."""
    return ("cube", (max(x[1] - x[0], 0.12), max(y[1] - y[0], 0.12), 1.1), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z + 0.55))


def _hall_solids():
    solids = [("cube", (COLUMN, COLUMN, HALL.high), (x, y, HALL.high / 2)) for x, y in COLUMNS]
    solids += [_deck(x, y, DECK_Z) for x, y in DECKS]
    solids += [_rail((-12.0, 27.0), (-10.0, -10.0), DECK_Z), _rail((-12.0, 27.0), (10.0, 10.0), DECK_Z), _rail((27.0, 27.0), (-10.0, 10.0), DECK_Z), _rail((-12.0, -12.0), (10.0, 13.0), DECK_Z)]
    (x0, _x1), (y0, y1) = DECK_STAIR
    solids += [("cube", (DECK_RUN, y1 - y0, 0.3), (x0 + DECK_RUN * (k + 0.5), (y0 + y1) / 2, STEP * (k + 1) - 0.15)) for k in range(DECK_STEPS)]
    solids += [("cube", (side, side, high), (x, y, high / 2)) for x, y, side, high in CRATES]
    return solids + wagon_solids(ARRIVAL_TRACK_X)


def _wing_solids():
    solids = [("cube", (1.0, 2.1, 1.9), (x, y, 0.95)) for x, y in BUNKS]
    solids += [("cube", (0.9, 0.6, 2.0), (x, y, 1.0)) for x, y in LOCKERS] + [("cube", (2.4, 1.0, 0.8), (x, y, 0.4)) for x, y in TABLES]
    solids += [("cube", (2 * TURBINE_R + 0.4, TURBINE_L, 2 * TURBINE_R + 0.6), (x, y, TURBINE_R + 0.3)) for x, y in TURBINES]
    for y in STASIS_ROWS:
        for near, far in ((-19.4, -5.4), (4.6, 18.6)):
            solids.append(("cube", (far - near, 1.5, 5.4), ((near + far) / 2, y, 2.7)))
    return solids


def _control_solids():
    solids = [("cube", (1.2, 4.0, 1.1), (x, y, DECK_Z + 0.55)) for x, y in DESKS] + [("cube", (0.9, 0.9, 1.2), (*LEVER, DECK_Z + 0.6))]
    solids += [_deck(*BALCONY, DECK_Z), _rail((53.0, 53.0), (-18.0, 9.0), DECK_Z)]
    (x0, x1), (y0, _y1) = GATE_STAIR
    solids += [("cube", (x1 - x0, 0.3, 0.3), ((x0 + x1) / 2, y0 + 0.3 * (k + 0.5), DECK_Z - STEP * (k + 1) + 0.1)) for k in range(GATE_STEPS)]
    solids += [("cube", (x[1] - x[0], 2 * half, top), (sum(x) / 2, 0, top / 2)) for x, half, top in DAIS]
    solids += [("cube", (3.0, 3.4, 9.0), (RING_X, way * (RING_R + 0.6), 4.5)) for way in (-1, 1)]
    return solids


WINDOW = Throat("x", (47.0, 50.0), (-6.5, 4.5), 3.0, DECK_Z + 1.2)
PARTS = {
    "grand_bunker_quai": Part("quai", [QUAY], [], _shaft_solids() + wagon_solids(TRACK_X) + [("cube", (0.7, 3.0, 0.9), (x, y, 0.45)) for x, y in BENCHES]),
    "grand_bunker_hall": Part("coeur", [ARRIVAL, HALL], [Throat("x", (-33.0, -30.0), (-3.0, 3.0), 4.6)], _hall_solids()),
    "grand_bunker_ailes": Part("coeur", [BARRACKS, POWER, STASIS], [Throat("y", (-17.0, -13.0), (13.0, 16.0), 3.6), Throat("y", (15.0, 19.0), (13.0, 16.0), 3.6), Throat("y", (-2.5, 2.5), (-16.0, -13.0), 4.0)],
                               _wing_solids()),
    "grand_bunker_porte": Part("coeur", [CONTROL, GATE, TUNNEL], [Throat("x", (30.0, 33.0), (-1.5, 1.5), 3.0, DECK_Z), WINDOW, Throat("x", (47.0, 50.0), (6.0, 8.4), 3.0, DECK_Z), Throat("x", (84.0, 87.0), (8.4, 13.6), 4.2)],
                               _control_solids() + [("cube", (0.3, 11.0, 3.0), (48.5, -1.0, DECK_Z + 2.7))]),
    "grand_bunker_galerie": Part("coeur", [], [Throat("x", (118.0, 121.0), (8.4, 13.6), 4.2)], _gallery_solids(), FOOT - MOUTH_Z),
}


# --- Les murs, percés de leurs passages ---------------------------------------------------------------

def openings(room, side):
    """Les passages percés dans ce côté : [(début, fin, bas, haut)], le long du mur."""
    axis = "x" if side in ("ouest", "est") else "y"
    at = {"ouest": room.x[0], "est": room.x[1], "sud": room.y[0], "nord": room.y[1]}[side]
    found = []
    for throat in (t for part in PARTS.values() for t in part.throats if part.site == site_of(room)):
        ends, span, room_span = (throat.x, throat.y, room.y) if axis == "x" else (throat.y, throat.x, room.x)
        inside = span[0] >= room_span[0] - 0.01 and span[1] <= room_span[1] + 0.01 and room.z - 0.01 <= throat.z < room.z + room.high
        if throat.along == axis and at in ends and inside:
            found.append((*span, throat.z, throat.z + throat.high))
    if room is QUAY and side == "est":
        found.append((-SHAFT_W / 2, SHAFT_W / 2, 0.0, SHAFT_H))
    return sorted(found)


def site_of(room):
    return "quai" if room is QUAY else "coeur"


def spans(room, side):
    """Les pans pleins de ce côté : [(début, fin, bas, haut)]."""
    start, end = room.y if side in ("ouest", "est") else room.x
    low, high = room.z, room.z + room.high
    solid, at = [], start
    for begin, finish, bottom, top in openings(room, side):
        solid.append((at, begin, low, high))
        solid += [(begin, finish, top, high), (begin, finish, low, bottom)]
        at = max(at, finish)
    solid.append((at, end, low, high))
    return [span for span in solid if span[1] - span[0] > 0.01 and span[3] - span[2] > 0.01]


def pit_of(room):
    """La fosse des voies, au bord ouest des deux quais."""
    return {"quai": TRACK_X, "arrivee": ARRIVAL_TRACK_X}.get(room.name)


def _room_solids(room):
    (x0, x1), (y0, y1) = room.x, room.y
    middle, size = ((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0 + 2 * WALL, y1 - y0 + 2 * WALL)
    solids = [("cube", (*size, SLAB), (*middle, room.z + room.high + SLAB / 2 + 0.5))]        # + 0,5 : les volumes descendent d'autant (BURIED_M)
    pit = pit_of(room)
    floor = [(x0 - WALL, x1 + WALL, 0.0)] if pit is None else [(x0 - WALL, pit[0], 0.0), (pit[0], pit[1], -PIT), (pit[1], x1 + WALL, 0.0)]
    solids += [("cube", (b - a, size[1], SLAB), ((a + b) / 2, middle[1], room.z + down - SLAB / 2)) for a, b, down in floor]
    for side in ("ouest", "est", "sud", "nord"):
        for a, b, low, high in spans(room, side):
            across = {"ouest": x0 - WALL / 2, "est": x1 + WALL / 2, "sud": y0 - WALL / 2, "nord": y1 + WALL / 2}[side]
            lift = 0.5 if low > room.z + 0.01 else 0.0
            shape = (WALL, b - a, high - low - lift), (across, (a + b) / 2, (low + lift + high) / 2)
            if side in ("sud", "nord"):
                shape = (b - a, WALL, high - low - lift), ((a + b) / 2, across, (low + lift + high) / 2)
            solids.append(("cube", *shape))
    return solids


def _throat_solids(throat):
    (x0, x1), (y0, y1) = throat.x, throat.y
    middle, size = ((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0, y1 - y0)
    solids = [("cube", (*size, SLAB), (*middle, throat.z - SLAB / 2)), ("cube", (*size, SLAB), (*middle, throat.z + throat.high + SLAB / 2 + 0.5))]
    for way in (-1, 1):
        if throat.along == "x":
            solids.append(("cube", (size[0], WALL, throat.high + 1), (middle[0], middle[1] + way * (size[1] + WALL) / 2, throat.z + throat.high / 2)))
        else:
            solids.append(("cube", (WALL, size[1], throat.high + 1), (middle[0] + way * (size[0] + WALL) / 2, middle[1], throat.z + throat.high / 2)))
    return solids


def solids_of(name):
    part = PARTS[name]
    return [s for room in part.rooms for s in _room_solids(room)] + [s for throat in part.throats for s in _throat_solids(throat)] + part.solids


# --- Ce que lisent les autres outils ------------------------------------------------------------------

def lamps_of(site):
    lamps = [lamp for part in PARTS.values() if part.site == site for room in part.rooms for lamp in room.lamps]
    return lamps + list(SHAFT_LAMPS if site == "quai" else GALLERY_LAMPS)


def rooms_of(site):
    """Les salles d'un ensemble ; l'escalier de la porte et la galerie comptent aussi."""
    stairwells = {"quai": [Room("escalier", (SHAFT_X[0], PORCH_X[1]), (-SHAFT_W / 2, SHAFT_W / 2), 24.0)],
                  "coeur": [Room("galerie", (TUNNEL.x[1], MOUTH_X[1] - 6), GALLERY_Y, GALLERY_H - MOUTH_Z, z=MOUTH_Z)]}
    return stairwells[site] + [room for part in PARTS.values() if part.site == site for room in part.rooms]


def placements():
    """Les cinq modèles à leur place, sous la montagne."""
    return [Placement(name, *SITES[part.site]["pos"], SITES[part.site]["floor_m"], SITES[part.site]["yaw_deg"]) for name, part in PARTS.items()]


def header():
    """Pour le client (grand_bunker_view.gd) : les salles à mettre dans la pénombre et les lampes. Repère local, z vers le haut."""
    return [{"pos": site["pos"], "floor_m": site["floor_m"], "yaw_deg": site["yaw_deg"], "lamps": lamps_of(name),
             "rooms": [{"name": room.name, "x": room.x, "y": room.y, "z": room.z, "high": room.high} for room in rooms_of(name)]}
            for name, site in SITES.items()]


def element(name):
    colliders = [{"shape": shape, "size": [round(v, 3) for v in size], "offset": [round(at[0], 3), round(at[1], 3), round(at[2] + PARTS[name].foot, 3)]}
                 for shape, size, at in solids_of(name)]
    return {"mesh": f"ruines/{name}", "sink_m": round(PARTS[name].foot, 3), "footprint_m": 0, "deep": True, "lod_bias": 8, "collision": True, "cull_m": 100 if PARTS[name].site == "quai" else 170, "scale": [1, 1], "colliders": colliders,
            "parts": [{"shape": "cube", "color": [0.5, 0.5, 0.53], "size": [4, 4, 4], "offset": [0, 0, 2]}]}


def write_elements(path):
    text = path.read_text(encoding="utf-8")
    for name in PARTS:
        line = f'  "{name}": {json.dumps(element(name))},\n'
        text, found = re.subn(rf'  "{name}": .*\n', lambda _m: line, text)
        if not found:
            text = text.replace('  "cave_decontamination":', line + '  "cave_decontamination":', 1)
    json.loads(text)
    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    write_elements(Path(__file__).resolve().parent.parent / "elements.json")
