#!/usr/bin/env python3
"""Décor du client : output/decor.bin (arbres, herbes, rochers, immeubles… dispersés sur la carte).

Seulement de l'affichage : le serveur ne lit pas ce fichier (les ressources récoltables sont placées
par le serveur, les collisions viennent du fichier monde). Même plan que dry_run.py, même graine.

Format (little-endian) :
    "ODEC"  u16 version (1)  u32 taille de l'en-tête  en-tête JSON (UTF-8)
    puis, pour chaque élément de l'en-tête, dans l'ordre :
        u32 nombre d'instances, puis par instance 7 float32 : x, y, z (m), cap (°), échelle x, y, z
L'en-tête : {"lakes": [{"center", "radius_m", "frozen"}...], "tracks": [{"points", "width_m"}...] (voies ferrées,
que le client construit d'un seul tenant en suivant le sol), "elements": [{"name", "mesh", "cull_m", "emissive", "sink_m", "footprint_m", "parts"}...]} (parts : voir elements.json).

Usage (depuis la racine du dépôt, après generate_terrain.py) :
    python3 tools/worldgen/export_decor.py
"""
import json
import struct
from pathlib import Path

from dry_run import build

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "output" / "decor.bin"
VERSION = 1
# Éléments nommés du plan qu'on dessine aussi (les « batiment » sont l'emprise entière d'un lieu,
# les marqueurs de boss et d'artefacts servaient de repères dans l'éditeur).
SHOWN_LABELED = {"maison", "cocon", "arbre_geant"}


def header(plan, catalog):
    """Les éléments présents sur la carte et de quoi les dessiner."""
    raw = json.loads((HERE / "elements.json").read_text(encoding="utf-8"))
    elements = []
    for name in sorted(plan.instances):
        spec = raw[name]
        elements.append({"name": name, "mesh": spec.get("mesh", ""), "cull_m": spec.get("cull_m", 0),
                         "emissive": spec.get("emissive", 0), "sink_m": spec.get("sink_m", 0),
                         "footprint_m": spec.get("footprint_m", 0),
                         "parts": spec.get("parts", [])})
    layout = json.loads((HERE / "world_layout.json").read_text(encoding="utf-8"))
    return {"elements": elements, "lakes": lakes(layout), "tracks": tracks(layout)}


def tracks(layout):
    """Les voies ferrées : le tracé brut, le client l'arrondit et le pose sur le relief."""
    return [{"points": path["points"], "width_m": path["width_m"]}
            for path in layout["paths"] if path["kind"] == "rails"]


def lakes(layout):
    """Lacs et étangs (le client y pose la glace des lacs gelés ; l'eau est un plan à 0 m)."""
    return [{"center": lake["center"], "radius_m": lake["radius_m"], "frozen": lake.get("frozen", False)}
            for lake in layout["water"]["lakes"]]


def instances(items):
    """Les instances d'un élément, en float32."""
    packed = [struct.pack("<I", len(items))]
    for p in items:
        packed.append(struct.pack("<7f", p.x, p.y, p.z, p.yaw_deg, *p.scale))
    return b"".join(packed)


def add_labeled(plan):
    """Ajoute aux instances les maisons des villages, les cocons et l'Arbre-Cœur."""
    for actor in plan.labeled:
        if actor.placement.element in SHOWN_LABELED:
            plan.add(actor.placement)


def main():
    _layout, _terrain, catalog, plan = build()
    add_labeled(plan)
    head = header(plan, catalog)
    text = json.dumps(head, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    body = b"".join(instances(plan.instances[e["name"]]) for e in head["elements"])
    OUTPUT.write_bytes(b"ODEC" + struct.pack("<HI", VERSION, len(text)) + text + body)
    print(f"Décor : {len(head['elements'])} éléments, {sum(len(v) for v in plan.instances.values())} instances ; "
          f"{OUTPUT.stat().st_size / 1e6:.1f} Mo dans {OUTPUT}")


if __name__ == "__main__":
    main()
