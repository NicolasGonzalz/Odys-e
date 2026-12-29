"""Carte des couleurs du sol (output/colormap.png), pour colorer le terrain du client Godot.

Une teinte par zone (fondue aux frontières), puis par-dessus : berges, lits de l'eau, chemins et
lieux. Le matériau y ajoute lui-même la roche sur les pentes raides et la neige en altitude, et
ombre chaque facette : ici, seulement des aplats (style low-poly).

1 pixel = 1 m : 4033 x 3025 pour le monde de 4032 x 3024 m (chemins de 4 à 8 m nets, même de près).
"""
import numpy as np
from PIL import Image

from generate_terrain import disk_mask, lerp, polygon_mask, polyline_mask
from odyssee_world import streets
from odyssee_world.square import HALF_M

STEP_M = 1

ZONE_COLORS = {  # sRGB, palette douce et peu saturée
    "plaine": (118, 140, 84),
    "collines": (96, 124, 72),
    "ville": (100, 120, 82),      # cours et parcs : la ville est retournée à l'herbe
    "marais": (98, 106, 82),
    "montagne": (208, 219, 234),  # neige (la roche nue sur les pentes vient du matériau)
    "foret_coeur": (64, 98, 72),
}
PATH_COLORS = {"route": (120, 112, 96), "chemin": (150, 124, 88), "rails": (104, 98, 92)}
SAND = (196, 180, 128)       # berges
WATER_BED = (92, 104, 96)    # fond de la rivière et du lac (sous l'eau, ou à sec en attendant)
PLACE_GROUND = (150, 136, 108)
PLACE_DARK = (124, 110, 86)  # terre tassée, humide : taches dans la terre battue
# Taches de prairie (plaine, collines) : herbe sèche, herbe grasse, trèfle sombre. Seuils sur un
# bruit doux de 0 à 1, transitions courtes : des aplats francs, comme les facettes.
MEADOW_TONES = [(0.0, 0.22, (138, 146, 84)), (0.62, 0.84, (106, 140, 68)), (0.84, 1.01, (90, 128, 62))]
MEADOW_EDGE = 0.05
MEADOW_CELLS_M = (120, 34)  # deux échelles de taches
MEADOW_TERRAINS = ("plaine", "collines")
MEADOW_SEED = 404
PLACE_STRENGTH = 0.8      # terre battue : assez pour que l'herbe du client n'y pousse pas
PLACE_CORE = 0.22         # part du rayon d'un lieu en terre battue continue (la place)
PLACE_PATCH_M = 9         # taille des plaques de terre autour, entre lesquelles l'herbe repousse
PLACE_SEED = 405
OVERGROWN = ("serres", "pilotis", "cave", "barrage", "station")  # lieux que le marais a repris : pas de terre battue


SNOW_COVER = 0.72
SQUARE_M = 46  # rayon pavé de la place du fourgon (odyssee_world/arenas.py)
ASPHALT, SIDEWALK = (88, 87, 84), (138, 135, 124)  # terrain.gdshader reconnaît l'asphalte à sa teinte et le fissure
STREET_MOSS = (92, 116, 70)  # l'herbe et la mousse crèvent l'asphalte par plaques
STREET_MOSS_CELL_M = 7
STREET_SEED = 406


def _color(rgb):
    return np.array(rgb, dtype=np.float32)


def _zone_layer(layout, shape):
    """Teinte des zones, mélangées sur ~60 m aux frontières."""
    weighted = np.zeros(shape + (3,), dtype=np.float32)
    weights = np.full(shape, 1e-6, dtype=np.float32)
    for region in list(layout["zones"].values()) + list(layout["areas"].values()):
        mask = polygon_mask(shape, region["polygon"], 60)
        weighted += mask[..., None] * _color(ZONE_COLORS[region["terrain"]])
        weights += mask
    return weighted / weights[..., None]


def _smooth_noise(shape, cell_m, rng):
    """Bruit doux de 0 à 1 : une grille aléatoire de `cell_m` mètres, agrandie en bicubique."""
    rows, cols = shape[0] // cell_m + 2, shape[1] // cell_m + 2
    grid = Image.fromarray((rng.random((rows, cols)) * 255).astype(np.uint8))
    big = grid.resize((cols * cell_m, rows * cell_m), Image.BICUBIC)
    return np.asarray(big, dtype=np.float32)[:shape[0], :shape[1]] / 255.0


def _meadow_layer(layout, shape, colors):
    """Taches de prairie dans la plaine et les collines : le sol n'est plus un aplat uniforme."""
    rng = np.random.default_rng(MEADOW_SEED)
    coarse, fine = (_smooth_noise(shape, cell, rng) for cell in MEADOW_CELLS_M)
    noise = np.clip((0.7 * coarse + 0.3 * fine - 0.5) * 1.4 + 0.5, 0.0, 1.0)
    meadow = np.zeros(shape, dtype=np.float32)
    for region in list(layout["zones"].values()) + list(layout["areas"].values()):
        if region["terrain"] in MEADOW_TERRAINS:
            meadow = np.maximum(meadow, polygon_mask(shape, region["polygon"], 60))
    for low, high, rgb in MEADOW_TONES:
        inside = (np.clip((noise - low) / MEADOW_EDGE, 0, 1) * np.clip((high - noise) / MEADOW_EDGE, 0, 1))
        colors = _paint(colors, inside * meadow, rgb)
    return colors


def _paint(colors, mask, rgb):
    return lerp(colors, _color(rgb), mask[..., None])


def _water_layers(layout, shape, height, colors):
    """Berges sableuses près de l'eau, fond de l'eau plus sombre."""
    near_water = np.clip((2.5 - height) / 1.5, 0.0, 1.0)
    river = layout["water"]["river"]
    valley = polyline_mask(shape, river["path"], river["width_m"] * 4, 30)
    for lake in (lake for lake in layout["water"]["lakes"] if not lake.get("frozen")):  # autour du lac gelé, de la neige
        valley = np.maximum(valley, disk_mask(shape, lake["center"], lake["radius_m"] * 1.6, 30))
    colors = _paint(colors, near_water * valley, SAND)
    return _paint(colors, np.clip(-height / 1.0, 0.0, 1.0), WATER_BED)


def _fine_line(shape, points, width_m):
    """Masque d'un chemin à 1 m près (les masques du relief, à 4 m, le rendraient flou), calculé à
    partir de la distance exacte au tracé : bord net mais lissé sur un pixel (pas d'escalier)."""
    mask = np.zeros(shape, dtype=np.float32)
    half = width_m / 2
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        x0, x1 = int(max(0, min(ax, bx) - half - 2)), int(min(shape[1], max(ax, bx) + half + 3))
        y0, y1 = int(max(0, min(ay, by) - half - 2)), int(min(shape[0], max(ay, by) + half + 3))
        ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        dx, dy = bx - ax, by - ay
        along = np.clip(((xs - ax) * dx + (ys - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
        distance = np.hypot(xs - (ax + along * dx), ys - (ay + along * dy))
        coverage = np.clip(half - distance + 0.5, 0.0, 1.0)
        mask[y0:y1, x0:x1] = np.maximum(mask[y0:y1, x0:x1], coverage)
    return mask


def _place_masks(layout, shape):
    """Sol de chaque lieu : une place de terre battue au centre, puis des plaques de terre de plus
    en plus rares vers le bord, et de l'herbe entre elles (pas un disque uni)."""
    patches = _smooth_noise(shape, PLACE_PATCH_M, np.random.default_rng(PLACE_SEED))
    for place in (p for p in layout["places"] if p["kind"] not in OVERGROWN):
        ground = place.get("ground", place)  # sol nu du lieu (centre de stase : l'esplanade seule)
        (x, y), radius = ground["pos"], ground["radius_m"]
        rows, cols = _window(shape, x, y, radius)
        ys, xs = np.mgrid[rows, cols].astype(np.float32)
        distance = np.hypot(xs - x, ys - y) / radius  # 0 au centre, 1 au bord
        core = np.clip((PLACE_CORE - distance) / 0.08, 0, 1)
        fading = np.clip(1.0 - distance, 0, 1)
        scattered = np.clip((patches[rows, cols] - 1.0 + fading * 0.8) / 0.08, 0, 1)
        mask = np.zeros(shape, dtype=np.float32)
        mask[rows, cols] = np.maximum(core, scattered) * PLACE_STRENGTH
        dark = np.zeros(shape, dtype=np.float32)
        dark[rows, cols] = mask[rows, cols] * np.clip((0.4 - patches[rows, cols]) / 0.08, 0, 1)
        yield mask, dark


def _window(shape, x, y, radius):
    return (slice(max(0, int(y - radius)), min(shape[0], int(y + radius) + 1)),
            slice(max(0, int(x - radius)), min(shape[1], int(x + radius) + 1)))


def _path_layers(layout, shape, colors):
    for mask, dark in _place_masks(layout, shape):
        colors = _paint(colors, mask, PLACE_GROUND)
        colors = _paint(colors, dark, PLACE_DARK)
    for path in layout["paths"]:
        mask = _fine_line(shape, path["points"], path["width_m"])
        colors = _paint(colors, mask, PATH_COLORS.get(path["kind"], PATH_COLORS["chemin"]))
    return colors


def _street_layers(layout, shape, colors):
    """Rues de la ville : trottoirs, chaussée, puis plaques de mousse et d'herbe."""
    city = polygon_mask(shape, layout["zones"]["ville"]["polygon"], 20)
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    half = streets.BLOCK_M / 2
    axis = np.minimum(*(np.abs((at - offset + half) % streets.BLOCK_M - half)
                        for at, offset in zip((xs, ys), streets.OFFSET)))  # distance à l'axe de la rue
    moss = _smooth_noise(shape, STREET_MOSS_CELL_M, np.random.default_rng(STREET_SEED))
    for width, rgb in ((streets.STREET_M, SIDEWALK), (streets.ROAD_M, ASPHALT)):
        colors = _paint(colors, city * np.clip(width / 2 - axis + 0.5, 0, 1), rgb)
    street = np.clip(streets.STREET_M / 2 - axis + 0.5, 0, 1)
    for place in (p for p in layout["places"] if p.get("model") == "metro"):  # place pavée
        x, y = place["pos"]
        paved = (np.maximum(np.abs(xs - x), np.abs(ys - y)) <= HALF_M).astype(np.float32)
        colors, street = _paint(colors, paved, SIDEWALK), np.maximum(street, paved)
    return _paint(colors, city * street * np.clip((moss - 0.60) / 0.06, 0, 1), STREET_MOSS)


def _snow_layer(layout, shape, colors):
    """La neige recouvre les chemins et la terre battue de la montagne : on ne fait que les deviner."""
    weight = np.zeros(shape, dtype=np.float32)
    for zone in layout["zones"].values():
        if zone["terrain"] == "montagne":
            weight = np.maximum(weight, polygon_mask(shape, zone["polygon"], 60))
    return _paint(colors, weight * SNOW_COVER, ZONE_COLORS["montagne"])


def _paved_layers(layout, shape, colors):
    """La place du fourgon : une chaussée fendue où l'herbe reperce ; la dalle de béton de la serre effondrée."""
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    places = {place["id"]: place for place in layout["places"]}
    x, y = places["centre_recrutement"]["pos"]
    square = np.clip(SQUARE_M - np.hypot(xs - x, ys - y), 0, 1)
    moss = _smooth_noise(shape, STREET_MOSS_CELL_M, np.random.default_rng(STREET_SEED + 1))
    colors = _paint(_paint(colors, square, ASPHALT), square * np.clip((moss - 0.80) / 0.06, 0, 1), STREET_MOSS)
    cellar = places["cave_decontamination"]
    turn, (cx, cy) = np.radians(cellar["yaw_deg"]), cellar["pos"]
    along, across = (xs - cx) * np.cos(turn) + (ys - cy) * np.sin(turn), (ys - cy) * np.cos(turn) - (xs - cx) * np.sin(turn)
    slab = ((np.abs(along) < 12) & (np.abs(across) < 7)) | ((along > 17) & (along < 29) & (np.abs(across) < 4.5))
    return _paint(colors, slab.astype(np.float32), SIDEWALK)


def _bridge_layers(layout, height, colors):
    """Sous un pont, la route n'est plus peinte au sol : la berge et le lit de la rivière."""
    for bridge in (p for p in layout["places"] if p["kind"] == "pont"):
        under = disk_mask(height.shape, bridge["pos"], 18, 4)
        colors = _paint(colors, under * np.clip((2.0 - height) / 0.5, 0, 1), SAND)
        colors = _paint(colors, under * np.clip(-height, 0, 1), WATER_BED)
    return colors


def write_colormap(layout, height, path):
    """Calcule à pleine résolution (les chemins font quelques mètres), écrit à STEP_M m par pixel."""
    shape = height.shape
    colors = _zone_layer(layout, shape)
    colors = _meadow_layer(layout, shape, colors)
    colors = _street_layers(layout, shape, colors)
    colors = _water_layers(layout, shape, height, colors)
    colors = _path_layers(layout, shape, colors)
    colors = _snow_layer(layout, shape, colors)
    colors = _paved_layers(layout, shape, colors)
    colors = _bridge_layers(layout, height, colors)
    small = colors[::STEP_M, ::STEP_M]
    Image.fromarray(np.clip(small, 0, 255).astype(np.uint8)).save(path)
