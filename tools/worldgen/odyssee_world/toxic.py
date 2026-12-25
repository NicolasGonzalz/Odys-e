"""Les nuages chimiques violets des Terres noyées : [est, sud, rayon] en mètres. Serrés autour des serres (l'arène
de la Mère reste dégagée), clairsemés ailleurs. Affichage pour l'instant ; le poison viendra du serveur."""
import math

from .layout import bounds
from .noise import seeded_random

SEED = 303
STEP_M = 95
CHANCE = 0.55
RING = (15, 82, 118)   # nuages en couronne autour des serres : nombre, distances
RADIUS_M = (9, 19)


def toxic_clouds(layout, zone_id="centrale"):
    lair = next(place for place in layout.places if place["kind"] == "serres")
    x0, y0, x1, y1 = bounds(layout.zones[zone_id]["polygon"])
    rng = seeded_random(SEED, "nuages")
    clouds = []
    for gx in range(int(x0), int(x1), STEP_M):
        for gy in range(int(y0), int(y1), STEP_M):
            x, y = gx + rng.uniform(0, STEP_M), gy + rng.uniform(0, STEP_M)
            far = math.dist((x, y), lair["pos"]) > RING[2]
            if rng.random() < CHANCE and far and layout.zone_at(x, y) == zone_id and not layout.near_path(x, y, 12):
                clouds.append([round(x, 1), round(y, 1), round(rng.uniform(*RADIUS_M), 1)])
    for k in range(RING[0]):
        angle, reach = (k + rng.uniform(-0.3, 0.3)) * 2 * math.pi / RING[0], rng.uniform(RING[1], RING[2])
        clouds.append([round(lair["pos"][0] + math.cos(angle) * reach, 1), round(lair["pos"][1] + math.sin(angle) * reach, 1), round(rng.uniform(*RADIUS_M), 1)])
    return clouds
