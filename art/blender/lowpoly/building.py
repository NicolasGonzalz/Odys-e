"""Immeubles de la Ville engloutie : façades à travées, vitrines au rez-de-chaussée, sommet éventré où
l'on voit le ciel par les fenêtres, planchers rompus, lierre en nappes, escalier de secours.

Référence : art/concepts/ambiances/zone-2-ville-engloutie.jpg. Un immeuble = un `BuildingShape`.
La façade principale (vitrines, porte) regarde +x. Les murs descendent sous le sol (pentes).
"""
import math
import random
from dataclasses import dataclass

from mathutils import Vector, noise

from .foliage import clump, leaf_cards, shade_at, shades
from .materials import flat_material
from .quads import UP, Quads

FLOOR_M = 3.3
GROUND_M = 4.2      # rez-de-chaussée, plus haut
WALL_M = 0.35
FOUNDATION_M = 3.0  # sous le sol
SHOP_FLOOR_M = 0.45  # plancher des boutiques, au-dessus du trottoir (voir le perron, shop.py)
SLAB_M = 2.6        # dalles des planchers


@dataclass
class BuildingShape:
    width: float             # profondeur du bâtiment, selon x
    length: float            # façade principale, selon y
    floors: int              # étages, rez-de-chaussée compris
    wall: tuple = (0.66, 0.62, 0.55)
    trim: tuple = (0.76, 0.73, 0.66)
    bay: float = 3.4         # largeur visée d'une travée
    ruin: float = 2.0        # étages perdus au coin éventré (0 : entier)
    window: tuple = (1.35, 1.9)
    ivy: float = 0.5         # part des façades couverte
    ivy_leaf: float = 0.36
    escape: bool = False     # escalier de secours sur la façade +y
    balconies: bool = False
    interior: bool = False   # rez-de-chaussée ouvert, qu'on visite (boutiques)
    seed: int = 0


class Building:
    def __init__(self, shape):
        self.shape = shape
        self.rng = random.Random(shape.seed)
        self.quads = Quads()
        self.whole = shape.floors - math.ceil(shape.ruin) if shape.ruin else shape.floors  # étages intacts
        tint = lambda name, k: flat_material(name, tuple(min(1, c * k) for c in shape.wall))  # noqa: E731
        self.walls = [tint("mur_sombre", 0.94), tint("mur", 1.0), tint("mur_clair", 1.04)]
        self.trim = flat_material("moulure", shape.trim)
        self.inside = flat_material("interieur", (0.74, 0.70, 0.60) if shape.interior else (0.40, 0.37, 0.33))
        self.dark = flat_material("vitre_noire", (0.07, 0.10, 0.12))
        self.glass = flat_material("vitre", (0.20, 0.30, 0.33))
        self.frame = flat_material("chassis_bois", (0.40, 0.25, 0.15))
        self.rust = flat_material("rouille", (0.42, 0.22, 0.14))

    def sides(self):
        """(coin gauche vu du dehors, direction, normale, longueur) des quatre façades."""
        x, y = self.shape.width / 2, self.shape.length / 2
        return [(Vector((x, -y, 0)), Vector((0, 1, 0)), Vector((1, 0, 0)), 2 * y),
                (Vector((x, y, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), 2 * x),
                (Vector((-x, y, 0)), Vector((0, -1, 0)), Vector((-1, 0, 0)), 2 * y),
                (Vector((-x, -y, 0)), Vector((1, 0, 0)), Vector((0, -1, 0)), 2 * x)]

    def level(self, floor):
        """Altitude du plancher de l'étage."""
        return 0.0 if floor == 0 else GROUND_M + (floor - 1) * FLOOR_M

    def standing(self, point):
        """Nombre d'étages encore debout à cet endroit : ça s'effondre vers le coin (+x, +y)."""
        shape = self.shape
        if not shape.ruin:
            return shape.floors
        corner = (point.x / shape.width + point.y / shape.length) + 0.45  # de -0,55 à 1,45
        rough = 0.9 * noise.noise(Vector((point.x * 0.35, point.y * 0.35, shape.seed)))
        return min(shape.floors, max(self.whole, shape.floors - shape.ruin * max(0.0, corner) + rough))


def building(shape):
    """Toutes les pièces de l'immeuble."""
    b = Building(shape)
    for index, side in enumerate(b.sides()):
        _facade(b, index, side)
    _roofs(b)
    if shape.escape:
        _fire_escape(b, b.sides()[1])
    if shape.interior:
        _shop_floors(b)
    return [b.quads.build("immeuble"), *_greenery(b)]


# --- Façades -----------------------------------------------------------------------------------

def _facade(b, index, side):
    origin, along, out, length = side
    b.quads.face(_rect(side, 0, length, -FOUNDATION_M, 0), out, b.walls[0])
    bays = max(2, round(length / b.shape.bay))
    step = length / bays
    for floor in range(b.shape.floors):
        for i in range(bays):
            height = b.standing(origin + along * step * (i + 0.5)) - floor
            if height >= 0.95:
                _bay(b, side, index, floor, i, step)
            elif height > 0.12:
                _stub(b, side, floor, i, step, height)
    _bands(b, side, bays, step)


def _rect(side, u0, u1, v0, v1, d=0.0):
    """Rectangle de la façade, `d` mètres en avant du mur."""
    origin, along, out, _ = side
    return [origin + along * u + UP * v + out * d for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]


def _bay(b, side, index, floor, i, step):
    """Une travée d'un étage : le mur autour de l'ouverture, ses tableaux, sa fenêtre."""
    z0, z1 = b.level(floor), b.level(floor + 1)
    shop = floor == 0 and (index == 0 or index == 2 and not b.shape.interior)
    hollow = floor >= b.whole or floor == 0 and b.shape.interior  # on voit à travers
    if shop:
        half, low, high = step * 0.39, z0 + (0.95 if b.shape.interior else 0.45), z0 + 3.1
        if index == 0 and i == 1:
            half, low = step * 0.26, z0 + (SHOP_FLOOR_M if b.shape.interior else 0.05)  # la porte
    else:
        half, low = b.shape.window[0] / 2, z0 + 0.95
        high = min(z1 - 0.4, low + b.shape.window[1])
    left, middle = i * step, (i + 0.5) * step
    hole = (middle - half, middle + half, low, high)
    tone = b.walls[_stain(side, middle, z0, b.shape.seed)]
    _wall_around(b, side, (left, left + step, z0, z1), hole, 0.0, side[2], tone)
    _reveals(b, side, hole)
    if hollow:  # étage éventré ou boutique : on voit le dedans du mur, et le ciel par la fenêtre
        _wall_around(b, side, (left, left + step, z0, z1), hole, -WALL_M, -side[2], b.inside)
        _ends(b, side, left, step, z0, z1)
        if floor == 0 and not (index == 0 and i == 1):
            _shards(b, side, hole)
    else:
        _window(b, side, hole, shop)
    if not (b.shape.interior and shop and i == 1):  # rien en travers de la porte ouverte
        _dress_window(b, side, hole, shop, floor)


def _stain(side, u, z, seed):
    """Taches d'humidité : trois tons de mur, par grandes plages."""
    at = side[0] + side[1] * u
    n = noise.noise(Vector((at.x * 0.13, at.y * 0.13, z * 0.16 + seed)))
    return 0 if n < -0.18 else 2 if n > 0.2 else 1


def _wall_around(b, side, cell, hole, d, normal, material):
    u0, u1, v0, v1 = cell
    a0, a1, w0, w1 = hole
    for rect in ((u0, u1, v0, w0), (u0, u1, w1, v1), (u0, a0, w0, w1), (a1, u1, w0, w1)):
        if rect[1] - rect[0] > 0.01 and rect[3] - rect[2] > 0.01:
            b.quads.face(_rect(side, *rect, d), normal, material)


def _reveals(b, side, hole):
    """Épaisseur du mur dans l'ouverture."""
    origin, along, out, _ = side
    a0, a1, w0, w1 = hole
    at = lambda u, v, d: origin + along * u + UP * v + out * d  # noqa: E731
    for (p, q, normal) in (((a0, w0), (a1, w0), UP), ((a0, w1), (a1, w1), -UP), ((a0, w0), (a0, w1), along),
                           ((a1, w0), (a1, w1), -along)):
        b.quads.face((at(*p, 0), at(*q, 0), at(*q, -WALL_M), at(*p, -WALL_M)), normal, b.walls[0])


def _ends(b, side, left, step, z0, z1):
    """Tranche du mur, visible là où la travée voisine est tombée."""
    origin, along, out, _ = side
    for u, way in ((left, -1), (left + step, 1)):
        corner = [origin + along * u + UP * v + out * d for v, d in ((z0, 0), (z1, 0), (z1, -WALL_M), (z0, -WALL_M))]
        b.quads.face(corner, along * way, b.inside)
    top = [origin + along * u + UP * z1 + out * d for u, d in ((left, 0), (left + step, 0), (left + step, -WALL_M), (left, -WALL_M))]
    b.quads.face(top, UP, b.inside)


def _window(b, side, hole, shop):
    """Fond sombre, et selon le hasard : vitre entière, éclats de verre ou planches."""
    a0, a1, w0, w1 = hole
    b.quads.face(_rect(side, a0, a1, w0, w1, -WALL_M), side[2], b.dark)
    luck = b.rng.random()
    if luck < 0.30:
        b.quads.face(_rect(side, a0, a1, w0, w1, -0.22), side[2], b.glass)
    elif luck < 0.60:
        _shards(b, side, hole)
    elif luck < 0.72 and not shop:
        for k in range(3):
            v = w0 + (w1 - w0) * (0.2 + 0.3 * k)
            b.quads.box(_middle(side, (a0 + a1) / 2, v, -0.10), _tilted(side, b.rng.uniform(-0.12, 0.12)),
                        (a1 - a0 + 0.1, 0.24, 0.05), b.frame)


def _shards(b, side, hole):
    """Trois éclats restés dans le cadre."""
    a0, a1, w0, w1 = hole
    width, height = a1 - a0, w1 - w0
    at = lambda u, v: _middle(side, a0 + u * width, w0 + v * height, -0.22)  # noqa: E731
    k = b.rng.uniform(0.25, 0.7)
    for corner in (((0, 0), (0.75, 0), (0, k)), ((1, 1), (1, 1 - k), (0.35, 1)), ((1, 0), (1, k * 0.6), (0.6, 0))):
        b.quads.face([at(*p) for p in corner], side[2], b.glass)


def _middle(side, u, v, d):
    return side[0] + side[1] * u + UP * v + side[2] * d


def _tilted(side, angle):
    """Axes d'une planche posée de travers contre la façade."""
    along, out = side[1], side[2]
    a = along * math.cos(angle) + UP * math.sin(angle)
    return a, out.cross(a), out


def _dress_window(b, side, hole, shop, floor):
    """Appui, linteau et croisée ; bandeau d'enseigne au-dessus des vitrines."""
    a0, a1, w0, w1 = hole
    axes, center = (side[1], side[2], UP), (a0 + a1) / 2
    if not shop:
        b.quads.box(_middle(side, center, w0 - 0.07, 0.06), axes, (a1 - a0 + 0.35, 0.26, 0.14), b.trim)
        b.quads.box(_middle(side, center, w1 + 0.12, 0.04), axes, (a1 - a0 + 0.35, 0.16, 0.24), b.trim)
    if b.rng.random() < 0.7:
        b.quads.box(_middle(side, center, (w0 + w1) / 2, -0.18), axes, (0.08, 0.08, w1 - w0), b.frame)
        b.quads.box(_middle(side, center, w0 + (w1 - w0) * 0.58, -0.18), axes, (a1 - a0, 0.08, 0.08), b.frame)
    if b.shape.balconies and not shop and 0 < floor < b.whole and side[2].x:
        _balcony(b, side, center, w0 - 0.85)


def _balcony(b, side, u, v):
    axes = (side[1], side[2], UP)
    b.quads.box(_middle(side, u, v, 0.55), axes, (2.7, 1.1, 0.16), b.trim)
    b.quads.box(_middle(side, u, v + 0.5, 1.06), axes, (2.7, 0.07, 0.85), b.walls[2])
    for end in (-1.31, 1.31):
        b.quads.box(_middle(side, u + end, v + 0.5, 0.55), axes, (0.07, 1.05, 0.85), b.walls[0])


def _stub(b, side, floor, i, step, height):
    """Pan de mur rompu : bord en biais."""
    z0 = b.level(floor)
    left, right = i * step, (i + 1) * step
    tops = [z0 + FLOOR_M * min(1, max(0.05, height + b.rng.uniform(-0.35, 0.35))) for _ in range(3)]
    line = list(zip((left, left + step * b.rng.uniform(0.3, 0.7), right), tops))
    for d, normal, material in ((0, side[2], b.walls[1]), (-WALL_M, -side[2], b.inside)):
        b.quads.face([_middle(side, left, z0, d), _middle(side, right, z0, d),
                      *[_middle(side, u, v, d) for u, v in reversed(line)]], normal, material)
    for (u, v), (u2, v2) in zip(line, line[1:]):
        b.quads.face([_middle(side, u, v, 0), _middle(side, u2, v2, 0), _middle(side, u2, v2, -WALL_M),
                      _middle(side, u, v, -WALL_M)], UP, b.inside)


def _bands(b, side, bays, step):
    """Bandeau au-dessus du rez-de-chaussée et corniche, là où le mur tient encore."""
    axes = (side[1], side[2], UP)
    for floor, reach, thick in ((1, 0.35, 0.40), (b.shape.floors, 0.55, 0.45)):
        for i in range(bays):
            if b.standing(side[0] + side[1] * step * (i + 0.5)) >= floor - 0.05:
                b.quads.box(_middle(side, (i + 0.5) * step, b.level(floor) - thick / 2, reach / 2), axes,
                            (step + (reach * 2 if i in (0, bays - 1) else 0) * 0.5, reach, thick), b.trim)


# --- Planchers et toit -------------------------------------------------------------------------

def _roofs(b):
    """Toit au-dessus des étages intacts, puis les morceaux de planchers qui tiennent encore."""
    size_x, size_y = (b.shape.width - 0.1) / _slab_count(b.shape.width), (b.shape.length - 0.1) / _slab_count(b.shape.length)
    for x, y in _slab_centers(b):
        for floor in range(b.whole, _top_floor(b, x, y) + 1):
            b.quads.box((x, y, b.level(floor) - 0.15), (Vector((1, 0, 0)), Vector((0, 1, 0)), UP), (size_x, size_y, 0.3),
                        b.walls[0] if b.rng.random() < 0.8 else b.inside)


def _shop_floors(b):
    """Carrelage de la boutique et son plafond."""
    size = (b.shape.width - 0.1, b.shape.length - 0.1)
    axes = (Vector((1, 0, 0)), Vector((0, 1, 0)), UP)
    b.quads.box((0, 0, SHOP_FLOOR_M - 0.15), axes, (*size, 0.30), flat_material("carrelage", (0.72, 0.66, 0.55)))
    b.quads.box((0, 0, b.level(1) - 0.10), axes, (*size, 0.20), b.walls[2])


def _slab_count(length):
    return round(length / SLAB_M)


def _slab_centers(b):
    """Centres des dalles, sur toute l'emprise."""
    nx, ny = _slab_count(b.shape.width), _slab_count(b.shape.length)
    return [(((i + 0.5) / nx - 0.5) * b.shape.width, ((j + 0.5) / ny - 0.5) * b.shape.length)
            for i in range(nx) for j in range(ny)]


def _top_floor(b, x, y):
    """Dernier plancher encore en place à cet endroit."""
    return max(b.whole, min(b.shape.floors, int(b.standing(Vector((x, y, 0))) - 0.12)))


def _fire_escape(b, side):
    """Escalier de secours en acier rouillé : un palier par étage, volées en zigzag."""
    u, half = side[3] * 0.36, 1.9
    axes = (side[1], side[2], UP)
    for floor in range(1, max(2, b.whole)):
        z = b.level(floor) + 0.05
        b.quads.box(_middle(side, u, z, 0.75), axes, (half * 2, 1.4, 0.07), b.rust)
        for height in (0.55, 1.05):
            b.quads.beam(_middle(side, u - half, z + height, 1.42), _middle(side, u + half, z + height, 1.42), 0.05, b.rust)
            for end in (-half, half):
                b.quads.beam(_middle(side, u + end, z + height, 0.05), _middle(side, u + end, z + height, 1.42), 0.05, b.rust)
        for k in range(6):
            post = u - half + k * half * 2 / 5
            b.quads.beam(_middle(side, post, z, 1.42), _middle(side, post, z + 1.05, 1.42), 0.045, b.rust)
        _flight(b, side, u, half * (0.75 if floor % 2 else -0.75), z, b.level(floor - 1) if floor > 1 else 1.6)


def _flight(b, side, u, reach, top, bottom):
    """Volée qui descend du palier vers l'étage du dessous."""
    for d in (0.45, 1.05):
        b.quads.beam(_middle(side, u + reach, top, d), _middle(side, u - reach, bottom, d), 0.09, b.rust)
    steps = 9
    for k in range(1, steps):
        t = k / steps
        b.quads.box(_middle(side, u + reach * (1 - 2 * t), top + (bottom - top) * t, 0.75), (side[1], side[2], UP),
                    (0.26, 0.6, 0.04), b.rust)


# --- Végétation --------------------------------------------------------------------------------

def _greenery(b):
    greens = shades("lierre", (0.12, 0.27, 0.10), (0.56, 0.71, 0.24))
    cards = []
    for index, side in enumerate(b.sides()):
        cards += _ivy(b, side, index, len(greens))
    parts = [leaf_cards("lierre", cards, greens)] if cards else []
    return parts + _roof_bushes(b, greens)


def _ivy(b, side, index, count):
    """Nappes de lierre : elles montent du sol et pendent du sommet, plus maigres au milieu."""
    leaf, length = b.shape.ivy_leaf, side[3]
    top = b.level(b.whole + 1)
    cards = []
    for _ in range(int(length * top * b.shape.ivy * 9.0 / leaf)):
        u, v = b.rng.uniform(0, length), b.rng.uniform(0, top)
        at = side[0] + side[1] * u
        if v > b.level(b.whole) and b.standing(at) < b.whole + 0.9:
            continue
        streak = noise.noise(Vector((u * 0.28, v * 0.05, index * 9 + b.shape.seed)))
        edge = abs(2 * v / top - 1)
        if streak + 0.45 * edge - 0.38 + 0.62 * b.shape.ivy < b.rng.uniform(0, 0.16):
            continue
        if b.shape.interior and index == 0 and v < GROUND_M + 1.6:
            continue  # la vitrine et l'enseigne restent lisibles
        cards.append(_ivy_leaf(b, side, u, v, leaf, 0.45 + 0.9 * streak, count))
    return cards


def _ivy_leaf(b, side, u, v, size, light, count):
    out = side[2]
    base = _middle(side, u, v, b.rng.uniform(0.06, 0.30))
    fall = side[1] * b.rng.uniform(-0.6, 0.6) - UP + out * b.rng.uniform(0.05, 0.5)
    length = size * b.rng.uniform(0.7, 1.3)
    normal = (out + UP * 0.45 + side[1] * b.rng.uniform(-0.25, 0.25)).normalized()
    return {"base": base, "tip": base + fall.normalized() * length, "width": length * b.rng.uniform(0.38, 0.5),
            "normal": normal, "widest": 0.30, "shade": shade_at(light + b.rng.uniform(-0.2, 0.2), count)}


def _roof_bushes(b, greens):
    """Buissons qui ont pris sur le toit et les planchers rompus."""
    parts = []
    for i, (x, y) in enumerate(b.rng.sample(_slab_centers(b), 4)):
        floor = _top_floor(b, x, y)
        size = b.rng.uniform(1.0, 1.9)
        parts += clump(f"toit_{i}", (x, y, b.level(floor) + size * 0.35), (size, size, size * 0.7), greens, b.rng,
                       leaf=0.6, density=6.0, height_light=0.7)
    return parts
