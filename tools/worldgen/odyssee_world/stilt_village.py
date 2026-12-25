"""Le village sur pilotis des Terres noyées : des cabanes le long de deux pontons en croix, des lanternes encore
allumées, des barques et des épaves (référence : art/concepts/ambiances/zones-1-3-5-lieux.jpeg)."""
import math

from .noise import seeded_random
from .placement import Placement

PIER_M = 6.0
ARMS = ((0, 7), (90, 5), (180, 6), (270, 5))      # (direction en degrés, nombre de tronçons)
# (élément, est, sud, cap) depuis le centre du village. L'escalier des cabanes (+x du modèle) descend vers un ponton.
DRESSING = [
    ("maison_pilotis", 16, -11, 90), ("maison_pilotis", 31, 11, 270), ("maison_pilotis", -15, 11, 270), ("maison_pilotis", -29, -11, 90),
    ("maison_pilotis", 11, 23, 180), ("maison_pilotis", -11, -24, 0), ("maison_pilotis", 47, -4, 180),
    ("lanterne_poteau", 4, -3, 30), ("lanterne_poteau", 22, 2.4, 200), ("lanterne_poteau", 40, -2.4, 90), ("lanterne_poteau", -20, -2.4, 60),
    ("lanterne_poteau", -36, 2.4, 300), ("lanterne_poteau", 2.4, 17, 10), ("lanterne_poteau", -2.4, -18, 190), ("lanterne_poteau", 2.4, 31, 90),
    ("barque", 8, 4.5, 20), ("barque", 25, -5, 170), ("barque", -23, 5, 200), ("barque", -5, 29, 80), ("barque", 5.5, -30, 100),
    ("epave_noyee", -13, -18, 35), ("epave_noyee", 27, 26, 110), ("epave_noyee", 13, -7.5, 200), ("epave_noyee", -9, 10, 320), ("epave_noyee", 37, 9, 75),
    ("epave_noyee", -26, 22, 160), ("racine_lianes", 30, -33, 70), ("racine_lianes", -47, 18, 20), ("tas_pneus", -21, 14, 0), ("tas_pneus", 18, 30, 90), ("souche_geante", -34, 28, 0), ("souche_geante", 38, -28, 140),
    ("futs_toxiques", 20, 18, 40), ("panneau_danger", 52, 8, 0), ("panneau_danger", -44, -7, 180),
]
TREES, TREE_RING_M = 14, (44, 72)


def dress_stilt_village(place, terrain, seed):
    x, y = place["pos"]
    put = lambda name, east, south, yaw, size=1.0: Placement(  # noqa: E731
        name, x + east, y + south, terrain.height(x + east, y + south), yaw, (size, size, size))
    placements = [put(*item) for item in DRESSING]
    for angle, count in ARMS:
        way = (round(math.cos(math.radians(angle))), round(math.sin(math.radians(angle))))
        for k in range(count):
            reach = 1.0 + PIER_M * (k + 0.5)
            placements.append(put("ponton", way[0] * reach, way[1] * reach, angle))
    rng = seeded_random(seed, "pilotis")
    for k in range(TREES):
        angle, reach = (k + rng.uniform(-0.3, 0.3)) * 2 * math.pi / TREES, rng.uniform(*TREE_RING_M)
        placements.append(put("arbre_marais", math.cos(angle) * reach, math.sin(angle) * reach, rng.uniform(0, 360), rng.uniform(0.8, 1.2)))
    return placements
