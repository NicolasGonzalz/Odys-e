"""Ce que la trame principale pose dans le monde (docs/ZONES.md) : les mécanismes qu'on actionne, les passages qu'elle ferme, et
les machines qui vont avec. Les noms sont ceux de shared/src/quest (Mechanism.cpp, Barriers.cpp)."""
import json
import math
from pathlib import Path

from . import blockout, blockout_plan
from . import grand_bunker as bunker
from .noise import seeded_random
from .placement import Placement

META = Path(__file__).resolve().parent.parent / "output" / "terrain_meta.json"
GENERATOR = (-7.3, 0.0)                     # au fond de la salle des capsules (repère de l'Abri)
SOCKET = (598.6, 567.6)                     # à droite de la Grande Porte
GATE_LINE = ((584.0, 563.5), (592.0, 563.5))
DISC_LOW = 1.34                             # le bas du disque, dans le repère du modèle de la porte
KEYPAD_AHEAD_M = 0.6                        # devant la porte blindée d'un bunker à code
WALL_STEP_M = 50.0
PAN_GROW, PAN_M = 1.7, 16.0                 # agrandi, un pan fait 19 m et 2 m de racines de chaque côté : ils se croisent

# Dans le bunker : (x, y, z) du plan, puis l'angle vers lequel on regarde (degrés, sens du plan : y vers la gauche).
CABINETS = {"bunker_casernes": ((-29.75, 23.0, 0.0), 0), "bunker_generateurs": ((22.6, 35.75, 0.0), -90), "bunker_stase": ((0.0, -37.75, 0.0), 90)}


def mechanisms(layout, ground):
    """[(position, cap, nom)] ; `ground(x, y)` donne la hauteur du sol."""
    found = [(*_generator(layout), "abri_disjoncteur"), ((*SOCKET, ground(*SOCKET)), 90.0, "grande_porte_socle")]
    found += [(*_in_bunker("coeur", spot, turn), name) for name, (spot, turn) in CABINETS.items()]
    found.append((*_in_bunker("coeur", (*bunker.LEVER, bunker.DECK_Z), 180), "bunker_levier"))
    found.append((*_in_bunker("quai", (sum(bunker.TRACK_X) / 2, 0, 0)), "wagon_quai"))
    found.append((*_in_bunker("coeur", (sum(bunker.ARRIVAL_TRACK_X) / 2, 0, 0)), "wagon_coeur"))
    return found + [(*_at_vault_door(layout, cave, KEYPAD_AHEAD_M, 0.0), cave["id"]) for cave in _vaults(layout)]


def barriers(layout, ground):
    """[(position, cap, nom)] : deux marqueurs par porte, une suite pour la muraille."""
    found = [((*end, ground(*end)), 0.0, "grande_porte") for end in GATE_LINE]
    found += [(*_in_bunker("coeur", (31.5, y, bunker.DECK_Z)), "porte_controle") for y in (-1.5, 1.5)]
    found += [(*_in_bunker("coeur", (bunker.PLUG_X, y, 0.0)), "racines_tunnel") for y in (8.4, 13.6)]
    found += [((x, y, ground(x, y)), 0.0, "muraille") for x, y in wall_line(layout)]
    return found + [(*_at_vault_door(layout, cave, 0.0, side), cave["id"]) for cave in _vaults(layout) for side in (-1, 1)]


def wall_line(layout):
    """La muraille de la zone 5, un point tous les WALL_STEP_M au plus : elle suit ainsi le relief."""
    points = next(b["points"] for b in layout.data["barriers"] if b["id"] == "muraille_ronces")
    line = [tuple(points[0])]
    for a, b in zip(points, points[1:]):
        count = math.ceil(math.dist(a, b) / WALL_STEP_M)
        line += [(a[0] + (b[0] - a[0]) * k / count, a[1] + (b[1] - a[1]) * k / count) for k in range(1, count + 1)]
    return line


def props(layout, terrain, plan):
    """Ce que le client anime (godot/scripts/quest/quest_props.gd) : {nom: [x, y, z, cap]} et l'échelle de la Grande Porte."""
    gate = plan.instances["grande_porte"][0]
    scale = gate.scale[2]
    spots = {"disque": ((gate.x, gate.y, gate.z + (DISC_LOW - 1.0) * scale), gate.yaw_deg), "socle": ((*SOCKET, terrain.height(*SOCKET)), 90.0),
             "porte": _in_bunker("coeur", (31.5, 0.0, bunker.DECK_Z)), "levier": _in_bunker("coeur", (*bunker.LEVER, bunker.DECK_Z + 0.9)),
             "racines": _in_bunker("coeur", (bunker.PLUG_X, sum(bunker.GALLERY_Y) / 2, -0.35)), "groupe": _generator(layout)}
    spots |= {name: _in_bunker(site, (sum(track) / 2, 0, 0)) for name, site, track in (("wagon_quai", "quai", bunker.TRACK_X), ("wagon_coeur", "coeur", bunker.ARRIVAL_TRACK_X))}
    spots |= {name: _in_bunker("coeur", spot, turn) for name, (spot, turn) in CABINETS.items()}
    return {"scale": scale, "spots": {name: [*at, yaw] for name, (at, yaw) in spots.items()}}


def wall(layout, terrain, seed):
    """Les pans de racines, bout à bout le long de la ligne ; un sur deux montre son autre face."""
    found = []
    line = wall_line(layout)
    for index, (a, b) in enumerate(zip(line, line[1:])):
        count = math.ceil(math.dist(a, b) / PAN_M)
        along = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for k in range(count):
            rng = seeded_random(seed, "muraille", index, k)
            t, tall = (k + 0.5) / count, rng.uniform(0.9, 1.25)
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            yaw = (along + 90 + 180 * rng.randrange(2) + rng.uniform(-5, 5)) % 360
            found.append(Placement("muraille_racines", x, y, terrain.height(x, y), yaw, (PAN_GROW, PAN_GROW, PAN_GROW * tall)))
    return found


def placements(layout, terrain):
    """Les machines elles-mêmes ; leurs parties mobiles sont au client (godot/scripts/quest/quest_props.gd)."""
    (x, y, z), yaw = _generator(layout)
    found = [Placement("groupe_secours", x, y, z, yaw), Placement("socle_cle", *SOCKET, terrain.height(*SOCKET), 90.0)]
    for spot, turn in CABINETS.values():
        at, yaw = _in_bunker("coeur", spot, turn)
        found.append(Placement("armoire_electrique", *at, yaw))
    return found


def _vaults(layout):
    """Les bunkers à code : une grotte de récompense sur deux."""
    return [cave for cave in layout.data["caves"] if cave.get("bunker")]


def _at_vault_door(layout, cave, ahead, side):
    """Position et cap : à `ahead` mètres devant la porte blindée d'un bunker, `side` = -1 ou 1 pour ses deux bords."""
    shapes = layout.data["cave_shapes"]
    tunnel = shapes[cave["type"]]["tunnel"]
    floor = json.loads(META.read_text(encoding="utf-8"))["cave_floors_m"][cave["id"]]
    spot = (-tunnel[0] - shapes["wall_m"] / 2 + ahead, side * tunnel[1] / 2, 0.05)
    return blockout.place(spot, (*cave["pos"], floor), cave["yaw_deg"]), cave["yaw_deg"] % 360


def _generator(layout):
    place = next(p for p in layout.places if p["id"] == blockout_plan.SPAWN_PLACE)
    floor = json.loads(META.read_text(encoding="utf-8"))["stasis_floor_m"]
    return blockout.place((*GENERATOR, blockout.FLOOR), (*place["pos"], floor), place["yaw_deg"]), place["yaw_deg"] % 360


def _in_bunker(site, spot, turn=0.0):
    """Du plan (y vers la gauche) au monde (y vers le sud) : position et cap."""
    place = bunker.SITES[site]
    return blockout.place((spot[0], -spot[1], spot[2]), (*place["pos"], place["floor_m"]), place["yaw_deg"]), (place["yaw_deg"] - turn) % 360
