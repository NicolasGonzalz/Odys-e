"""Autour du barrage crevé et de la station de dispersion (zone 3) : ce que l'eau et Gaïa ont laissé, et les racines
géantes qui enjambent les passages (référence : art/concepts/ambiances/zone-3-terres-noyees.jpg)."""
import math

from .noise import seeded_random
from .placement import Placement

# (élément, est, sud, cap) en mètres sur la carte.
DAM = [
    ("parabole", 2912, 2040, 200), ("caisses_renversees", 2921, 2035, 30), ("panneau_danger", 2908, 2030, 90), ("panneau_danger", 2944, 1941, 270),
    ("epave_noyee", 2951, 2007, 30), ("epave_noyee", 2966, 1983, 130), ("epave_noyee", 2984, 2014, 75), ("souche_geante", 2965, 2016, 0),
    ("tronc_couche", 2911, 1980, 80), ("tronc_couche", 2907, 1987, 110), ("gros_tuyau", 2950, 2020, 40), ("bidons", 2938, 2036, 0),
    ("tas_pneus", 2950, 1945, 20), ("voiture_rouillee", 2928, 2047, 100), ("bloc_beton", 2926, 1934, 10), ("bloc_beton", 2932, 1931, 60),
    ("racine_lianes", 2952, 1955, 60), ("racine_lianes", 2890, 2028, 130), ("lames_rouges", 2946, 2028, 0), ("lames_rouges", 2940, 1949, 0),
]
STATION = [
    ("parabole", 3074, 1912, 40), ("futs_toxiques", 3073, 1888, 0), ("futs_toxiques", 3036, 1880, 70), ("cuve_chimique", 3034, 1905, 80),
    ("gros_tuyau", 3058, 1877, 5), ("gros_tuyau", 3030, 1893, 95), ("panneau_danger", 3078, 1899, 0), ("panneau_danger", 3052, 1913, 90),
    ("tas_pneus", 3078, 1880, 0), ("caisses_renversees", 3071, 1902, 20), ("mirador", 3081, 1921, 45), ("cloture", 3084, 1893, 90),
    ("cloture", 3084, 1901, 95), ("cloture", 3062, 1917, 5), ("voiture_rouillee", 3083, 1908, 60), ("lames_rouges", 3072, 1877, 0),
    ("lames_rouges", 3037, 1914, 0), ("racine_lianes", 3024, 1882, 20), ("racine_lianes", 3044, 1870, 100),
]
ROOTS, ROOTS_BOX = 26, (2950, 1300, 3850, 2450)   # racines semées loin des lieux
AWAY = ((3412, 1450, 130), (3500, 2325, 95), (2925, 1987, 60), (3055, 1895, 45))


def dress_drowned_lands(terrain, seed):
    put = lambda name, x, y, yaw, size=1.0: Placement(name, x, y, terrain.height(x, y), yaw % 360, (size, size, size))  # noqa: E731
    return [put(*item) for item in (*DAM, *STATION)] + _roots(put, terrain, seeded_random(seed, "racines_lianes"))


def _roots(put, terrain, rng):
    placements = []
    while len(placements) < ROOTS:
        x, y = rng.uniform(ROOTS_BOX[0], ROOTS_BOX[2]), rng.uniform(ROOTS_BOX[1], ROOTS_BOX[3])
        ground = [terrain.height(x + east, y + south) for east, south in ((0, 0), (6, 0), (-6, 0), (0, 6), (0, -6))]
        if min(ground) > 0.8 and max(ground) - min(ground) < 1.2 and all(math.dist((x, y), (cx, cy)) > reach for cx, cy, reach in AWAY):
            placements.append(put("racine_lianes", x, y, rng.uniform(0, 360), rng.uniform(0.85, 1.25)))
    return placements
