"""Les rues inondées de la ville et les marais des Terres noyées : une nappe d'eau peu profonde qui suit la hauteur moyenne du quartier. L'eau
dort dans les creux, les bosses font des îlots. Affichage seulement : on y marche comme sur le sol.

Une grille de points tous les CELL_M ; 0 = pas d'eau autour, sinon hauteur en centimètres."""
import base64

import numpy as np

CELL_M = 4
BLUR_M = 72           # la nappe suit le terrain moyenné sur cette largeur : sa pente ne se voit pas
ABOVE_MEAN_M = {"ville": 0.24, "centrale": 0.42}
EDGE_M = 40           # elle s'enfonce sous le sol en approchant des bords de la zone
SINK_M = 2.5
STEEP_M = 1.6         # écart au sol moyen au-delà duquel on est sur une pente : pas d'eau
HIGHEST_M = 8.5        # rien sur les hauteurs de l'ouest
DRY = {"metro_inonde": (13, 1.0), "centre_recrutement": (58, 0.16), "centrale_gaia": (44, 0.45)}  # lieu -> (rayon, baisse) : au sec, ou presque


def floods(layout, terrain):
    return [flood(layout, terrain, zone_id) for zone_id in ABOVE_MEAN_M]


def flood(layout, terrain, zone_id):
    from generate_terrain import polygon_mask

    x0, y0, x1, y1 = _window(layout.zones[zone_id]["polygon"])
    ground = np.array([[terrain.height(x, y) for x in range(x0, x1, CELL_M)] for y in range(y0, y1, CELL_M)], dtype=np.float32)
    level = _blurred(_blurred(ground)) + ABOVE_MEAN_M[zone_id]
    whole = polygon_mask((y1, x1), layout.zones[zone_id]["polygon"], EDGE_M * 2)[y0:y1:CELL_M, x0:x1:CELL_M]
    level -= SINK_M * np.clip(1.6 - 1.6 * whole, 0, 1)
    level -= _dry_places(layout, x0, y0, level.shape)
    wet = (level > _lowest_around(ground)) & (np.abs(level - ground) < STEEP_M) & (level > 0.5) & (level < HIGHEST_M)
    values = np.where(wet, np.clip(level * 100, 1, 65535), 0).astype("<u2")
    return {"zone": zone_id, "origin": [x0, y0], "cell_m": CELL_M, "cols": values.shape[1], "rows": values.shape[0],
            "levels": base64.b64encode(values.tobytes()).decode("ascii")}


def _window(polygon):
    xs, ys = zip(*polygon)
    return int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))


def _blurred(values):
    """Moyenne glissante carrée, bords prolongés."""
    reach = BLUR_M // (2 * CELL_M)
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (reach + 1, reach)
        total = np.cumsum(np.pad(values, pad, mode="edge"), axis=axis, dtype=np.float64)
        size = 2 * reach + 1
        values = (np.take(total, range(size, total.shape[axis]), axis) - np.take(total, range(total.shape[axis] - size), axis)) / size
    return values


def _lowest_around(ground):
    """Le sol le plus bas du voisinage : la nappe déborde d'un point sous le sol, pour finir sans marche."""
    padded = np.pad(ground, 1, mode="edge")
    rows, cols = ground.shape
    return np.min([padded[i:i + rows, j:j + cols] for i in range(3) for j in range(3)], axis=0)


def _dry_places(layout, x0, y0, shape):
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]] * CELL_M
    drop = np.zeros(shape)
    for place in layout.places:
        if place["id"] in DRY:
            radius, depth = DRY[place["id"]]
            away = np.hypot(xs + x0 - place["pos"][0], ys + y0 - place["pos"][1])
            drop = np.maximum(drop, depth * np.clip((radius + 14 - away) / 14, 0, 1))
    return drop
