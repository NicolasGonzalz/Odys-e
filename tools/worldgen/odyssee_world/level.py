"""Les longues épaves (bus, voitures) restent à plat : sur une pente, un bout flotterait. On les enlève."""
import math

# Élément -> (demi-longueur, demi-largeur) en mètres.
LONG = {"bus_abandonne": (5.2, 1.3), "voiture_rouillee": (2.1, 0.9)}
MAX_SPREAD_M = 0.7  # écart de hauteur toléré sous l'épave


def on_level_ground(placements, terrain):
    return [p for p in placements if p.element not in LONG or _spread(p, terrain) <= MAX_SPREAD_M]


def _spread(placement, terrain):
    long, wide = LONG[placement.element]
    turn = math.radians(placement.yaw_deg)
    heights = []
    for along in (-long, long):
        for across in (-wide, wide):
            x = placement.x + along * math.cos(turn) - across * math.sin(turn)
            y = placement.y + along * math.sin(turn) + across * math.cos(turn)
            heights.append(terrain.height(x, y))
    return max(heights) - min(heights)
