#!/usr/bin/env python3
"""Fichier monde du serveur : output/odyssee.world (format : docs/WORLD_FORMAT.md, version 1).

Tout ce que la simulation doit savoir de la carte, sans moteur : le relief (output/heightmap.png),
les cases percées (entrées de grotte et du centre de stase), les blocs de collision du blockout et les points d'intérêt (apparition, lieux, grottes).

Blocs et trous viennent de odyssee_world/blockout_plan.py : le serveur et le client
voient exactement les mêmes murs.

Lancer après generate_terrain.py (depuis la racine du dépôt) :
    python3 tools/worldgen/export_world.py
"""
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "output"

from dry_run import build  # noqa: E402
from export_decor import add_labeled  # noqa: E402
from odyssee_world import blockout, blockout_plan, story_spots  # noqa: E402
from odyssee_world.climate import climate_section  # noqa: E402
from odyssee_world.decor_colliders import decor_colliders, decor_loot  # noqa: E402
from odyssee_world.fauna import territories  # noqa: E402
from odyssee_world.layout import Layout  # noqa: E402
from odyssee_world.terrain import Terrain  # noqa: E402

VERSION = 1
UNITS_PER_METER = 256
CHUNK_QUADS = 64
KIND_SPAWN, KIND_PLACE, KIND_CAVE, KIND_LOOT, KIND_BOSS, KIND_HERD, KIND_MECHANISM, KIND_BARRIER = range(8)
SHAPES = {"cube": 0, "cylinder": 1}
ICE_DEEP_M = 4.5  # sous le fond du lac : personne ne passe sous la glace


# --- Unités de la simulation (comme net::quantizePosition et net::quantizeYaw) ----------------

def units(meters):
    return int(round(meters * UNITS_PER_METER))


def yaw_units(degrees):
    turns = math.fmod(degrees, 360.0) / 360.0
    return int(round((turns + 1.0 if turns < 0 else turns) * 65536)) & 0xFFFF


# --- Sections ----------------------------------------------------------------------------------

def terrain_section(heights):
    """Relief par blocs de CHUNK_QUADS cases, chaque bloc avec ses points de bord ; au-delà de la
    carte, les blocs du bord répètent la dernière rangée de points."""
    rows, cols = heights.shape
    quads_x, quads_y = cols - 1, rows - 1
    chunks_x, chunks_y = -(-quads_x // CHUNK_QUADS), -(-quads_y // CHUNK_QUADS)
    padded = np.pad(heights, ((0, chunks_y * CHUNK_QUADS + 1 - rows),
                              (0, chunks_x * CHUNK_QUADS + 1 - cols)), mode="edge")
    side = CHUNK_QUADS + 1
    chunks = [padded[y:y + side, x:x + side]
              for y in range(0, chunks_y * CHUNK_QUADS, CHUNK_QUADS)
              for x in range(0, chunks_x * CHUNK_QUADS, CHUNK_QUADS)]
    header = struct.pack("<IIIHHII", quads_x, quads_y, UNITS_PER_METER, CHUNK_QUADS, 0,
                         chunks_x, chunks_y)
    return header + b"".join(chunk.astype("<u2").tobytes() for chunk in chunks)


def hole_quads(holes, shape):
    """Cases percées : une case l'est dès qu'un de ses 4 points est dans un rectangle (un
    triangle qui touche un point masqué disparaît)."""
    rows, cols = shape
    hidden = np.zeros(shape, dtype=bool)
    for hole in holes:
        _hide_points(hidden, hole)
    quads = hidden[:-1, :-1] | hidden[:-1, 1:] | hidden[1:, :-1] | hidden[1:, 1:]
    quad_rows, quad_cols = np.nonzero(quads)  # déjà dans l'ordre ligne par ligne
    return list(zip(quad_cols.tolist(), quad_rows.tolist()))


def _hide_points(hidden, hole):
    reach = math.hypot(hole.length, hole.width) / 2 + 1
    (cx, cy), yaw = hole.center, math.radians(hole.yaw)
    x0, x1 = max(0, int(cx - reach)), min(hidden.shape[1], int(cx + reach) + 2)
    y0, y1 = max(0, int(cy - reach)), min(hidden.shape[0], int(cy + reach) + 2)
    ys, xs = np.mgrid[y0:y1, x0:x1]
    dx, dy = xs - cx, ys - cy
    along = dx * math.cos(yaw) + dy * math.sin(yaw)
    across = -dx * math.sin(yaw) + dy * math.cos(yaw)
    inside = (np.abs(along) <= hole.length / 2) & (np.abs(across) <= hole.width / 2)
    hidden[y0:y1, x0:x1] |= inside


def holes_section(quads):
    return struct.pack("<I", len(quads)) + b"".join(struct.pack("<II", c, r) for c, r in quads)


def collision_boxes(plan):
    """(centre, demi-tailles, cap, forme, habillé par le décor ?) en unités de la simulation, pour chaque bloc solide."""
    boxes = []
    for group in plan.groups:
        for box in group.boxes:
            if not box.collision:
                continue
            center, yaw = blockout_plan.world_box(group, box)
            half = [max(1, units(size / 2)) for size in box.size]
            boxes.append(([units(v) for v in center], half, yaw_units(yaw), SHAPES[box.shape], int(box.dressed)))
    return boxes


def decor_plan():
    """Le décor (même plan et même graine que decor.bin) et le catalogue de ses éléments."""
    _layout, _terrain, _catalog, plan = build()
    add_labeled(plan)
    return plan.instances, json.loads((HERE / "elements.json").read_text(encoding="utf-8"))


def decor_boxes(instances, elements, ground):
    """Les volumes du décor solide, marqués « décor »."""
    return [([units(v) for v in center], [max(1, units(v / 2)) for v in size], yaw_units(yaw), SHAPES[shape], 1)
            for center, size, yaw, shape in decor_colliders(instances, elements, ground)]


def ice_boxes(lakes):
    """La glace des lacs gelés : un disque plein, du fond à la surface, sur lequel on marche."""
    return [([units(lake["center"][0]), units(lake["center"][1]), units((lake["ice_top_m"] - ICE_DEEP_M) / 2)],
             [units(lake["ice_radius_m"]), units(lake["ice_radius_m"]), units((lake["ice_top_m"] + ICE_DEEP_M) / 2)],
             0, SHAPES["cylinder"], 1) for lake in lakes if lake.get("frozen")]


def boxes_section(boxes):
    records = [struct.pack("<iiiIIIHBB", *center, *half, yaw, shape, decor)
               for center, half, yaw, shape, decor in boxes]
    return struct.pack("<I", len(boxes)) + b"".join(records)


def markers(layout, plan, meta, terrain):
    """Apparition, lieux (au niveau du sol), entrées de grotte (au niveau de leur sol) et loot des
    grottes (le serveur y pose caisses et filons, voir server/src/resources/CaveLoot.hpp)."""
    found = [(KIND_SPAWN, plan.spawn, plan.spawn_yaw, blockout_plan.SPAWN_PLACE)]
    for place in layout.places:
        x, y = place["pos"]
        stasis = place["id"] == blockout_plan.SPAWN_PLACE
        floor = meta["stasis_floor_m"] if stasis else terrain(x, y)
        found.append((KIND_PLACE, (x, y, floor), place.get("yaw_deg", 0.0), place["id"]))
    for cave in layout.data.get("caves", []):
        floor = meta["cave_floors_m"][cave["id"]]
        found.append((KIND_CAVE, (*cave["pos"], floor), cave["yaw_deg"], cave["id"]))
        found += cave_loot(cave, floor, layout.data["cave_shapes"])
    found += [(KIND_MECHANISM, *spot) for spot in story_spots.mechanisms(layout, terrain)]
    found += [(KIND_BARRIER, *spot) for spot in story_spots.barriers(layout, terrain)]
    return found + boss_lairs(layout, terrain, meta)


def boss_lairs(layout, terrain, meta):
    """Là où dort chaque boss (le serveur l'y fait apparaître, voir server/src/boss/)."""
    return [(KIND_BOSS, _lair(boss, layout, terrain, meta), boss.get("yaw_deg", 0.0), boss["id"])
            for boss in layout.data["bosses"]]


def _lair(boss, layout, terrain, meta):
    """Au sol, sous terre (« below_m » sous le relief), ou au milieu de la salle d'une grotte (« in_cave »)."""
    if "in_cave" not in boss:
        return (*boss["pos"], terrain(*boss["pos"]) - boss.get("below_m", 0.0))
    cave = next(c for c in layout.data["caves"] if c["id"] == boss["in_cave"])
    shape = layout.data["cave_shapes"][cave["type"]]
    middle = (-shape["tunnel"][0] - shape["chamber"][0] / 2, 0, 0.05)
    return blockout.place(middle, (*cave["pos"], meta["cave_floors_m"][cave["id"]]), cave["yaw_deg"])


def herds(layout, terrain):
    """Les territoires des animaux, nommés d'après l'espèce (le serveur les peuple, voir server/src/fauna/)."""
    rules = json.loads((HERE / "fauna.json").read_text(encoding="utf-8"))
    return [(KIND_HERD, spot, 0.0, species) for species, spot in territories(layout, rules, terrain)]


def cave_loot(cave, floor, shapes):
    """Au fond de la salle, une caisse (au point de loot du blockout) ; contre chaque paroi
    latérale, au milieu de la salle, un filon (grotte) ou une caisse de matériel (bunker, derrière
    sa porte à code). Positions locales : x le long de l'entrée, vers le dehors ; le sol de la
    salle affleure à +5 cm."""
    tunnel, chamber = shapes[cave["type"]]["tunnel"], shapes[cave["type"]]["chamber"]
    back = -tunnel[0] - chamber[0] + 2.5
    middle = -tunnel[0] - chamber[0] / 2
    side = chamber[1] / 2 - 0.6
    if cave.get("bunker"):
        spots = [("caisse_tech_1", (back, 0, 0.05), 0), ("caisse_vivres", (middle, -side, 0.05), 90),
                 ("caisse_tech_2", (middle, side, 0.05), -90)]
    else:
        spots = [("caisse_vivres", (back, 0, 0.05), 0), ("filon_1", (middle, -side, 0.05), 90),
                 ("filon_2", (middle, side, 0.05), -90)]
    origin = (*cave["pos"], floor)
    return [(KIND_LOOT, blockout.place(local, origin, cave["yaw_deg"]), cave["yaw_deg"] + turn,
             f"{cave['id']}/{what}") for what, local, turn in spots]


def markers_section(found):
    records = []
    for kind, position, yaw, identifier in found:
        name = identifier.encode("utf-8")
        records.append(struct.pack("<BiiiH", kind, *(units(v) for v in position), yaw_units(yaw))
                       + struct.pack("<H", len(name)) + name)
    return struct.pack("<I", len(found)) + b"".join(records)


# --- Fichier ------------------------------------------------------------------------------------

def world_file(sections):
    """En-tête, répertoire (étiquette, position, taille), puis les sections bout à bout."""
    header = b"ODYW" + struct.pack("<HH", VERSION, len(sections))
    offset = len(header) + 20 * len(sections)
    directory = b""
    for tag, payload in sections:
        directory += tag + struct.pack("<QQ", offset, len(payload))
        offset += len(payload)
    return header + directory + b"".join(payload for _, payload in sections)


def exact_ground(raw):
    """Hauteur du relief au point de grille le plus proche, bornée au bord du monde (l'appui d'un gros
    rocher peut déborder)."""
    last_row, last_col = raw.shape[0] - 1, raw.shape[1] - 1

    def ground(x, y):
        row, col = min(last_row, max(0, int(round(y)))), min(last_col, max(0, int(round(x))))
        return (float(raw[row, col]) - 32768) / 64

    return ground


def main():
    layout = Layout.load(HERE / "world_layout.json")
    meta = json.loads((OUTPUT / "terrain_meta.json").read_text(encoding="utf-8"))
    plan = blockout_plan.blockout_plan(layout, Terrain(OUTPUT), meta)
    raw = np.asarray(Image.open(OUTPUT / meta["heightmap"]["file"])).astype(np.uint16)
    exact = exact_ground(raw)

    quads = hole_quads(plan.holes, raw.shape)
    instances, elements = decor_plan()
    boxes = collision_boxes(plan) + decor_boxes(instances, elements, exact) + ice_boxes(layout.data["water"]["lakes"])
    found = markers(layout, plan, meta, exact)
    found += [(KIND_LOOT, *spot) for spot in decor_loot(instances, elements, exact)]
    found += herds(layout, exact)
    data = world_file([(b"TERR", terrain_section(raw)), (b"HOLE", holes_section(quads)),
                       (b"BOXS", boxes_section(boxes)), (b"MARK", markers_section(found)),
                       (b"CLIM", climate_section(layout, exact))])
    (OUTPUT / "odyssee.world").write_bytes(data)
    print(f"Fichier monde : {raw.shape[1] - 1} x {raw.shape[0] - 1} cases, {len(quads)} cases "
          f"percées, {len(boxes)} blocs, {len(found)} marqueurs ; "
          f"{len(data) / 1e6:.1f} Mo dans {OUTPUT / 'odyssee.world'}")


if __name__ == "__main__":
    main()
