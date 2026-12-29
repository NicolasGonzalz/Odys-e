"""Collisions du décor : les volumes simplifiés (champ « colliders » de elements.json) de chaque
élément solide posé par le plan (troncs, rochers, murs des maisons…), à l'endroit exact où le
client pose son modèle (godot/scripts/decor_view.gd : au plus bas de son appui, enfoncé de sink_m).
"""
import math

FOOTPRINT_STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))
BURIED_M = 0.5  # les volumes descendent un peu sous le sol : pas de fente sur une pente


def decor_colliders(instances, elements, ground):
    """[(centre (m), taille (m), cap (°), forme)] pour chaque volume. `instances` : élément →
    placements (plan.instances) ; `ground(x, y)` : hauteur du relief en mètres."""
    found = []
    for name, placements in instances.items():
        spec = elements[name]
        if not spec.get("collision"):
            continue
        for placement in placements:
            base = _base_height(placement, spec, ground)
            for collider in spec["colliders"]:
                found.append(_volume(collider, placement, base))
    return found


def decor_loot(instances, elements, ground):
    """[(position (m), cap (°), identifiant)] des meubles à fouiller (champ « loot » de elements.json)."""
    found = []
    for name in sorted(name for name in instances if elements[name].get("loot")):
        for index, placement in enumerate(instances[name], start=1):
            base = _base_height(placement, elements[name], ground)
            for spot in elements[name]["loot"]:
                x, y = _to_world(spot["at"][0], spot["at"][1], placement)
                found.append(((x, y, base + spot["at"][2]), placement.yaw_deg - spot["yaw"],
                              f"{name}_{index:02d}/{spot['what']}"))
    return found


def _to_world(model_x, model_y, placement):
    """Du repère du modèle Blender (y vers l'arrière) au plan (y vers le sud)."""
    yaw = math.radians(placement.yaw_deg)
    x, y = model_x * placement.scale[0], -model_y * placement.scale[1]
    return placement.x + x * math.cos(yaw) - y * math.sin(yaw), placement.y + x * math.sin(yaw) + y * math.cos(yaw)


def _base_height(placement, spec, ground):
    """Pied du modèle : le sol le plus bas sous son appui, moins son enfoncement. Un élément « deep » (le grand
    bunker) est sous la montagne : sa hauteur est celle du plan, pas celle du relief."""
    if spec.get("deep"):
        return placement.z - spec.get("sink_m", 0)
    lowest = ground(placement.x, placement.y)
    reach = spec.get("footprint_m", 0)
    if reach > 0:
        for dx, dy in FOOTPRINT_STEPS:
            lowest = min(lowest, ground(placement.x + dx * reach, placement.y + dy * reach))
    return lowest - spec.get("sink_m", 0)


def _volume(collider, placement, base):
    """Un volume mis à l'échelle de l'instance, tourné de son cap, posé sur `base`."""
    sx, sy, sz = placement.scale
    ox, oy, oz = collider["offset"]
    # Les volumes sont décrits dans le repère du modèle Blender (y vers l'arrière) ; une fois
    # importé, son +y tombe vers le nord de la carte, -y de la simulation (y vers le sud).
    x, y = _to_world(ox, oy, placement)
    oz *= sz
    width, depth, height = collider["size"][0] * sx, collider["size"][1] * sy, collider["size"][2] * sz
    bottom, top = base + oz - height / 2 - BURIED_M, base + oz + height / 2
    return (x, y, (bottom + top) / 2), (width, depth, top - bottom), placement.yaw_deg, collider["shape"]
