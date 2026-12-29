"""La salle : quai et fosse des voies, voûte et murs de carreaux blancs , colonnes,
nom de la station, galeries effondrées aux deux bouts."""
import math

from ..materials import flat_material
from ..shapes import box, cylinder
from ..sign import lettering
from . import (BASE_Z, CORRIDOR_H, HALL_X, HALL_Y, STAIR_HALF, STAIR_Y, TRACK_STEPS_X, TRACK_Z, VAULT_LOW,
               VAULT_TOP)

TILE_X, TILE_Z = 1.0, 0.45
VAULT_SIDES = 10
AXES = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
COLUMNS_X = (-12.8, -6.4, 0.0, 6.4, 12.8)
COLUMN_Y = -1.3
NAME = "PLACE DU PONT"


def tiles():
    """Carreaux : trois blancs voisins, la frise verte, et le ciment à nu."""
    return {"white": [flat_material(f"carreau_{i}", tuple(c * k for c in (0.80, 0.82, 0.75)))
                      for i, k in enumerate((0.96, 0.98, 1.0))],
            "band": flat_material("carreau_frise", (0.16, 0.38, 0.32)),
            "bare": flat_material("ciment", (0.42, 0.40, 0.36)),
            "wet": flat_material("ciment_mouille", (0.27, 0.31, 0.27))}


def tile_at(look, u, v, rng):
    """Le matériau d'un carreau : mouillé en bas, frise à hauteur d'épaule (l'usure : weathered.gdshader)."""
    if v < 0.45:
        return look["wet"]
    return look["band"] if 1.35 <= v < 1.8 else rng.choice(look["white"])


def hall(quads, rng):
    look = tiles()
    _floors(quads)
    _long_walls(quads, look, rng)
    _end_walls(quads, look, rng)
    _vault(quads, look, rng)
    _track_steps(quads)
    _rails(quads)
    _fallen_galleries(quads, rng)
    return _columns(look) + _name_plates() + _bench(-9.5) + _bench(3.2)


def _slab(quads, low, high, material):
    center = [(a + b) / 2 for a, b in zip(low, high)]
    quads.box(center, AXES, [b - a for a, b in zip(low, high)], material)


def _floors(quads):
    concrete, dark = flat_material("quai", (0.50, 0.49, 0.44)), flat_material("fosse", (0.24, 0.25, 0.23))
    _slab(quads, (-HALL_X - 0.5, -HALL_Y - 0.5, BASE_Z), (HALL_X + 0.5, 0, 0), concrete)
    _slab(quads, (-HALL_X - 2.5, 0, BASE_Z), (HALL_X + 2.5, HALL_Y + 0.5, TRACK_Z), dark)
    _slab(quads, (-HALL_X, -0.5, 0), (HALL_X, -0.12, 0.012), flat_material("bande_quai", (0.80, 0.65, 0.20)))
    roof = flat_material("dalle_haute", (0.36, 0.35, 0.32))
    _slab(quads, (-HALL_X - 2.5, -HALL_Y - 0.5, VAULT_TOP + 0.15), (HALL_X + 2.5, HALL_Y + 0.5, 4.9), roof)


def _long_walls(quads, look, rng):
    for side, low in ((-1, 0.0), (1, TRACK_Z)):
        for i in range(int(2 * HALL_X / TILE_X)):
            _tile_column(quads, look, rng, lambda t: (-HALL_X + t, side * HALL_Y), (0, -side, 0), i, low, VAULT_LOW)


def _tile_column(quads, look, rng, at, normal, index, low, high):
    """Une colonne de carreaux ; `at(t)` : point (x, y) du mur à la distance t."""
    (x0, y0), (x1, y1) = at(index * TILE_X), at((index + 1) * TILE_X)
    z = low
    while z < high - 1e-6:
        top = min(high, z + TILE_Z)
        quads.face([(x0, y0, z), (x1, y1, z), (x1, y1, top), (x0, y0, top)], normal, tile_at(look, x0 + 40 * y0, z, rng))
        z = top


def vault_z(y):
    """Hauteur de la voûte, en anse de panier."""
    return VAULT_LOW + (VAULT_TOP - VAULT_LOW) * math.sqrt(max(0.0, 1 - (y / HALL_Y) ** 2))


def _end_walls(quads, look, rng):
    """Murs du fond : percés du couloir côté quai, de la galerie côté voies."""
    gallery = flat_material("galerie", (0.06, 0.07, 0.07))
    for side in (-1, 1):
        x = side * HALL_X
        for i in range(int(2 * HALL_Y / TILE_X)):
            y0 = -HALL_Y + i * TILE_X
            y1 = y0 + TILE_X
            corridor = abs((y0 + y1) / 2 - STAIR_Y) < STAIR_HALF
            tunnel = 1.0 <= y0 < 6.0
            low = CORRIDOR_H if corridor else 2.5 if tunnel else (0.0 if y0 < 0 else TRACK_Z)
            tops = (max(low, vault_z(y0)), max(low, vault_z(y1)))
            quads.face([(x, y0, low), (x, y1, low), (x, y1, tops[1]), (x, y0, tops[0])], (-side, 0, 0),
                       tile_at(look, y0 * 1.7 + side * 9, 2.2, rng))
        back = x + side * 2.4
        quads.face([(back, 0, BASE_Z), (back, HALL_Y, BASE_Z), (back, HALL_Y, 3), (back, 0, 3)], (-side, 0, 0), gallery)
        for y, way in ((1.0, 1), (6.0, -1)):
            quads.face([(x, y, BASE_Z), (back, y, BASE_Z), (back, y, 2.5), (x, y, 2.5)], (0, way, 0), gallery)
        quads.face([(x, 1, 2.5), (back, 1, 2.5), (back, 6, 2.5), (x, 6, 2.5)], (0, 0, -1), gallery)


def _vault(quads, look, rng):
    angles = [math.pi * k / VAULT_SIDES for k in range(VAULT_SIDES + 1)]
    ys = [-HALL_Y * math.cos(a) for a in angles]
    for i in range(int(2 * HALL_X / TILE_X)):
        x0, x1 = -HALL_X + i * TILE_X, -HALL_X + (i + 1) * TILE_X
        for y0, y1 in zip(ys, ys[1:]):
            z0, z1 = vault_z(y0), vault_z(y1)
            middle = (y0 + y1) / 2
            quads.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], (0, -middle / HALL_Y * 0.6, -1),
                       tile_at(look, x0 * 1.1, 6 + middle, rng))


def _track_steps(quads):
    """Quatre marches du quai à la fosse, le long du quai (y > 0)."""
    stone = flat_material("marche", (0.55, 0.53, 0.47))
    for x in TRACK_STEPS_X:
        for k in range(4):
            _slab(quads, (x, k * 0.42, BASE_Z + 0.1), (x + 2, (k + 1) * 0.42, -0.2 * (k + 1)), stone)


def _rails(quads):
    steel, wood = flat_material("rail", (0.36, 0.20, 0.13)), flat_material("traverse", (0.22, 0.17, 0.13))
    for center in (1.75, 5.0):
        for y in (center - 0.72, center + 0.72):
            _slab(quads, (-HALL_X - 2, y - 0.04, TRACK_Z), (HALL_X + 2, y + 0.04, TRACK_Z + 0.15), steel)
        for k in range(int(2 * HALL_X / 1.2)):
            x = -HALL_X + 0.6 + k * 1.2
            _slab(quads, (x - 0.12, center - 1.1, TRACK_Z), (x + 0.12, center + 1.1, TRACK_Z + 0.06), wood)


def _fallen_galleries(quads, rng):
    """Blocs de béton et ferrailles qui bouchent les galeries aux deux bouts."""
    shades = [flat_material(f"gravat_{i}", (c, c * 0.97, c * 0.88)) for i, c in enumerate((0.30, 0.40, 0.50))]
    rust = flat_material("ferraille", (0.42, 0.22, 0.14))
    for side in (-1, 1):
        for _ in range(44):
            y, depth = rng.uniform(1.1, 5.9), rng.uniform(0.1, 2.2)
            size = [rng.uniform(0.5, 1.2) for _ in range(3)]
            turn, lean = rng.uniform(0, math.pi), rng.uniform(-0.5, 0.5)
            axes = ((math.cos(turn), math.sin(turn), 0), (-math.sin(turn) * math.cos(lean), math.cos(turn) * math.cos(lean), math.sin(lean)),
                    (math.sin(turn) * math.sin(lean), -math.cos(turn) * math.sin(lean), math.cos(lean)))
            z = TRACK_Z + rng.uniform(0, 0.45 + 1.35 * depth)
            quads.box((side * (HALL_X + depth), y, z), axes, size, rng.choice(shades))
        for _ in range(6):
            y, z = rng.uniform(1.4, 5.6), rng.uniform(0.2, 1.8)
            quads.beam((side * (HALL_X + 1), y, z), (side * (HALL_X - 0.15), y + rng.uniform(-0.6, 0.6), z + rng.uniform(-0.3, 0.5)), 0.04, rust)


def _columns(look):
    parts = []
    for x in COLUMNS_X:
        top = vault_z(COLUMN_Y) + 0.05
        parts += [cylinder("colonne", 0.30, top, look["white"][1], vertices=14, location=(x, COLUMN_Y, top / 2)),
                  cylinder("colonne_pied", 0.36, 0.5, look["wet"], vertices=14, location=(x, COLUMN_Y, 0.25)),
                  cylinder("colonne_frise", 0.315, 0.45, look["band"], vertices=14, location=(x, COLUMN_Y, 1.58)),
                  cylinder("colonne_tete", 0.46, 0.22, look["bare"], vertices=14, location=(x, COLUMN_Y, top - 0.1))]
    return parts


def _name_plates():
    """Le nom de la station, en blanc sur bleu, sur le mur du quai et celui d'en face."""
    blue, white = flat_material("plaque_nom", (0.10, 0.20, 0.38)), (0.90, 0.92, 0.88)
    parts = []
    for x, side, turn in ((-4.5, -1, math.pi), (8.5, -1, math.pi), (1.0, 1, 0.0)):
        y = side * (HALL_Y - 0.05)
        parts.append(box("plaque_nom", (5.0, 0.08, 0.80), blue, location=(x, y, 2.05)))
        letters = lettering(NAME, 0.50, white, (x, y - side * 0.06, 2.05))
        letters.rotation_euler = (math.pi / 2, 0, turn)
        parts.append(letters)
    return parts


def _bench(x):
    wood, iron = flat_material("banc", (0.45, 0.29, 0.17)), flat_material("banc_pied", (0.20, 0.22, 0.22))
    y = -HALL_Y + 0.42
    return [box("assise", (2.2, 0.42, 0.07), wood, location=(x, y, 0.50)),
            box("dossier", (2.2, 0.06, 0.40), wood, location=(x, y - 0.24, 0.86), rotation_deg=(8, 0, 0)),
            *[box("pied", (0.08, 0.40, 0.50), iron, location=(x + dx, y, 0.25)) for dx in (-0.8, 0.8)]]
