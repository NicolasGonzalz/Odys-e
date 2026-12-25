"""Le climat de la carte (section CLIM du fichier monde) : température à midi et part de gaz toxique, sur une grille.

La température vient de la zone, fondue aux frontières, et baisse avec l'altitude. Le gaz vient de toxic_fog
(world_layout.json) : léger, dense, mortel, de plus en plus fort vers les serres ; les nuages visibles
(toxic.py) sont plus chargés que l'air autour d'eux."""
import struct

import numpy as np
from PIL import Image, ImageDraw

from .toxic import toxic_clouds

CELL_M = 16
ZONE_DEGREES = {"abri": 18, "ville": 16, "centrale": 14, "coeur": 17, "portes": -10}
DEGREES_PER_M = 0.05        # perdus en montant au-dessus de HIGH_M
HIGH_M = 25
BLUR_PASSES = 4             # chaque passe fond les frontières d'une case
GAS = {"leger": 25, "dense": 62, "mortel": 100}
GAS_EDGE_M = 45             # d'un niveau à l'autre
CLOUD_GAS = 30


def climate_section(layout, ground):
    columns, rows = int(layout.data["world"]["width_m"]) // CELL_M + 1, int(layout.data["world"]["height_m"]) // CELL_M + 1
    x, y = np.meshgrid(np.arange(columns) * CELL_M, np.arange(rows) * CELL_M)
    heights = np.array([[ground(east, south) for east in range(0, columns * CELL_M, CELL_M)]
                        for south in range(0, rows * CELL_M, CELL_M)])
    warm = _blur(_zone_values(layout, ZONE_DEGREES, columns, rows)) - np.maximum(0, heights - HIGH_M) * DEGREES_PER_M
    gas = _gas(layout, x, y) * np.clip(_blur(_zone_values(layout, {"centrale": 1.0}, columns, rows)) * 1.4 - 0.4, 0, 1)
    return (struct.pack("<III", columns, rows, CELL_M * 256)
            + np.clip(np.rint(warm), -60, 60).astype(np.int8).tobytes()
            + np.clip(np.rint(gas), 0, 100).astype(np.uint8).tobytes())


def _zone_values(layout, values, columns, rows):
    grid = Image.new("F", (columns, rows), 0.0)
    pen = ImageDraw.Draw(grid)
    for name, zone in layout.zones.items():
        pen.polygon([(east / CELL_M, south / CELL_M) for east, south in zone["polygon"]], fill=values.get(name, 0.0))
    return np.asarray(grid, dtype=np.float64)


def _blur(grid):
    for _ in range(BLUR_PASSES):
        padded = np.pad(grid, 1, mode="edge")
        grid = sum(padded[1 + down:1 + down + grid.shape[0], 1 + right:1 + right + grid.shape[1]]
                   for down in (-1, 0, 1) for right in (-1, 0, 1)) / 9
    return grid


def _gas(layout, x, y):
    fog = layout.data["toxic_fog"]
    away = np.hypot(x - fog["center"][0], y - fog["center"][1])
    gas, weaker = np.zeros_like(away), 0
    for level in fog["levels"]:   # du plus léger au plus mortel
        share = np.clip((level["radius_m"] - away) / GAS_EDGE_M, 0, 1)
        gas += share * (GAS[level["id"]] - weaker)
        weaker = GAS[level["id"]]
    for east, south, radius, *_ in toxic_clouds(layout):
        near = np.hypot(x - east, y - south) < radius + CELL_M / 2
        gas = np.where(near & (gas > 0), gas + CLOUD_GAS, gas)
    return np.minimum(gas, 100)
