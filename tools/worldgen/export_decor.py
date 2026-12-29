#!/usr/bin/env python3
"""Décor du client : output/decor.bin (arbres, herbes, rochers, immeubles… dispersés sur la carte).

Seulement de l'affichage : le serveur ne lit pas ce fichier (les ressources récoltables sont placées
par le serveur, les collisions viennent du fichier monde). Même plan que dry_run.py, même graine.

Format (little-endian) :
    "ODEC"  u16 version (1)  u32 taille de l'en-tête  en-tête JSON (UTF-8)
    puis, pour chaque élément de l'en-tête, dans l'ordre :
        u32 nombre d'instances, puis par instance 7 float32 : x, y, z (m), cap (°), échelle x, y, z
L'en-tête : {"lakes": [{"center", "radius_m", "frozen"}...], "tracks": [{"points", "width_m"}...] (voies ferrées,
que le client construit d'un seul tenant en suivant le sol), "caves": [{"id", "pos", "floor_m", "yaw_deg",
"tunnel", "chamber", "wall_m", "bunker"}...] (habillage des grottes et des bunkers), "lights": [{"pos", "color", "radius_m"}...] et "stasis": {"pos", "floor_m", "yaw_deg", "floor", "room",
"corridor", "capsules"} (centre de stase), "metros": [{"pos", "floor_m"}...] (stations inondées : quai), "zones": [{"id", "name", "polygon"}...], "cellars" (caves), "storms" (blizzards), "floods" (eau des rues et des marais, voir odyssee_world/flood.py), "clouds": [[x, y, rayon]...] (nuages chimiques), "bunkers" (grand bunker : salles et lampes, voir odyssee_world/grand_bunker.py), "story" (ce que la trame anime, voir odyssee_world/story_spots.py), "elements": [{"name", "mesh", "variants", "cull_m", "emissive", "sink_m", "footprint_m", "lod_bias", "collision", "parts"}...]} (parts : voir elements.json).

Usage (depuis la racine du dépôt, après generate_terrain.py) :
    python3 tools/worldgen/export_decor.py
"""
import json
import struct
from pathlib import Path

from dry_run import build
from odyssee_world import blockout, blockout_plan, grand_bunker, story_spots
from odyssee_world.flood import floods
from odyssee_world.toxic import toxic_clouds
from odyssee_world.square import squares

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "output" / "decor.bin"
VERSION = 1
STORM_M = 52  # un peu plus que l'arène (48 m, server/src/boss/)
# Éléments nommés du plan qu'on dessine aussi (les « batiment » sont l'emprise entière d'un lieu,
# les marqueurs de boss et d'artefacts servaient de repères dans l'éditeur).
SHOWN_LABELED = {"barrage_fissure", "station_dispersion", "maison", "cocon", "arbre_geant", "station_service", "ferme", "puits", "charrette",
                 "maison_effondree", "pont_effondre", "metro", "entree_bunker", "cave_decontamination"}


def header(plan, layout_obj, terrain):
    """Les éléments présents sur la carte et de quoi les dessiner."""
    raw = json.loads((HERE / "elements.json").read_text(encoding="utf-8"))
    elements = []
    for name in sorted(plan.instances):
        spec = raw[name]
        elements.append({"name": name, "mesh": spec.get("mesh", ""), "variants": spec.get("variants", []), "cull_m": spec.get("cull_m", 0),
                         "emissive": spec.get("emissive", 0), "sink_m": spec.get("sink_m", 0),
                         "footprint_m": spec.get("footprint_m", 0), "lod_bias": spec.get("lod_bias", 1), "collision": spec.get("collision", False),
                         "parts": spec.get("parts", [])})
    layout = json.loads((HERE / "world_layout.json").read_text(encoding="utf-8"))
    return {"elements": elements, "lakes": lakes(layout), "tracks": tracks(layout),
            "caves": caves(layout, terrain), "lights": stasis_lights(layout_obj, terrain),
            "stasis": stasis(layout_obj, terrain), "metros": metros(layout_obj, terrain), "zones": zones(layout), "names": place_names(layout),
            "cellars": cellars(layout_obj, terrain), "storms": storms(layout),
            "floods": floods(layout_obj, terrain), "clouds": toxic_clouds(layout_obj), "bunkers": grand_bunker.header(),
            "story": story_spots.props(layout_obj, terrain, plan)}


def zones(layout):
    """Les cinq zones, dans l'ordre : le client y accorde la lumière, la brume et le titre affiché."""
    return [{"id": zone_id, "name": zone["name"], "polygon": zone["polygon"]}
            for zone_id, zone in layout["zones"].items()]


def place_names(layout):
    """Le nom affiché de chaque lieu (le fichier monde ne garde que son identifiant)."""
    return {place["id"]: place["name"].split(" (")[0] for place in layout["places"]}


def metros(layout, terrain):
    """Les stations inondées : centre, hauteur du quai (le client y met l'eau et la lumière)."""
    return [{"pos": place["pos"], "floor_m": terrain.height(*place["pos"]) - place["street_m"]}
            for place in squares(layout)]


def cellars(layout, terrain):
    """Les caves : centre, hauteur du sol, cap (le client y met la pénombre, les lampes et les vapeurs)."""
    return [{"pos": place["pos"], "floor_m": terrain.height(*place["pos"]) - place["street_m"], "yaw_deg": place["yaw_deg"]}
            for place in layout.places if place["kind"] == "cave"]


def storms(layout):
    """Le mur de blizzard autour de l'arène de la Sentinelle : centre et rayon."""
    return [{"pos": boss["pos"], "radius_m": STORM_M} for boss in layout["bosses"] if boss["id"] == "sentinelle_portes"]


def stasis(layout, terrain):
    """Le centre de stase, pour que le client l'habille (capsules, plafonniers, tuyaux) : repère
    du lieu (comme les grottes), dimensions de la salle et du couloir, places des capsules."""
    group = _stasis_group(layout, terrain)
    return {"pos": list(group.origin[:2]), "floor_m": group.origin[2], "yaw_deg": group.yaw,
            "floor": blockout.FLOOR, "room": [blockout.ROOM_X, blockout.ROOM_Y, blockout.ROOM_H],
            "corridor": [blockout.CORRIDOR_L, blockout.CORRIDOR_W, blockout.CORRIDOR_H],
            "capsules": [list(box.center[:2]) for box in blockout.capsules()]}


def _stasis_group(layout, terrain):
    meta = json.loads((HERE / "output" / "terrain_meta.json").read_text(encoding="utf-8"))
    return blockout_plan.blockout_plan(layout, terrain, meta).groups[0]


def stasis_lights(layout, terrain):
    """Les lumières du centre de stase (salle des capsules, couloir, sortie), en mètres monde."""
    stasis = _stasis_group(layout, terrain)
    return [{"pos": list(blockout.place(light.center, stasis.origin, stasis.yaw)),
             "color": list(light.color), "radius_m": light.radius_m}
            for light in stasis.lights]


def caves(layout, terrain):
    """Les grottes, pour que le client habille leurs volumes de collision (parois de roche,
    voûte de pierre à l'entrée, lumières) : position de l'entrée, sol, cap, dimensions."""
    meta = json.loads((HERE / "output" / "terrain_meta.json").read_text(encoding="utf-8"))
    shapes = layout["cave_shapes"]
    return [{"id": cave["id"], "pos": cave["pos"], "floor_m": meta["cave_floors_m"][cave["id"]],
             "yaw_deg": cave["yaw_deg"], "tunnel": shapes[cave["type"]]["tunnel"],
             "chamber": shapes[cave["type"]]["chamber"], "wall_m": shapes["wall_m"],
             "bunker": cave.get("bunker", False), "corner_m": shapes[cave["type"]].get("corner_m", 0),
             "pillars": shapes[cave["type"]].get("pillars", []), "ice": cave["type"] == "mine",
             "steps": blockout.entrance_steps(blockout_plan.relief_around(terrain, cave, meta["cave_floors_m"][cave["id"]]))}
            for cave in layout.get("caves", [])]


def tracks(layout):
    """Les voies ferrées : le tracé brut, le client l'arrondit et le pose sur le relief."""
    return [{"points": path["points"], "width_m": path["width_m"]}
            for path in layout["paths"] if path["kind"] == "rails"]


def lakes(layout):
    """Lacs et étangs (le client y pose la glace des lacs gelés ; l'eau est un plan à 0 m)."""
    return [{"center": lake["center"], "radius_m": lake["radius_m"], "frozen": lake.get("frozen", False),
             "ice_radius_m": lake.get("ice_radius_m", 0), "ice_top_m": lake.get("ice_top_m", 0)}
            for lake in layout["water"]["lakes"]]


def instances(items):
    """Les instances d'un élément, en float32."""
    packed = [struct.pack("<I", len(items))]
    for p in items:
        packed.append(struct.pack("<7f", p.x, p.y, p.z, p.yaw_deg, *p.scale))
    return b"".join(packed)


def add_labeled(plan):
    """Ajoute aux instances les maisons des villages (et leur puits, leur charrette), la
    station-service, le pont, les cocons et l'Arbre-Cœur."""
    for actor in plan.labeled:
        if actor.placement.element in SHOWN_LABELED:
            plan.add(actor.placement)


def main():
    layout, terrain, _catalog, plan = build()
    add_labeled(plan)
    head = header(plan, layout, terrain)
    text = json.dumps(head, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    body = b"".join(instances(plan.instances[e["name"]]) for e in head["elements"])
    OUTPUT.write_bytes(b"ODEC" + struct.pack("<HI", VERSION, len(text)) + text + body)
    print(f"Décor : {len(head['elements'])} éléments, {sum(len(v) for v in plan.instances.values())} instances ; "
          f"{OUTPUT.stat().st_size / 1e6:.1f} Mo dans {OUTPUT}")


if __name__ == "__main__":
    main()
