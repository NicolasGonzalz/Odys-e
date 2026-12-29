"""La Ville engloutie : des îlots d'immeubles en ruine dont les façades donnent sur la rue, avec une
cour au milieu, et quelques parcs (quadrillage : streets.py ; modèles : art/blender/modeles/ruines)."""
import math

from .layout import bounds
from .noise import seeded_random
from .placement import Placement
from .streets import BLOCK_M, STREET_M, block_at, block_corner

# Modèle -> (profondeur, façade sur rue, poids au tirage). Façade principale vers +x.
MODELS = {
    "immeuble_pierre": (13, 21, 5),
    "immeuble_brique": (12, 14, 4),
    "immeuble_barre": (13, 28, 2),
    "immeuble_tour": (17, 17, 1),
    "immeuble_ecroule": (14, 18, 2),
    "pharmacie": (11, 14, 0.35),
    "epicerie": (11, 14, 0.45),
    "quincaillerie": (11, 14, 0.35),
    "commissariat": (11, 14, 0.2),
}
SHOPS = ("pharmacie", "epicerie", "quincaillerie", "commissariat")  # on y entre
TREES = ("chene", "bouleau")
SHOPFRONT_CLEAR_M = 7.0  # une enseigne doit se voir de la rue
SHOP_FLAT_M = 0.38    # écart de sol que rattrapent le plancher surélevé et le perron (lowpoly/shop.py)
DEEPEST_M = 17
PARK_SHARE = 0.13     # îlots sans immeuble
GAP_M = (0.6, 5.0)    # passage entre deux immeubles
SIDE_CHANCE = 0.75    # immeuble sur les petits côtés de l'îlot
MAX_SLOPE_DEG = 12

MAX_DROP_M = 2.7  # les immeubles descendent à 3 m sous leur centre


def generate_buildings(layout, terrain, seed, zone_id="ville"):
    x0, y0, x1, y1 = bounds(layout.zones[zone_id]["polygon"])
    (left, top), (right, bottom) = block_at(x0, y0), block_at(x1, y1)
    buildings = []
    for bx in range(left, right + 1):
        for by in range(top, bottom + 1):
            rng = seeded_random(seed, "ilot", bx, by)
            if rng.random() > PARK_SHARE:
                buildings += [b for b in _block(bx, by, rng, terrain) if _fits(b, layout, terrain, zone_id)]
    return buildings


def footprint(building):
    """Emprise au sol (largeur en x, en y) : les immeubles sont tournés par quarts de tour."""
    depth, front, _ = MODELS[building.element]
    return (depth, front) if building.yaw_deg % 180 == 0 else (front, depth)


def outside_buildings(placements, buildings):
    """Les éléments qui ne tombent pas dans un immeuble, sans arbre devant une boutique."""
    by_block = {}
    for building in buildings:
        by_block.setdefault(block_at(building.x, building.y), []).append(building)
    return [p for p in placements if not any(_covers(b, p.x, p.y, _margin(b, p)) for b in _around(by_block, p))]


def _around(by_block, placement):
    """Les immeubles du pâté de cet élément et des pâtés voisins (un arbre peut être de l'autre côté de la rue)."""
    bx, by = block_at(placement.x, placement.y)
    return [b for dx in (-1, 0, 1) for dy in (-1, 0, 1) for b in by_block.get((bx + dx, by + dy), ())]


def _margin(building, placement):
    return SHOPFRONT_CLEAR_M if building.element in SHOPS and placement.element in TREES else 1.0


def _covers(building, x, y, margin_m):
    width, depth = footprint(building)
    return abs(x - building.x) < width / 2 + margin_m and abs(y - building.y) < depth / 2 + margin_m


def _block(bx, by, rng, terrain):
    """Deux rangées complètes face aux rues est et ouest, puis un immeuble au nord et au sud."""
    corner_x, corner_y = block_corner(bx, by)
    west, north = corner_x + STREET_M / 2, corner_y + STREET_M / 2
    inner = BLOCK_M - STREET_M
    found = []
    for yaw in (0, 180):
        y = north + rng.uniform(0, 3)
        while True:
            name = _pick(rng)
            depth, front, _ = MODELS[name]
            if y + front > north + inner:
                break
            x = west + inner - depth / 2 if yaw == 0 else west + depth / 2
            found.append(_place(name, x, y + front / 2, yaw, terrain))
            y += front + rng.uniform(*GAP_M)
    room = inner - 2 * DEEPEST_M - 2
    for yaw in (90, 270):
        name = _pick(rng)
        depth, front, _ = MODELS[name]
        if front <= room and rng.random() < SIDE_CHANCE:
            y = north + inner - depth / 2 if yaw == 90 else north + depth / 2
            found.append(_place(name, west + inner / 2, y, yaw, terrain))
    return found


def _pick(rng):
    return rng.choices(list(MODELS), [weight for _, _, weight in MODELS.values()])[0]


def _place(name, x, y, yaw, terrain):
    return Placement(name, x, y, terrain.height(x, y), yaw)


def _fits(building, layout, terrain, zone_id):
    """L'immeuble tient-il là ? On vérifie son centre et ses quatre coins."""
    width, depth = footprint(building)
    points = [(building.x, building.y)] + [(building.x + sx * width / 2, building.y + sy * depth / 2)
                                           for sx in (-1, 1) for sy in (-1, 1)]
    if building.element in SHOPS and any(abs(terrain.height(x, y) - building.z) > SHOP_FLAT_M for x, y in points):
        return False
    if any(building.z - terrain.height(x, y) > MAX_DROP_M for x, y in points):
        return False  # un coin flotterait au-dessus de la pente
    return (terrain.slope_deg(building.x, building.y) <= MAX_SLOPE_DEG
            and all(_buildable(x, y, layout, terrain, zone_id) for x, y in points)
            and not layout.inside_place(building.x, building.y, math.hypot(width, depth) / 2))


def _buildable(x, y, layout, terrain, zone_id):
    return (layout.zone_at(x, y) == zone_id and terrain.height(x, y) > 0.8
            and not layout.near_path(x, y, 1.5) and not layout.near_river(x, y, 10))
