"""Les traces de l'ancien monde le long des routes, chemins et rails (roadside_rules.json) :
lampadaires cassés, poteaux électriques, panneaux, bidons, voitures abandonnées en bouchons."""
import math

from .noise import seeded_random
from .placement import Placement

MIN_HEIGHT_M = 0.4   # rien dans l'eau (ponts effondrés, gués)
MAX_SLOPE_DEG = 25
GROUP_GAP_M = 6.5    # écart entre deux voitures d'un même bouchon
RAILS_CLEAR_M = 2.5  # rien sur le ballast ni en travers des rails (passages à niveau compris)


def scatter_roadsides(layout, terrain, catalog, rules, seed):
    """Tous les éléments de bord de route, chemin par chemin."""
    placements = []
    for index, path in enumerate(layout.paths):
        for rule in rules.get(path["kind"], []):
            placements += _along_path(index, path, rule, layout, terrain, catalog, seed)
    return placements


def _along_path(index, path, rule, layout, terrain, catalog, seed):
    """Un point tous les `every_m` mètres ; chacun a `chance` de recevoir un élément (ou un groupe)."""
    element = catalog[rule["element"]]
    placements = []
    for step, (x, y, dx, dy) in enumerate(_stations(path["points"], rule["every_m"])):
        rng = seeded_random(seed, "route", index, rule["element"], step)
        if rng.random() > rule["chance"]:
            continue
        low, high = rule.get("group", [1, 1])
        for member in range(rng.randint(low, high)):
            spot = _spot(x, y, dx, dy, member, path, rule, rng)
            if _accepts(spot[0], spot[1], terrain, layout, rule):
                placements.append(_place(element, spot, terrain, rng))
    return placements


def _stations(points, every_m):
    """Points réguliers le long du tracé, avec la direction de la route (dx, dy) normée."""
    carried = every_m / 2
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        length = math.dist((ax, ay), (bx, by))
        dx, dy = (bx - ax) / length, (by - ay) / length
        t = carried
        while t < length:
            yield ax + dx * t, ay + dy * t, dx, dy
            t += every_m
        carried = t - length


def _spot(x, y, dx, dy, member, path, rule, rng):
    """(x, y, cap) : sur le bas-côté (`side_m` depuis le bord), ou sur la chaussée si `on_road`."""
    along = member * GROUP_GAP_M + rng.uniform(-1.5, 1.5)
    side = rng.choice((-1, 1))
    if rule.get("on_road"):
        offset = rng.uniform(-path["width_m"] / 3, path["width_m"] / 3)
        heading = math.degrees(math.atan2(dy, dx)) + rng.choice((0, 180)) + rng.uniform(-25, 25)
    else:
        offset = side * (path["width_m"] / 2 + rng.uniform(*rule["side_m"]))
        # Le modèle regarde vers +x : la crosse d'un lampadaire, la face d'un panneau vers la route.
        heading = math.degrees(math.atan2(-side * dx, side * dy)) + rng.uniform(-8, 8)
    nx, ny = -dy, dx  # normale à la route
    return x + dx * along + nx * offset, y + dy * along + ny * offset, heading


def _accepts(x, y, terrain, layout, rule):
    if terrain.height(x, y) < MIN_HEIGHT_M or terrain.slope_deg(x, y) > MAX_SLOPE_DEG:
        return False
    if layout.distance_to_river(x, y) < 3.0 or layout.distance_to_rails(x, y) < RAILS_CLEAR_M:
        return False
    return rule.get("on_road", False) or layout.distance_to_paths(x, y) > 0.8


def _place(element, spot, terrain, rng):
    x, y, heading = spot
    low, high = element.scale_range
    size = rng.uniform(low, high) if low != high else low
    return Placement(element.name, x, y, terrain.height(x, y), heading % 360, (size, size, size))
