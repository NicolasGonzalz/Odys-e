"""Les territoires des animaux : un point par troupeau, tiré dans sa zone (tools/worldgen/fauna.json)."""
import math
import random

from .layout import bounds, point_in_polygon

TRIES = 400
SHORE_M = 12        # loin de l'eau
LEAST_GROUND_M = 0.8  # au-dessus du niveau de l'eau
STEEPEST = 0.45     # dénivelé par mètre, mesuré sur 6 m
APART_M = 55        # entre deux territoires
WALLS_M = 6         # marge autour d'un lieu bâti (sauf en ville)


FREED = "libere/"   # comme FaunaField::kCagedPrefix


def territories(layout, rules, ground):
    """[(espèce, (x, y, z))] ; après « regions », les bêtes que la chute de la muraille libère. Toujours les mêmes pour la même graine."""
    dice = random.Random(rules["seed"])
    start = next(place["pos"] for place in layout.places if place["id"] == "centre_stase")
    found = []
    wanted = [("", region, animals) for region, animals in rules["regions"].items()] + [(FREED, region, animals) for region, animals in rules["freed"].items()]
    for prefix, region, animals in wanted:
        for species, count in animals.items():
            least = rules["far_from_start_m"].get(species, 0)
            floor = max(LEAST_GROUND_M, rules["above_m"].get(species, 0))
            for _ in range(count):
                spot = _pick(layout, region, ground, dice, [at for _species, at in found], start, least, floor)
                if spot:
                    found.append((prefix + species, spot))
    return found


def _pick(layout, region, ground, dice, taken, start, least_from_start, floor):
    polygon = layout.region_polygon(region)
    west, north, east, south = bounds(polygon)
    for _ in range(TRIES):
        x, y = dice.uniform(west, east), dice.uniform(north, south)
        if not point_in_polygon(x, y, polygon) or layout.region_at(x, y) != region:
            continue
        if math.dist((x, y), start) < least_from_start or any(math.dist((x, y), at[:2]) < APART_M for at in taken):
            continue
        if _livable(layout, region, ground, x, y, floor):
            return x, y, ground(x, y)
    return None


def _livable(layout, region, ground, x, y, floor):
    z = ground(x, y)
    if z < floor or layout.distance_to_water(x, y) < SHORE_M:
        return False
    if region != "ville" and layout.inside_place(x, y, WALLS_M):
        return False
    return all(abs(ground(x + dx, y + dy) - z) < STEEPEST * 6 for dx, dy in ((6, 0), (-6, 0), (0, 6), (0, -6)))
