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


def _base_height(placement, spec, ground):
    """Pied du modèle : le sol le plus bas sous son appui, moins son enfoncement."""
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
    ox, oy, oz = ox * sx, -oy * sy, oz * sz
    yaw = math.radians(placement.yaw_deg)
    x = placement.x + ox * math.cos(yaw) - oy * math.sin(yaw)
    y = placement.y + ox * math.sin(yaw) + oy * math.cos(yaw)
    width, depth, height = collider["size"][0] * sx, collider["size"][1] * sy, collider["size"][2] * sz
    bottom, top = base + oz - height / 2 - BURIED_M, base + oz + height / 2
    return (x, y, (bottom + top) / 2), (width, depth, top - bottom), placement.yaw_deg, collider["shape"]
