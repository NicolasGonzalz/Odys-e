"""Le Site des Portes (zone 4) : l'avant-poste sur le col, les hangars au bord du lac gelé et la ligne de pylônes qui
les relie (référence : art/concepts/ambiances/zone-4-site-des-portes-lieux.jpeg)."""
import math

from .noise import seeded_random
from .placement import Placement

# (élément, est, sud, cap) en mètres sur la carte. +x du modèle = sa façade (porte, avant du camion).
OUTPOST = [
    ("baraque_neige", 724, 780, 25), ("baraque_neige", 733, 793, 330), ("baraque_neige", 741, 777, 100),
    ("mirador", 756, 789, 45), ("camion_neige", 744, 790, 70), ("camion_neige", 728, 767, 200),
    ("caisses_renversees", 730, 785, 20), ("caisses_renversees", 748, 782, 110), ("bidons", 737, 786, 0), ("bidons", 720, 787, 70),
    ("debris_neige", 736, 799, 40), ("debris_neige", 751, 796, 160), ("panneau_danger", 752, 772, 230),
    ("bloc_beton", 760, 777, 50), ("bloc_beton", 763, 782, 70), ("cloture", 719, 795, 60), ("cloture", 726, 801, 20),
]
HANGARS = [
    ("hangar_neige", 800, 1429, 0), ("hangar_neige", 770, 1449, 90), ("baraque_neige", 829, 1440, 200),
    ("camion_neige", 822, 1424, 15), ("camion_neige", 786, 1444, 120), ("camion_neige", 846, 1428, 165),
    ("voiture_rouillee", 838, 1446, 40), ("voiture_rouillee", 790, 1412, 80), ("mirador", 852, 1444, 200),
    ("caisses_renversees", 816, 1441, 30), ("caisses_renversees", 783, 1427, 80), ("bidons", 819, 1434, 10), ("bidons", 781, 1462, 60),
    ("debris_neige", 830, 1429, 20), ("debris_neige", 793, 1447, 130), ("debris_neige", 768, 1427, 70),
    ("bloc_beton", 862, 1434, 90), ("bloc_beton", 862, 1441, 80), ("panneau_danger", 868, 1437, 0),
]
WRECKS = [("camion_neige", 1106, 1296, 40), ("camion_neige", 960, 1412, 10), ("debris_neige", 966, 1416, 80), ("voiture_rouillee", 1040, 1376, 200),
          ("debris_neige", 1056, 1046, 30)]
# Les pylônes montent du lac au col, puis vers la Grande Porte ; leurs bras (y) se mettent en travers de la ligne.
PYLONS = [(745, 1432), (905, 1452), (1010, 1400), (1093, 1322), (1108, 1215), (1080, 1130), (1022, 1062), (945, 985), (868, 900), (790, 828), (706, 768), (640, 728)]
LAKE, SHORE_M, SHORE_ICE = (875, 1250), 163.0, 34


def dress_snow_site(terrain, seed):
    put = lambda name, x, y, yaw, size=1.0: Placement(name, x, y, terrain.height(x, y), yaw % 360, (size, size, size))  # noqa: E731
    placements = [put(*item) for item in (*OUTPOST, *HANGARS, *WRECKS)]
    return placements + _pylons(put) + _shore_ice(put, terrain, seeded_random(seed, "glace"))


def _pylons(put):
    placements = []
    for k, (x, y) in enumerate(PYLONS):
        (ax, ay), (bx, by) = PYLONS[max(0, k - 1)], PYLONS[min(len(PYLONS) - 1, k + 1)]
        placements.append(put("pylone_neige", x, y, math.degrees(math.atan2(by - ay, bx - ax))))
    return placements


def _shore_ice(put, terrain, rng):
    """Des plaques dressées par le gel contre la rive, là où elle est basse."""
    placements = []
    for k in range(SHORE_ICE):
        angle = 360 * (k + rng.uniform(-0.35, 0.35)) / SHORE_ICE
        reach = SHORE_M + rng.uniform(-9, 0)
        x, y = LAKE[0] + math.cos(math.radians(angle)) * reach, LAKE[1] + math.sin(math.radians(angle)) * reach
        if terrain.height(x, y) < 0.2:
            placements.append(put("barriere_gel", x, y, angle + rng.uniform(-25, 25), rng.uniform(0.8, 1.3)))
    return placements
