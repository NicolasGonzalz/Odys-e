"""Dispersion naturelle de la végétation et des détails, zone par zone (scatter_rules.json)."""
import math

from .layout import bounds
from .noise import seeded_random, value_noise
from .placement import Placement

PATH_CLEARANCE_M = 1.5    # rien sur les routes et chemins
RIVER_CLEARANCE_M = 2.0   # rien dans la rivière (sauf les roseaux)
PLACE_MARGIN_M = 5.0      # l'emprise des lieux reste dégagée
WATER_MARGIN_M = 0.4      # hauteur minimale par défaut : hors de l'eau
BUSH_CELL_M = 120         # taille des bosquets / clairières
PATCH_EDGE = 0.05         # largeur du bord d'une nappe, en valeur de bruit


def scatter_rule(region_id, rule, layout, terrain, catalog, seed):
    """Une règle : une grille dont chaque case reçoit au plus un élément, décalé au hasard."""
    cell = math.sqrt(10_000 / rule["per_ha"])
    x0, y0, x1, y1 = bounds(layout.region_polygon(region_id))
    element = catalog[rule["element"]]
    near_water = rule.get("near_water_m")
    placements = []

    for ix in range(int((x1 - x0) / cell) + 1):
        for iy in range(int((y1 - y0) / cell) + 1):
            if _far_from_patch(x0 + (ix + 0.5) * cell, y0 + (iy + 0.5) * cell, cell, rule, seed):
                continue
            rng = seeded_random(seed, region_id, rule["element"], ix, iy)
            x = x0 + (ix + rng.random()) * cell
            y = y0 + (iy + rng.random()) * cell
            if near_water is not None and layout.distance_to_water(x, y) > near_water:
                continue
            if rng.random() > _keep_probability(x, y, rule, seed):
                continue
            if not _accepts(x, y, region_id, rule, layout, terrain):
                continue
            placements.append(_place(element, x, y, terrain, rng))
    return placements


def scatter_barrier(barrier, layout, terrain, catalog, seed, element_name="ronce"):
    """Muraille de ronces : plusieurs rangées serrées le long d'une ligne."""
    element = catalog[element_name]
    placements = []
    points = barrier["points"]
    for index, (a, b) in enumerate(zip(points, points[1:])):
        length = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / length, (b[0] - a[0]) / length  # normale au segment
        for step in range(int(length / 4)):
            for row in (-1, 0, 1):
                rng = seeded_random(seed, barrier["id"], index, step, row)
                t = (step + rng.random()) * 4 / length
                offset = row * barrier["width_m"] / 3 + rng.uniform(-2, 2)
                x = a[0] + (b[0] - a[0]) * t + nx * offset
                y = a[1] + (b[1] - a[1]) * t + ny * offset
                placements.append(_place(element, x, y, terrain, rng))
    return placements


def _far_from_patch(x, y, cell, rule, seed):
    """Case sûrement hors des nappes : on évite le tirage, plus lent que le bruit (dont la pente
    ne dépasse pas 2 × 1,5 / BUSH_CELL_M)."""
    if "patch" not in rule:
        return False
    return _grove_noise(x, y, rule, seed) + 1.5 * cell / BUSH_CELL_M < rule["patch"]


def _grove_noise(x, y, rule, seed):
    return value_noise(x, y, BUSH_CELL_M, (seed, rule.get("grove_of", rule["element"])))


def _keep_probability(x, y, rule, seed):
    """Bosquets et clairières : la densité varie lentement d'un endroit à l'autre. Avec « patch » :
    des nappes au bord net."""
    cluster = rule.get("cluster", 0.0)
    noise = _grove_noise(x, y, rule, seed)
    if "patch" in rule:
        return min(1.0, max(0.0, (noise - rule["patch"]) / PATCH_EDGE))
    grove = min(1.0, max(0.0, (noise - 0.3) / 0.4))
    return (1.0 - cluster) + cluster * grove


def _accepts(x, y, region_id, rule, layout, terrain):
    """Le point convient-il ? (zone, altitude, pente, chemins, rivière, lieux)"""
    if layout.region_at(x, y) != region_id:
        return False
    height = terrain.height(x, y)
    if not rule.get("min_height", WATER_MARGIN_M) <= height <= rule.get("max_height", 1e9):
        return False
    if terrain.slope_deg(x, y) > rule.get("max_slope", 30):
        return False
    if layout.near_path(x, y, PATH_CLEARANCE_M):
        return False
    near_water_plant = rule["element"] == "roseaux"
    if not near_water_plant and layout.near_river(x, y, RIVER_CLEARANCE_M):
        return False
    return not layout.inside_place(x, y, PLACE_MARGIN_M)


def _place(element, x, y, terrain, rng):
    low, high = element.scale_range
    size = rng.uniform(low, high)
    return Placement(element.name, x, y, terrain.height(x, y), rng.uniform(0, 360),
                     (size, size, size))

