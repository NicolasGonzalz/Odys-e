"""La station de dispersion de Gaïa : c'est elle qui souffle encore les spores (docs/ZONES.md, zone 3). Une dalle, une tour de
dispersion à trois couronnes de buses, quatre cuves reliées par des tuyaux et le poste de commande où l'on entre.

26 m (selon x) sur 20 m, 21 m de haut. La façade du poste regarde vers +x. Collisions : « station_dispersion » dans elements.json."""
import math
import random

import bmesh
from mathutils import Vector

from lowpoly.foliage import leaf_cards, shades
from lowpoly.hanging import hanging_vines, ivy_patch
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.quads import UP, Quads
from lowpoly.shading import blotches
from lowpoly.shapes import cylinder

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.55, 0.3)
AXES = ((1, 0, 0), (0, 1, 0), UP)
SLAB = 0.4
TOWER = (-5.0, 0.0)
TANKS = ((-10.0, -6.5), (-5.0, -7.2), (-10.0, 6.5), (-5.0, 7.2))
ROOM = (7.0, 0.0, 7.0, 9.0, 3.2)      # x, y, longueur selon x, largeur selon y, hauteur
RINGS = ((8.6, 2.6), (13.0, 2.2), (17.4, 1.8))


def build():
    rng, quads, cards = random.Random(44), Quads(), []
    steel, rust = flat_material("acier_station", (0.36, 0.39, 0.41)), flat_material("rouille", (0.50, 0.27, 0.16))
    quads.box((0, 0, SLAB / 2 - 0.4), AXES, (26, 20, SLAB + 0.8), flat_material("dalle_station", (0.42, 0.43, 0.41)))
    for k in (1, 2):                                          # deux marches tout autour : le sol n'est pas plat
        quads.box((0, 0, SLAB / 2 - 0.4 - 0.125 * k), AXES, (26 + 0.9 * k, 20 + 0.9 * k, SLAB + 0.8 - 0.25 * k), flat_material("marche_station", (0.35, 0.37, 0.34)))
    _tower_frame(quads, steel, rust)
    _room(quads, rng)
    greens = shades("liane_station", (0.08, 0.20, 0.12), (0.34, 0.50, 0.20))
    _green(quads, cards, rng, len(greens))
    parts = [quads.build("station"), leaf_cards("lianes", cards, greens), _shaft(steel, rust)]
    for k, spot in enumerate(TANKS):
        parts += _tank(k, spot, rust)
    return parts + _nozzles() + _pipes(steel)


def _tower_frame(quads, steel, rust):
    """Quatre pieds inclinés, contreventés, autour de la colonne."""
    x, y = TOWER
    leg = lambda sx, sy, t: Vector((x + sx * (3.0 - 1.9 * t), y + sy * (3.0 - 1.9 * t), SLAB + 17.6 * t))  # noqa: E731
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for sx, sy in corners:
        quads.box((x + sx * 3.0, y + sy * 3.0, SLAB + 0.3), AXES, (1.0, 1.0, 0.6), flat_material("plot", (0.50, 0.50, 0.47)))
        quads.beam(leg(sx, sy, 0), leg(sx, sy, 1), 0.32, steel)
    for k in range(5):
        low, high = k / 5, (k + 1) / 5
        for a, b in zip(corners, corners[1:] + corners[:1]):
            quads.beam(leg(*a, high), leg(*b, high), 0.16, steel)
            if k or a[0] == b[0] == -1:                       # en bas, on passe entre les pieds
                quads.beam(leg(*a, low), leg(*b, high), 0.12, rust if k % 2 else steel)


def _finer(obj, cuts=4):
    """Des facettes assez petites pour que la rouille fasse des plaques, pas des panneaux entiers."""
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(mesh, edges=mesh.edges[:], cuts=cuts, use_grid_fill=True)
    bmesh.ops.triangulate(mesh, faces=mesh.faces[:])
    mesh.to_mesh(obj.data)
    mesh.free()
    return obj


def _shaft(steel, rust):
    x, y = TOWER
    column = tube("colonne", [(x, y, SLAB - 0.1), (x, y, 6), (x, y, 12), (x, y, 18.4), (x, y, 19.4), (x, y, 20.8)], [0.95, 0.9, 0.8, 0.7, 1.25, 1.05], steel, sides=12)
    return blotches(_finer(column), rust, count=26, radius=0.6, seed=4)


def _nozzles():
    """Trois couronnes de buses ; elles luisent encore et soufflent vers le bas."""
    x, y = TOWER
    dark, glow = flat_material("buse", (0.26, 0.25, 0.30)), flat_material("buse_lueur", (0.66, 0.95, 0.28), emission=1.6)
    parts = []
    for ring, (z, reach) in enumerate(RINGS):
        circle = [(x + math.cos(a) * reach, y + math.sin(a) * reach, z) for a in (k * math.pi / 6 for k in range(13))]
        parts.append(tube(f"couronne_{ring}", circle, [0.17] * 13, dark, sides=6))
        for k in range(6):
            a = (k + 0.5) * math.pi / 3
            out = Vector((math.cos(a), math.sin(a), 0))
            hub, rim = Vector((x, y, z)) + out * 0.6, Vector((x, y, z)) + out * (reach + 0.05)
            parts.append(tube(f"bras_{ring}_{k}", [hub, rim], [0.10, 0.10], dark, sides=5))
            mouth = rim + out * 0.75 + Vector((0, 0, -0.45))
            parts.append(tube(f"buse_{ring}_{k}", [rim - out * 0.05, rim + out * 0.4, mouth], [0.12, 0.14, 0.34], dark, sides=7))
            parts.append(tube(f"lueur_{ring}_{k}", [mouth - (out * 0.05), mouth + (mouth - rim).normalized() * 0.06], [0.24, 0.24], glow, sides=7))
    return parts


def _tank(index, spot, rust):
    """Une cuve debout, cerclée, sa jauge verte."""
    x, y = spot
    steel, dark = flat_material("tole_cuve", (0.55, 0.57, 0.56)), flat_material("tole_sombre", (0.33, 0.35, 0.38))
    tall = 6.4 if index % 2 else 5.2
    body = tube(f"cuve_{index}", [(x, y, SLAB - 0.1), (x, y, 2.4), (x, y, tall - 0.6), (x, y, tall), (x, y, tall + 0.25)], [1.8, 1.8, 1.8, 1.25, 0.4], steel, sides=14)
    parts = [blotches(_finer(body), rust, count=16, radius=0.55, seed=index)]
    for z in (0.7, 2.6, tall - 1.0):
        parts.append(tube(f"cerclage_{index}_{z}", [(x, y, z - 0.09), (x, y, z + 0.09)], [1.87, 1.87], dark, sides=14))
    parts.append(cylinder(f"trappe_{index}", 0.35, 0.5, dark, vertices=10, location=(x, y, tall + 0.35)))
    inward = -1 if y > 0 else 1
    parts.append(tube(f"jauge_{index}", [(x + 0.7, y + inward * 1.68, 1.1), (x + 0.7, y + inward * 1.68, 3.4)], [0.12, 0.12], flat_material("jauge_verte", (0.50, 0.95, 0.30), emission=1.3), sides=6))
    return parts


def _pipes(steel):
    """Des cuves à la colonne, puis de la colonne au poste, au-dessus des têtes."""
    x, y = TOWER
    parts = []
    for k, (tx, ty) in enumerate(TANKS):
        inward, z = (-1 if ty > 0 else 1), 3.6 + 0.5 * (k % 2)
        start = Vector((tx, ty + inward * 1.6, z))
        corner = Vector((x - (1.2 if tx < x - 1 else 0.0), ty + inward * 3.2, z))
        parts.append(tube(f"tuyau_{k}", [start, start.lerp(corner, 0.5), corner, Vector((x - (0.5 if tx < x - 1 else 0), y - inward * 0.6, z))], [0.24] * 4, steel, sides=8))
    parts.append(tube("tuyau_poste", [(x + 0.6, y, 3.0), (0.0, y, 3.0), (ROOM[0] - ROOM[2] / 2 + 0.05, y, 3.0)], [0.26] * 3, steel, sides=8))
    return parts


def _room(quads, rng):
    """Le poste de commande : béton sale, bandeau vitré crevé, porte sur +x, un pupitre et des armoires électriques."""
    x, y, long, wide, high = ROOM
    wall, trim = flat_material("mur_station", (0.52, 0.52, 0.48)), flat_material("bandeau_gaia", (0.28, 0.44, 0.30))
    glass, roof = flat_material("vitre_sale", (0.24, 0.36, 0.33)), flat_material("toit_station", (0.36, 0.37, 0.36))
    top = SLAB + high
    quads.box((x - long / 2, y, SLAB + high / 2), AXES, (0.3, wide, high), wall)
    for out in (-1, 1):
        edge = y + out * wide / 2
        quads.box((x, edge, SLAB + 0.55), AXES, (long - 0.32, 0.3, 1.1), wall)
        quads.box((x, edge, top - 0.45), AXES, (long - 0.32, 0.3, 0.9), wall)
        for k in range(4):
            quads.box((x - long / 2 + 0.6 + k * (long - 1.2) / 3, edge, SLAB + 1.7), AXES, (0.34, 0.26, 1.24), wall)
        quads.box((x - 1.0, edge, SLAB + 1.55), AXES, (1.6, 0.05, 0.9), glass)
        quads.box((x + long / 2, y + out * (wide / 4 + 0.35), SLAB + high / 2), AXES, (0.3, wide / 2 - 0.7 + 0.3, high), wall)
        quads.box((x + long / 2 + 0.17, y + out * (wide / 4 + 0.35), SLAB + 2.45), AXES, (0.06, wide / 2 - 0.7, 0.4), trim)
    quads.box((x + long / 2, y, top - 0.4), AXES, (0.28, 1.45, 0.8), wall)
    quads.box((x, y, top + 0.15), AXES, (long + 0.9, wide + 0.9, 0.3), roof)
    quads.box((x - 1.0, y + 1.5, top + 0.65), AXES, (1.8, 1.4, 0.75), flat_material("tole_sombre", (0.33, 0.35, 0.38)))
    _furniture(quads, x - long / 2 + 0.15, y)


def _furniture(quads, back, y):
    grey, dark, lit = flat_material("pupitre", (0.46, 0.48, 0.47)), flat_material("machine", (0.24, 0.25, 0.29)), flat_material("ecran_vert", (0.25, 0.95, 0.40), emission=1.2)
    quads.box((back + 0.6, y - 0.6, SLAB + 0.45), AXES, (1.0, 3.2, 0.9), grey)
    quads.box((back + 0.35, y - 0.6, SLAB + 1.3), AXES, (0.5, 3.2, 0.8), dark)
    for k in range(3):
        quads.box((back + 0.61, y - 1.6 + k * 1.0, SLAB + 1.35), AXES, (0.04, 0.7, 0.5), lit if k != 1 else grey)
    for k in range(3):
        quads.box((back + 0.4, y + 2.0 + k * 0.85, SLAB + 1.05), AXES, (0.7, 0.78, 2.1), grey if k % 2 else dark)


def _green(quads, cards, rng, count):
    x, y, long, wide, high = ROOM
    stem, top, edge = flat_material("tige_liane", (0.20, 0.24, 0.14)), SLAB + high + 0.1, wide / 2 + 0.47
    starts = [((x + rng.uniform(-3.6, 3.6), out * edge, top), (0, out, 0)) for out in (-1, 1) for _ in range(11)]
    starts += [((x + long / 2 + 0.47, s * rng.uniform(1.2, 4.2), top), (1, 0, 0)) for s in (-1, 1) for _ in range(5)]
    hanging_vines(quads, cards, starts, rng, stem, count, 2.2)
    spots = []
    for _ in range(420):
        out, z = rng.choice((-1, 1)), rng.uniform(0.3, 3.4)
        spots.append(((x + rng.uniform(-3.4, 0.4), out * (wide / 2 + 0.15), z), (0, out, 0.1)))
    for tx, ty in TANKS[1:3]:
        for _ in range(260):
            a = rng.gauss(0.8, 0.7)
            spots.append(((tx + math.cos(a) * 1.85, ty + math.sin(a) * 1.85, rng.uniform(0.3, 4.4)), (math.cos(a), math.sin(a), 0.1)))
    ivy_patch(cards, spots, rng, count)
