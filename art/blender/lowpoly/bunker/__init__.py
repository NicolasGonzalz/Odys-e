"""Entrée du centre de stase, à moitié avalée par sa butte : dimensions communes.

Repère : x vers le dehors, y vers la gauche en sortant, z = 0 au sol de l'entaille. L'origine est sur
l'esplanade (40 m du centre de la salle, voir tools/worldgen/odyssee_world/blockout.py, dont les volumes
de collision ne changent pas : tout ce qui se voit les enveloppe)."""
import math

ORIGIN_M = 40.0                     # du centre de la salle à l'origine du modèle
MOUTH_X = 29.0 - ORIGIN_M           # la face du couloir
FRONT_X = MOUTH_X + 1.25            # le nu de la façade
HOOD_BACK_X = MOUTH_X - 6.6         # la coque s'enfonce dans la butte
FLOOR_Z = 0.3                       # sol du couloir
DOOR_HALF, DOOR_Z = 2.15, 3.95      # passage voûté (le couloir fait 4 × 3 m)
HOOD_HALF, HOOD_Z = 7.3, 8.55       # coque de béton
WING_START = (MOUTH_X + 1.0, 6.0)   # pied des murs en aile
WING_YAW = math.atan(0.9)
WING_M = 16.0
WING_TOPS = [(0, 6.75), (2.0, 6.3), (5.0, 4.75), (7.0, 4.25), (10.0, 3.75), (12.5, 2.7), (14.5, 1.7), (16.0, 0.9)]


def squircle(angle, half, height, power):
    """Point (y, z) d'une voûte aux épaules rondes, dans la direction `angle` (0 à π)."""
    c, s = math.cos(angle), math.sin(angle)
    reach = ((abs(c) / half) ** power + (abs(s) / height) ** power) ** (-1 / power)
    return c * reach, s * reach


def hood_height(y):
    return HOOD_Z * max(0.0, 1 - (abs(y) / HOOD_HALF) ** 4) ** 0.25


def wing_top(along):
    """Haut d'un mur en aile à `along` mètres de la façade."""
    for (a, za), (b, zb) in zip(WING_TOPS, WING_TOPS[1:]):
        if along <= b:
            t = max(0.0, (along - a) / (b - a))
            return za + (zb - za) * t * t * (3 - 2 * t)
    return WING_TOPS[-1][1]


def wing_point(side, along, out=0.0):
    """Point (x, y) d'un mur en aile ; `out` : écart à son axe, vers la terre qu'il retient."""
    c, s = math.cos(WING_YAW), math.sin(WING_YAW)
    return WING_START[0] + along * c - out * s, side * (WING_START[1] + along * s + out * c)
