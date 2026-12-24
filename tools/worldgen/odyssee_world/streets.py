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
                ("debris", 0.20, (1.0, 5.5), False), ("bidons", 0.05, (4.4, 5.6), False),
                ("buisson", 0.22, (4.6, 6.0), False)]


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
            for vertical in (True, False):
                placements += _dress_segment(bx, by, vertical, layout, terrain, seed, zone_id)
    return placements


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
