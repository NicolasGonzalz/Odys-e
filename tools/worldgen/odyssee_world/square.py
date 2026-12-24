"""La place du métro inondé : un îlot sans immeuble, pavé, repris par les arbres. Tout est placé à la main,
pour que les deux bouches se voient de la rue (modèle : art/blender/modeles/ruines/metro.py)."""
from .placement import Placement

HALF_M = 28  # demi-côté de la place, d'un trottoir à l'autre
# (élément, est, sud, cap, taille), en mètres depuis le centre de la place.
DRESSING = [
    ("chene", -14, -17, 40, 1.15), ("chene", 13, -19, 200, 1.0), ("chene", -6, 19, 110, 1.05), ("bouleau", 17, 17, 0, 1.1),
    ("bouleau", 14.5, 19.5, 80, 0.9), ("bouleau", -21, 15, 30, 1.0), ("bouleau", 1, -23, 150, 1.0),
    ("buisson", -12, -14.5, 0, 1.1), ("buisson", 11, -16.5, 70, 0.9), ("buisson", -8.5, 17, 140, 1.0),
    ("buisson", 19, 14.5, 20, 1.0), ("buisson", -23, 13, 90, 0.8), ("buisson", 25, 9.5, 10, 0.8), ("buisson", -25, 9, 60, 0.9),
    ("lampadaire_casse", 20, -4, 90, 1.0), ("lampadaire_casse", -20, -4, 270, 1.0),
    ("voiture_rouillee", 7, -8, 28, 1.0), ("voiture_rouillee", -22, -21, 95, 1.0),
    ("debris", 3, 9, 15, 1.1), ("debris", -17, 2, 70, 0.8), ("bidons", 9, 22, 0, 1.0), ("tronc_couche", -2, -11, 35, 1.0),
]


def squares(layout):
    return [place for place in layout.places if place.get("model") == "metro"]


def dress_square(place, terrain):
    x, y = place["pos"]
    return [Placement(name, x + east, y + south, terrain.height(x + east, y + south), yaw, (size, size, size))
            for name, east, south, yaw, size in DRESSING]
