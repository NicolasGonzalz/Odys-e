"""Le quadrillage des rues de la Ville engloutie : où passent les rues, et ce qui y traîne.

Les rues sont espacées de BLOCK_M ; l'une d'elles prolonge la route du pont effondré, l'avenue
principale. La carte des couleurs (colormap.py) peint les mêmes."""
from .layout import bounds
from .noise import seeded_random
from .placement import Placement

BLOCK_M = 70
STREET_M = 14            # d'une façade à l'autre
ROAD_M = 8               # chaussée ; le reste est en trottoirs
OFFSET = (15, 0)         # la rue x = 1975 prolonge la route du pont
STEP_M = 14              # un tirage tous les STEP_M le long d'une rue
CLEAR_CROSSING_M = 9     # rien au milieu des carrefours
# (élément, chance par tirage, distance à l'axe de la rue, orienté dans le sens de la rue)
STREET_ITEMS = [("voiture_rouillee", 0.22, (0.5, 2.6), True), ("lampadaire_casse", 0.26, (4.6, 5.0), True),
                ("chene", 0.12, (4.4, 5.2), False), ("bouleau", 0.10, (3.6, 5.2), False),
                ("debris", 0.20, (1.0, 5.5), False), ("caisses_renversees", 0.14, (4.6, 5.6), False), ("bidons", 0.05, (4.4, 5.6), False),
                ("buisson", 0.22, (4.6, 6.0), False)]

BUS_CHANCE = 0.13        # par tronçon : un bus abandonné, en travers d'une voie
BUS_ROOM_M = 8.0
LIGHTS_CHANCE = 0.45     # par carrefour : un feu à potence, à un coin de trottoir

# Les platanes géants : assez serrés pour que leurs couronnes se touchent au-dessus de la rue.
CANOPY_STEP_M = 15
CANOPY_CHANCE = 0.52
CANOPY_SIDE_M = (5.5, 6.1)
CANOPY_ROOM_M = 2.4      # rien d'autre si près d'un tronc


def block_at(x, y):
    """Numéro (colonne, ligne) du pâté de maisons qui contient ce point."""
    return int((x - OFFSET[0]) // BLOCK_M), int((y - OFFSET[1]) // BLOCK_M)


def block_corner(bx, by):
    """Coin nord-ouest du pâté, sur l'axe des rues."""
    return bx * BLOCK_M + OFFSET[0], by * BLOCK_M + OFFSET[1]


def dress_streets(layout, terrain, seed, zone_id="ville"):
    """Voitures, lampadaires, arbres et gravats le long de toutes les rues."""
    x0, y0, x1, y1 = bounds(layout.zones[zone_id]["polygon"])
    (left, top), (right, bottom) = block_at(x0, y0), block_at(x1, y1)
    placements = []
    for bx in range(left, right + 2):
        for by in range(top, bottom + 2):
            placements += _traffic_light(bx, by, layout, terrain, seed, zone_id)
            for vertical in (True, False):
                street = (bx, by, vertical, layout, terrain, seed, zone_id)
                buses, trees = _bus(*street), _canopy(*street)
                items = [item for item in _dress_segment(*street) if _clear_of(trees, item)]
                placements += buses + [item for item in trees + items if _clear_of(buses, item, BUS_ROOM_M)]
    return placements


def _canopy(bx, by, vertical, layout, terrain, seed, zone_id):
    """Les platanes du tronçon, d'un trottoir à l'autre."""
    corner_x, corner_y = block_corner(bx, by)
    rng = seeded_random(seed, "canopee", bx, by, vertical)
    side, placements = rng.choice((-1, 1)), []
    for along in range(CLEAR_CROSSING_M + 2, BLOCK_M - CLEAR_CROSSING_M, CANOPY_STEP_M):
        side = -side
        if rng.random() > CANOPY_CHANCE:
            continue
        t, off = along + rng.uniform(0, 5), side * rng.uniform(*CANOPY_SIDE_M)
        x, y = (corner_x + off, corner_y + t) if vertical else (corner_x + t, corner_y + off)
        if _open_street(x, y, layout, terrain, zone_id):
            size = rng.uniform(0.85, 1.15)
            placements.append(Placement("platane_geant", x, y, terrain.height(x, y), rng.uniform(0, 360), (size, size, size)))
    return placements


def _clear_of(others, item, room=CANOPY_ROOM_M):
    return all((item.x - other.x) ** 2 + (item.y - other.y) ** 2 > room ** 2 for other in others)


def _bus(bx, by, vertical, layout, terrain, seed, zone_id):
    """De loin en loin, un bus arrêté de biais : il coupe la vue et fait un repère dans la rue."""
    corner_x, corner_y = block_corner(bx, by)
    rng = seeded_random(seed, "bus", bx, by, vertical)
    if rng.random() > BUS_CHANCE:
        return []
    t, off = rng.uniform(24, BLOCK_M - 24), rng.choice((-1, 1)) * rng.uniform(1.4, 2.2)
    x, y = (corner_x + off, corner_y + t) if vertical else (corner_x + t, corner_y + off)
    if not _open_street(x, y, layout, terrain, zone_id):
        return []
    yaw = (90 if vertical else 0) + rng.choice((0, 180)) + rng.uniform(-14, 14)
    return [Placement("bus_abandonne", x, y, terrain.height(x, y), yaw)]


def _traffic_light(bx, by, layout, terrain, seed, zone_id):
    """Un feu au coin d'un carrefour, le bras au-dessus de la chaussée."""
    corner_x, corner_y = block_corner(bx, by)
    rng = seeded_random(seed, "feu", bx, by)
    east, south = rng.choice((-1, 1)), rng.choice((-1, 1))
    x, y = corner_x + east * (ROAD_M / 2 + 0.7), corner_y + south * (ROAD_M / 2 + 0.7)
    if rng.random() > LIGHTS_CHANCE or not _open_street(x, y, layout, terrain, zone_id):
        return []
    return [Placement("feu_tricolore", x, y, terrain.height(x, y), (180 if east > 0 else 0) + rng.gauss(0, 6))]


def _dress_segment(bx, by, vertical, layout, terrain, seed, zone_id):
    """Le tronçon de rue qui part du coin nord-ouest du pâté, vers le sud (`vertical`) ou l'est."""
    corner_x, corner_y = block_corner(bx, by)
    rng = seeded_random(seed, "rue", bx, by, vertical)
    placements = []
    for along in range(CLEAR_CROSSING_M + 3, BLOCK_M - CLEAR_CROSSING_M, STEP_M):
        for name, chance, (near, far), aligned in STREET_ITEMS:
            if rng.random() > chance:
                continue
            t, side = along + rng.uniform(0, STEP_M * 0.8), rng.uniform(near, far) * rng.choice((-1, 1))
            x, y = (corner_x + side, corner_y + t) if vertical else (corner_x + t, corner_y + side)
            if not _open_street(x, y, layout, terrain, zone_id):
                continue
            yaw = (90 if vertical else 0) + rng.gauss(0, 9) if aligned else rng.uniform(0, 360)
            size = rng.uniform(0.75, 1.15) if name in ("chene", "bouleau", "buisson") else 1.0
            placements.append(Placement(name, x, y, terrain.height(x, y), yaw, (size, size, size)))
            break  # un seul objet par tirage : rien ne se chevauche
    return placements


def _open_street(x, y, layout, terrain, zone_id):
    return (layout.zone_at(x, y) == zone_id and terrain.height(x, y) > 0.8 and not layout.near_path(x, y, 1.5)
            and not layout.near_river(x, y, 12) and not layout.inside_place(x, y, 4))
