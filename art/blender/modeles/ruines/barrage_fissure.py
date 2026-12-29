"""Le barrage fissuré des Terres noyées : un mur de béton en travers de la rivière, crevé en son milieu. C'est sa rupture qui a
noyé la zone (docs/ZONES.md, zone 3). Contreforts, vannes rouillées, deux cabanes de vannes sur la crête, un escalier à chaque bout.

Long de y (90 m avec les escaliers), l'aval vers +x. z = 0 est sous le lit ; l'eau à WATER, les berges vers BANK, la crête à CREST.
Collisions : « barrage_fissure » dans elements.json."""
import random

from mathutils import Vector

from lowpoly.foliage import leaf_cards, shades
from lowpoly.hanging import hanging_vines, ivy_patch
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads
from lowpoly.rock import rock

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.45, 0.3)
WATER, BANK, CREST, END = 4.0, 7.0, 13.0, 32.0
AXES = ((1, 0, 0), (0, 1, 0), UP)
LEVELS = (0.0, 3.4, 4.8, 6.2, 8.2, 10.4, 13.0)
BREACH = {-1: (-5.0, -5.4, -7.2, -6.6, -8.4, -8.0, -10.0), 1: (5.2, 5.0, 6.0, 7.8, 7.4, 9.6, 10.6)}   # bord de la brèche à chaque niveau
FINS = (-29.5, -24.4, -17.6, -12.2, 13.0, 17.6, 24.4, 29.5)
CABINS = (-21.0, 21.0)
RUBBLE = ((3, -2.5, 3.0), (5.5, 2.4, 3.4), (9, -4.5, 3.2), (12, 3.0, 2.8), (1.0, 3.6, 2.4), (8.0, 7.0, 2.6), (15.0, -1.5, 2.4), (-2.5, -1.0, 2.2))
STEPS, RISE, RUN = 28, 0.25, 0.38


def downstream(z):
    """x de la face aval : droite en haut, elle s'évase vers le pied."""
    return 1.6 + max(0.0, 10.4 - z) * 0.42


def build():
    rng, quads, cards = random.Random(31), Quads(), []
    stone = _stone()
    for side in (-1, 1):
        _wall(quads, side, stone)
        _broken_edge(quads, side, stone, rng)
        _stairs(quads, side, stone)
        _railing(quads, side, rng)
    for y in FINS:
        _fin(quads, y, stone)
    for y in CABINS:
        _gate(quads, y)
        _cabin(quads, y, stone, ruined=y > 0)
    _cracks(quads, rng)
    greens = shades("liane_barrage", (0.08, 0.20, 0.12), (0.34, 0.50, 0.20))
    _green(quads, cards, rng, len(greens))
    return [quads.build("barrage"), leaf_cards("lianes", cards, greens), *_rubble()]


def _stone():
    """Du pied verdi par l'eau à la crête claire : un ton par niveau."""
    tones = ((0.23, 0.28, 0.20), (0.29, 0.33, 0.24), (0.38, 0.40, 0.33), (0.44, 0.45, 0.39), (0.49, 0.49, 0.44), (0.53, 0.53, 0.48))
    return [flat_material(f"beton_barrage_{k}", tone) for k, tone in enumerate(tones)]


def _wall(quads, side, stone):
    """Amont, aval et crête, du bout jusqu'au bord de la brèche."""
    for k in range(len(LEVELS) - 1):
        (z0, z1), (e0, e1) = LEVELS[k:k + 2], BREACH[side][k:k + 2]
        for x0, x1, out in ((downstream(z0), downstream(z1), 1), (-1.6, -1.6, -1)):
            normal = Vector((out, 0, 0.35 if x0 != x1 else 0)).normalized()
            quads.face([(x0, side * END, z0), (x0, e0, z0), (x1, e1, z1), (x1, side * END, z1)], normal, stone[k])
    edge = BREACH[side][-1]
    quads.box((0, (side * END + edge) / 2, CREST + 0.06), AXES, (3.5, abs(side * END - edge), 0.12), stone[4])
    quads.box((-0.2, side * (END + 0.02), CREST / 2), AXES, (6.0, 1.2, CREST), stone[3])


def _broken_edge(quads, side, stone, rng):
    """La cassure : béton sombre, blocs encore accrochés et fers à béton tordus."""
    core, rust = flat_material("beton_casse", (0.33, 0.32, 0.31)), flat_material("fer_beton", (0.42, 0.22, 0.13))
    for k in range(len(LEVELS) - 1):
        (z0, z1), (e0, e1) = LEVELS[k:k + 2], BREACH[side][k:k + 2]
        quads.face([(-1.6, e0, z0), (downstream(z0), e0, z0), (downstream(z1), e1, z1), (-1.6, e1, z1)], (0, -side, 0.1), core)
        y, z = (e0 + e1) / 2, (z0 + z1) / 2
        quads.box((rng.uniform(-0.8, 1.4), y + side * 0.2, z), _tilted(rng, 0.25), (rng.uniform(1.2, 2.2), 1.6, rng.uniform(0.7, 1.2)), core)
        for _ in range(4):
            root = Vector((rng.uniform(-1.2, downstream(z) - 0.4), y + side * 0.4, z + rng.uniform(-0.5, 0.5)))
            bend = root + Vector((rng.uniform(-0.2, 0.2), -side * rng.uniform(0.9, 1.5), rng.uniform(-0.2, 0.3)))
            quads.beam(root, bend, 0.06, rust)
            quads.beam(bend, bend + Vector((rng.uniform(-0.4, 0.4), -side * 0.4, rng.uniform(-0.8, 0.3))), 0.05, rust)


def _tilted(rng, amount):
    along = Vector((1, rng.uniform(-amount, amount), rng.uniform(-amount, amount))).normalized()
    side = UP.cross(along).normalized()
    return along, side, along.cross(side)


def _stairs(quads, side, stone):
    """De la crête à la berge, dans l'axe du mur."""
    for k in range(STEPS):
        top = CREST - RISE * (k + 1)
        quads.box((0, side * (END + 0.62 + RUN * (k + 0.5)), top / 2), AXES, (2.6, RUN, top), stone[3 + k % 2])
    low = END + 0.62 + RUN * STEPS
    for x in (-1.45, 1.45):
        top = [(x, side * (END + 0.5), CREST + 0.5), (x, side * low, CREST - RISE * STEPS + 0.5)]
        for out in (-1, 1):
            face = [Vector(p) + Vector((out * 0.16, 0, 0)) for p in (*top, (x, side * low, 0), (x, side * (END + 0.5), 0))]
            quads.face(face, (out, 0, 0), stone[2])
        a, b = (Vector(p) for p in top)
        wide = Vector((0.16, 0, 0))
        quads.face([a - wide, a + wide, b + wide, b - wide], (0, side * 0.55, 0.83), stone[5])
        quads.face([b - wide, b + wide, (x + 0.16, side * low, 0), (x - 0.16, side * low, 0)], (0, side, 0), stone[2])


def _railing(quads, side, rng):
    steel, rust = flat_material("acier_barrage", (0.33, 0.34, 0.35)), flat_material("rouille", (0.50, 0.27, 0.16))
    for x in (-1.6, 1.6):
        spots = [side * y for y in (31.5, 28.9, 26.3, 23.9, 20.9, 18.1, 15.6, 13.2, 11.6)]
        for k, (a, b) in enumerate(zip(spots, spots[1:])):
            if x > 0 and 17.5 < abs((a + b) / 2) < 24.2:
                continue                                   # la porte de la cabane des vannes
            quads.beam((x, a, CREST), (x, a, CREST + 1.15), 0.09, rust if k % 3 == 1 else steel)
            sag = -0.35 if k == len(spots) - 2 else 0.0    # au bord du vide, elle ploie
            for z in (0.6, 1.1):
                quads.beam((x, a, CREST + z), (x, b, CREST + z + sag), 0.07, steel if z > 1 else rust)
            if k == len(spots) - 2 or (x > 0 and k == 2):
                quads.beam((x, b, CREST), (x, b, CREST + 1.15 + sag), 0.09, rust)


def _fin(quads, y, stone):
    """Un contrefort : il porte la crête et file jusqu'au pied."""
    cabin = min(abs(y - c) for c in CABINS) < 4
    half, tones = 0.6, (stone[1], stone[3])
    for (z0, z1), tone in zip(((0.0, 5.4), (5.4, 11.8 if not cabin else 12.7)), tones):
        x0, x1 = _fin_x(z0, cabin), _fin_x(z1, cabin)
        for out in (-1, 1):
            quads.face([(1.0, y + out * half, z0), (x0, y + out * half, z0), (x1, y + out * half, z1), (1.0, y + out * half, z1)], (0, out, 0), tone)
        quads.face([(x0, y - half, z0), (x0, y + half, z0), (x1, y + half, z1), (x1, y - half, z1)], (1, 0, 0.4), tone)
    if not cabin:
        quads.face([(1.0, y - half, 11.8), (1.0, y + half, 11.8), (_fin_x(11.8, False), y + half, 11.8), (_fin_x(11.8, False), y - half, 11.8)], UP, stone[5])


def _fin_x(z, cabin):
    return 8.0 - z * (0.20 if cabin else 0.46)


def _gate(quads, y):
    """La vanne : un grand volet d'acier rouillé dans son cadre, entre deux contreforts, sa vis au-dessus."""
    frame, sheet, rust = flat_material("acier_barrage", (0.33, 0.34, 0.35)), flat_material("volet_vanne", (0.41, 0.26, 0.18)), flat_material("rouille", (0.50, 0.27, 0.16))
    x = downstream(4.0) + 0.55
    quads.box((x, y, 6.0), AXES, (0.3, 4.2, 5.0), sheet)
    for z in (4.0, 5.3, 6.6, 7.9):
        quads.box((x + 0.22, y, z), AXES, (0.2, 4.2, 0.3), rust)
    for out in (-1, 1):
        quads.box((x + 0.05, y + out * 2.3, 6.2), AXES, (0.6, 0.45, 6.6), frame)
        quads.beam((x, y + out * 1.1, 8.4), (x, y + out * 1.1, 12.8), 0.18, rust)
    quads.box((x + 0.05, y, 9.6), AXES, (0.62, 5.0, 0.45), frame)


def _cabin(quads, y, stone, ruined):
    """La cabane de manœuvre, en encorbellement au-dessus de la vanne ; celle de l'aval sud a perdu son toit."""
    wall, trim, dark = flat_material("mur_cabane", (0.47, 0.42, 0.36)), flat_material("bandeau", (0.60, 0.47, 0.20)), flat_material("machine", (0.24, 0.27, 0.29))
    x0, x1, floor = 1.75, 6.0, CREST + 0.12
    quads.box(((x0 + x1) / 2 - 0.1, y, CREST - 0.15), AXES, (x1 - x0 + 0.4, 6.4, 0.54), stone[2])
    high = (3.0, 1.7) if ruined else (3.0, 3.0)
    for out, tall in zip((-1, 1), high):
        quads.box(((x0 + x1) / 2, y + out * 3.0, floor + tall / 2), AXES, (x1 - x0, 0.25, tall), wall)
        quads.box((x0 + 0.12, y + out * 1.95, floor + tall / 2), AXES, (0.25, 1.85, tall), wall)
        quads.box((x0 - 0.03, y + out * 1.95, floor + 1.25), AXES, (0.06, 1.85, 0.3), trim)
    quads.box((x1 - 0.12, y, floor + 0.5), AXES, (0.25, 5.75, 1.0), wall)
    for out in (-1, 0, 1):
        tall = 1.0 - out * 0.4 if ruined else 1.42
        quads.box((x1 - 0.12, y + out * 1.9, floor + 0.99 + tall / 2), AXES, (0.2, 0.3, tall), wall)
    if not ruined:
        quads.box((x1 - 0.12, y, floor + 2.7), AXES, (0.25, 5.75, 0.6), wall)
        quads.box(((x0 + x1) / 2, y, floor + 3.12), AXES, (x1 - x0 + 0.7, 6.8, 0.24), stone[4])
    quads.box((5.1, y - 1.0, floor + 0.5), AXES, (0.9, 1.6, 1.0), dark)
    quads.box((5.2, y - 1.0, floor + 1.25), _pitched(), (0.6, 1.5, 0.5), trim)


def _pitched():
    along = Vector((0.8, 0, 0.6))
    return along, Vector((0, 1, 0)), along.cross(Vector((0, 1, 0)))


def _cracks(quads, rng):
    """Les fissures qui partent de la brèche : des éclairs sombres, plus fins en s'éloignant."""
    dark = flat_material("fissure_barrage", (0.13, 0.13, 0.12))
    for side in (-1, 1):
        for z, reach in ((5.4, 7), (7.4, 16), (9.4, 11), (11.4, 20)):
            y, width = _edge(side, z), 0.30
            while abs(y) < 9 + reach * 0.9 and width > 0.05:
                step, rise = rng.uniform(1.0, 1.9), rng.uniform(-0.8, 0.9)
                z2 = min(12.5, max(4.5, z + rise))
                for x_of, out in ((lambda h: downstream(h) + 0.03, 1), (lambda h: -1.63, -1)):
                    quads.face([(x_of(z - width), y, z - width), (x_of(z2 - width * 0.8), y + side * step, z2 - width * 0.8),
                                (x_of(z2 + width * 0.8), y + side * step, z2 + width * 0.8), (x_of(z + width), y, z + width)], (out, 0, 0.3), dark)
                y, z, width = y + side * step, z2, width * 0.82


def _edge(side, z):
    k = next(i for i in range(len(LEVELS) - 1) if z <= LEVELS[i + 1])
    t = (z - LEVELS[k]) / (LEVELS[k + 1] - LEVELS[k])
    return BREACH[side][k] * (1 - t) + BREACH[side][k + 1] * t


def _rubble():
    """Les morceaux du mur, emportés vers l'aval ; les plus gros affleurent."""
    tones = [flat_material(f"gravats_barrage_{k}", tone) for k, tone in enumerate(((0.33, 0.35, 0.29), (0.40, 0.41, 0.36)))]
    blocks = []
    for k, (x, y, size) in enumerate(RUBBLE):
        block = rock(f"bloc_{k}", (size * 0.85, size * 0.7, size * 0.8), tones[k % 2], count=14, base=0.85, facets=0.2, seed=60 + k)
        block.location = (x, y, -min(vertex.co.z for vertex in block.data.vertices))
        block.rotation_euler = (0, 0, k * 0.9)
        blocks.append(block)
    return blocks


def _green(quads, cards, rng, count):
    """Lianes qui tombent de la crête et des cabanes, lierre qui monte des berges."""
    stem = flat_material("tige_liane", (0.20, 0.24, 0.14))
    starts = []
    for _ in range(64):
        side = rng.choice((-1, 1))
        y, out = side * rng.uniform(11.5, 31), rng.choice((-1, 1))
        starts.append(((out * 1.74, y, CREST), (out, 0, 0)))
    starts += [((6.14, y + rng.uniform(-3, 3), CREST - 0.2), (1, 0, 0)) for y in CABINS for _ in range(8)]
    hanging_vines(quads, cards, starts, rng, stem, count, 5.0)
    spots = []
    for _ in range(1500):
        side, z = rng.choice((-1, 1)), rng.uniform(5.5, 12.8)
        y, out = side * (END - rng.expovariate(0.16)), rng.choice((-1, 1))
        if abs(y) > abs(_edge(side, z)) + 0.5 and rng.random() < 1.25 - z / 13:
            spots.append(((downstream(z) if out > 0 else -1.6, y, z), (out, 0, 0.1)))
    ivy_patch(cards, spots, rng, count)
