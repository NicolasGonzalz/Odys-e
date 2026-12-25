"""Pont effondré de la route de la ville : deux culées, deux piles et deux travées encore debout ;
la travée du milieu s'est cassée en deux et ses moitiés pendent en V jusque dans l'eau. On traverse
encore à pied, en descendant une dalle et en remontant l'autre. Rambardes tordues, ferraille à nu,
barrages de chantier, une voiture arrêtée au bord du vide, lierre et mousse sourde.

Le long de x (l'axe de la route) : 42 m ; largeur 9 m. z = 0 est sous le lit de la rivière ;
l'eau est à WATER, la chaussée à DECK. Collisions : « pont_effondre » dans elements.json.
"""
import importlib.util
import math
import random
from pathlib import Path

from lowpoly.finish import posed
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.rock import rock
from lowpoly.shading import shade_variants, two_tone
from lowpoly.shapes import blob, box, cylinder

WATER, DECK = 3.5, 7.5
HALF_LENGTH, WIDTH = 21.0, 9.0
PIER_X = 7.5  # axe des piles (et charnière des dalles tombées)
THICK = 0.6
TIP_X, TIP_Z = 0.5, WATER + 0.15  # bout des dalles tombées : au ras de l'eau
CONCRETE, STAINED = (0.60, 0.59, 0.55), (0.42, 0.42, 0.38)
MOSS = (0.30, 0.37, 0.19)


def build():
    parts = []
    for side in (-1, 1):
        parts += [*_abutment(side), *_pier(side), *_span(side), *_fallen(side), *_barricade(side)]
    return [*parts, *_wreck(), *_rubble(), *_ivy()]


def _worn(piece, seed):
    return two_tone(piece, CONCRETE, STAINED, "beton_pont", dark_side=(0, 0, -1), threshold=0.2, spread=0.09, seed=seed)


# --- Ce qui tient debout ------------------------------------------------------------------------

def _abutment(side):
    """Culée : massif de béton dans la berge, murs en aile de chaque côté de la route."""
    x = side * (HALF_LENGTH - 1.75)
    parts = [_worn(box(f"culee_{side}", (3.5, WIDTH + 0.6, DECK - THICK), flat_material("pierre"),
                       location=(x, 0, (DECK - THICK) / 2)), 1)]
    for y in (-1, 1):
        parts.append(_worn(box(f"aile_{side}_{y}", (3.5, 0.5, DECK + 0.25), flat_material("pierre"),
                               location=(x, y * (WIDTH / 2 + 0.55), (DECK + 0.25) / 2)), 2 + y))
    return parts


def _pier(side):
    """Pile : trois colonnes sur une semelle, un chevêtre au-dessus, une ligne d'eau verdie."""
    x = side * PIER_X
    stone = flat_material("pierre")
    parts = [_worn(box(f"chevetre_{side}", (1.6, WIDTH - 0.6, 0.8), stone, location=(x, 0, DECK - THICK - 0.4)), 5),
             _worn(box(f"semelle_{side}", (2.2, WIDTH, 0.9), stone, location=(x, 0, 0.45)), 6)]
    height = DECK - THICK - 0.8
    for y in (-3.0, 0.0, 3.0):
        parts.append(_worn(cylinder(f"colonne_{side}_{y}", 0.5, height, stone, vertices=10, location=(x, y, height / 2)), 7))
        parts.append(cylinder(f"ligne_eau_{side}_{y}", 0.525, 0.5, flat_material("algues", (0.25, 0.31, 0.19)),
                              vertices=10, location=(x, y, WATER + 0.1)))
    return parts


def _span(side):
    """Travée debout, de la culée à la pile : dalle, enrobé, trottoirs, rambardes."""
    inner, outer = PIER_X, HALF_LENGTH
    middle, length = side * (inner + outer) / 2, outer - inner
    parts = [_worn(box(f"travee_{side}", (length, WIDTH, THICK), flat_material("pierre"),
                       location=(middle, 0, DECK - THICK / 2)), 8)]
    for y in (-3.2, -1.1, 1.1, 3.2):  # poutres sous la dalle
        parts.append(_worn(box(f"poutre_{side}_{y}", (length - 3.5, 0.45, 0.7), flat_material("pierre"),
                               location=(middle - side * 1.5, y, DECK - THICK - 0.35)), 9))
    return parts + _road(f"debout_{side}", middle, length, DECK) + _railing(side, inner, outer)


def _road(name, x, length, top):
    """Enrobé usé, ligne centrale en pointillé, trottoirs, fissures. Posé sur une dalle à plat."""
    rng = random.Random(name)
    asphalt = shade_variants("enrobe", (0.27, 0.27, 0.26), 0.12, 3)
    line = flat_material("ligne_blanche", (0.68, 0.67, 0.60))
    crack = flat_material("fente", (0.14, 0.14, 0.13))
    parts = []
    pieces = max(2, round(length / 2.2))
    step = length / pieces
    for i in range(pieces):
        px = x - length / 2 + step * (i + 0.5)
        parts.append(box(f"enrobe_{name}_{i}", (step, 6.6, 0.05), asphalt[rng.randrange(3)], location=(px, 0, top + 0.025)))
        if i % 2 == 0:
            parts.append(box(f"ligne_{name}_{i}", (step * 0.8, 0.14, 0.02), line, location=(px, 0, top + 0.055)))
        parts.append(box(f"fissure_{name}_{i}", (rng.uniform(1.0, 2.4), 0.05, 0.02), crack,
                         location=(px, rng.uniform(-2.5, 2.5), top + 0.052), rotation_deg=(0, 0, rng.uniform(0, 180))))
    for y in (-1, 1):
        parts.append(_worn(box(f"trottoir_{name}_{y}", (length, 1.2, 0.2), flat_material("pierre"),
                               location=(x, y * 3.9, top + 0.1)), 10))
    return parts


def _railing(side, inner, outer):
    """Garde-corps d'acier, rouillé ; les derniers mètres côté vide sont tordus vers l'eau."""
    steel, rust = flat_material("acier_pont", (0.36, 0.39, 0.38)), flat_material("rouille")
    parts = []
    for y in (-1, 1):
        edge = y * (WIDTH / 2 - 0.15)
        for k in range(6):
            x = side * (inner + 1.2 + k * (outer - inner - 1.6) / 5)
            parts.append(box(f"poteau_{side}_{y}_{k}", (0.12, 0.12, 1.15), rust if k % 3 == 1 else steel,
                             location=(x, edge, DECK + 0.57), rotation_deg=(y * (6 if k == 0 else 0), 0, 0)))
        for z in (0.6, 1.1):
            parts.append(tube(f"lisse_{side}_{y}_{z}",
                              [(side * (outer - 0.1), edge, DECK + z), (side * (inner + 2.5), edge, DECK + z),
                               (side * (inner + 0.6), edge + y * 0.15, DECK + z - 0.1),
                               (side * (inner - 0.8), edge + y * 0.5, DECK + z - 0.8)],
                              [0.05, 0.05, 0.05, 0.04], steel if z > 1 else rust, sides=5))
    return parts


# --- La travée tombée ---------------------------------------------------------------------------

def _fallen(side):
    """Demi-travée qui pend de sa pile jusqu'à l'eau : construite à plat, puis basculée."""
    run, drop = PIER_X - TIP_X, DECK - TIP_Z
    length, angle = math.hypot(run, drop), math.degrees(math.atan2(drop, run))
    parts = [_worn(box(f"dalle_{side}", (length, WIDTH - 0.3, THICK), flat_material("pierre"),
                       location=(length / 2, 0, -THICK / 2)), 12 + side)]
    parts += _road(f"tombe_{side}", length / 2, length, 0.0)
    parts += _broken_edge(side, length)
    # Repère local : x = 0 à la charnière, +x vers le bas de la pente.
    return posed(posed(parts, (0, angle, 0), (0, 0, 0)), (0, 0, 180 if side > 0 else 0), (side * PIER_X, 0, DECK))


def _broken_edge(side, length):
    """Bord cassé : blocs de travers et fers à béton qui dépassent."""
    rng = random.Random(40 + side)
    rust, parts = flat_material("rouille"), []
    for i in range(7):
        y = -3.7 + i * 1.23
        parts.append(_worn(box(f"eclat_{side}_{i}", (rng.uniform(0.3, 0.9), 1.1, THICK * 0.8), flat_material("pierre"),
                               location=(length + rng.uniform(-0.1, 0.1), y, -THICK / 2),
                               rotation_deg=(rng.uniform(-8, 8), rng.uniform(-6, 10), rng.uniform(-14, 14))), 20 + i))
    for i in range(9):
        y, reach = -3.9 + i * 0.97, rng.uniform(0.5, 1.3)
        parts.append(tube(f"fer_{side}_{i}", [(length - 0.2, y, -0.3), (length + reach * 0.6, y, -0.25),
                                              (length + reach, y + rng.uniform(-0.3, 0.3), rng.uniform(-0.2, 0.5))],
                          [0.025, 0.025, 0.02], rust, sides=4))
    return parts


# --- Ce qui traîne ------------------------------------------------------------------------------

def _barricade(side):
    """Barrière de chantier rayée à l'entrée du pont ; elle laisse passer un piéton."""
    red, white = flat_material("rouge_chantier", (0.60, 0.20, 0.15)), flat_material("blanc_chantier", (0.76, 0.74, 0.67))
    parts, x, y0 = [], side * 19.0, side * 1.4
    for z in (0.65, 1.05):
        for k in range(6):
            parts.append(box(f"barriere_{side}_{z}_{k}", (0.07, 0.6, 0.25), red if k % 2 else white,
                             location=(x, y0 - 1.5 + k * 0.6, DECK + z)))
    for y in (-1.3, 1.3):
        parts.append(box(f"entretoise_{side}_{y}", (0.5, 0.07, 0.07), flat_material("metal_sombre"), location=(x, y0 + y, DECK + 0.6)))
        for lean in (-18, 18):
            parts.append(box(f"pied_{side}_{y}_{lean}", (0.07, 0.07, 1.3), flat_material("metal_sombre"),
                             location=(x + lean / 90, y0 + y, DECK + 0.65), rotation_deg=(0, -lean, 0)))
    return parts


def _wreck():
    """Une voiture jaune arrêtée de travers, juste avant la cassure."""
    path = Path(__file__).with_name("voiture_jaune.py")
    spec = importlib.util.spec_from_file_location("voiture_jaune", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return posed(module.build(), (0, 0, 168), (11.0, -1.6, DECK + 0.03))


def _rubble():
    """Blocs de béton au pied des piles et sous les dalles, à fleur d'eau. Chaque bloc a son
    pendant, tourné d'un demi-tour : l'emprise du modèle reste centrée sur son pivot, comme le
    supposent ses collisions."""
    rng = random.Random(17)
    stone = flat_material("gravats", (0.50, 0.49, 0.45))
    parts = []
    for i in range(8):
        size = (rng.uniform(0.6, 1.3), rng.uniform(0.6, 1.2), rng.uniform(0.6, 1.1))
        at = (rng.uniform(1.0, 6.5), rng.choice((-1, 1)) * rng.uniform(4.6, 6.2), rng.uniform(2.6, 3.5))
        for turn in (0, 180):
            piece = rock(f"bloc_{i}_{turn}", size, stone, count=12, base=0.8, facets=0.2, seed=i)
            piece.location = at
            heap = rock(f"tas_{i}_{turn}", (size[0] * 1.5, size[1] * 1.5, at[2] * 0.62), stone, count=12, base=0.8, facets=0.2, seed=50 + i)
            heap.location = (at[0], at[1], at[2] / 2)  # le tas noyé qui le porte
            parts += posed([piece, heap], (0, 0, turn), (0, 0, 0))
    return parts


def _ivy():
    """Lierre qui pend des bords, coussins de mousse plats sur les trottoirs."""
    rng = random.Random(23)
    leaves = shade_variants("lierre", (0.24, 0.36, 0.17), 0.2, 3)
    moss = shade_variants("mousse_pont", MOSS, 0.15, 2)
    parts = []
    for i in range(14):
        side, y = rng.choice((-1, 1)), rng.choice((-1, 1))
        x, drop = side * rng.uniform(8.5, 20.0), rng.uniform(0.6, 2.2)
        for k in range(int(drop / 0.28)):
            parts.append(blob(f"lierre_{i}_{k}", rng.uniform(0.2, 0.34) * (1 - k * 0.07), leaves[rng.randrange(3)],
                              scale=(1.1, 0.4, 0.9), location=(x + rng.uniform(-0.08, 0.08), y * (WIDTH / 2 + 0.06),
                                                              DECK + 0.1 - k * 0.28)))
    for i in range(16):
        side, y = rng.choice((-1, 1)), rng.choice((-1, 1))
        parts.append(blob(f"mousse_{i}", rng.uniform(0.25, 0.55), moss[i % 2], scale=(1.5, 0.8, 0.07),
                          location=(side * rng.uniform(8.0, 19.8), y * rng.uniform(3.5, 4.2), DECK + 0.2)))
    return parts
