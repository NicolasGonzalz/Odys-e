"""Les arènes des boss (docs/BOSS.md) : chacune se ferme à sa façon, pour qu'on ne traîne pas un boss à travers la carte.

- la Mère des marais : un cercle de racines autour de la clairière des serres, une brèche au couchant ;
- le fourgon U-12 : la place du centre de recrutement, close de barrières, une ouverture sur chaque rue ;
- la Sentinelle : le plateau devant la Grande Porte, l'enceinte dans le dos et des murs pare-balles pour s'abriter.
La cave du Décontamineur est un modèle d'un seul tenant (cave_decontamination.py) et la mine du Foreur une grotte
(world_layout.json, cave_shapes « mine »)."""
import math

from .noise import seeded_random
from .placement import Placement

ROOTS_M, ROOT_LONG_M, BREACH_DEG, BREACH_M = 43.0, 7.2, 198, 9.0
SQUARE_M, PANEL_M, GATE_M = 44.0, 6.05, 13.0
CENTRE_DEG, CENTRE_HALF_M = 270, 15.5          # le bâtiment tient lieu de barrière au nord
WALL_BACK_M, PORTE_SCALE, WALL_LONG_M, WALLS = 50.0, 1.2, 16.0, 4
PORTE_WIDE_M = 30.0 * PORTE_SCALE
# Autour de la Sentinelle : (élément, est, sud, cap). Assez espacés pour ses charges.
COVER = [("bloc_beton", -17, -6, 75), ("bloc_beton", 16, -9, 105), ("bloc_beton", -22, 14, 40), ("bloc_beton", 21, 13, 140), ("bloc_beton", -8, 25, 95),
         ("bloc_beton", 10, 27, 80), ("bloc_beton", -36, -8, 0), ("bloc_beton", 36, -4, 0), ("voiture_rouillee", -30, 28, 30), ("voiture_rouillee", 31, 26, 210),
         ("mirador", -43, -28, 60), ("mirador", 43, -28, 120), ("rocher_neige", -40, 14, 20), ("rocher_neige", 41, 12, 200), ("rocher_neige", -20, 40, 90)]
# Au pied du mur et dans la neige : tôles, briques, voiture (planche « La Grande Porte »).
RUBBLE = [("debris_neige", -30, -42, 20), ("debris_neige", -17, -40, 140), ("debris_neige", 19, -41, 60), ("debris_neige", 34, -43, 200), ("debris_neige", 47, -40, 310),
          ("debris_neige", -52, -41, 90), ("debris_neige", -9, 12, 250), ("debris_neige", 12, 16, 30), ("debris_neige", -27, -20, 170), ("debris_neige", 28, -22, 285),
          ("voiture_rouillee", 24, -39, 100), ("voiture_rouillee", -40, -40, 15), ("rocher_neige", -62, -40, 40), ("rocher_neige", 60, -41, 130)]
# Sur la place du fourgon : de quoi casser sa ligne de vue.
WRECKS = [("voiture_rouillee", -20, 8, 20), ("voiture_rouillee", 17, -12, 130), ("voiture_rouillee", 9, 22, 75), ("barriere_police", -12, -18, 65), ("barriere_police", 24, 9, 15),
          ("barriere_police", -26, -9, 100), ("barriere_police", -4, 30, 80), ("bidons", 14, 6, 0), ("bidons", -18, 22, 40), ("mirador", -37, 37, 315), ("mirador", 37, 37, 225)]


def dress_arenas(layout, terrain, seed):
    places = {place["id"]: place["pos"] for place in layout.places}
    bosses = {boss["id"]: boss.get("pos") for boss in layout.data["bosses"]}
    return [*_root_circle(places["centrale_gaia"], terrain, seeded_random(seed, "racines")), *_square(places["centre_recrutement"], terrain),
            *_porte(bosses["sentinelle_portes"], terrain)]


def _root_circle(center, terrain, rng):
    gap = math.degrees(BREACH_M / ROOTS_M)
    count = round(ROOTS_M * math.radians(360 - gap) / ROOT_LONG_M)
    placements = []
    for k in range(count):
        angle = BREACH_DEG + gap / 2 + (360 - gap) * (k + 0.5) / count
        size = rng.uniform(0.9, 1.15)
        placements.append(_around("racines_arene" if k % 2 else "racines_arene_b", center, ROOTS_M + rng.uniform(-0.4, 0.4), angle, angle, terrain, (1.0, 1.0, size)))
    return placements


def _square(center, terrain):
    count = round(2 * math.pi * SQUARE_M / PANEL_M)
    placements = []
    for k in range(count):
        angle = 360 * (k + 0.5) / count
        if _arc(angle, CENTRE_DEG) < CENTRE_HALF_M or any(_arc(angle, gate) < GATE_M / 2 for gate in (0, 90, 180)):
            continue
        placements.append(_around("barriere_police", center, SQUARE_M, angle, angle + 180, terrain))
    placements.append(_around("centre_recrutement", center, SQUARE_M + 6.5, CENTRE_DEG, CENTRE_DEG + 180, terrain))
    return placements + [_put(name, center[0] + east, center[1] + south, yaw, terrain) for name, east, south, yaw in WRECKS]


def _arc(angle, other):
    """Longueur d'arc (m) entre deux directions sur le bord de la place."""
    return math.radians(abs((angle - other + 180) % 360 - 180)) * SQUARE_M


def _porte(home, terrain):
    """La Grande Porte au nord de la Sentinelle, ses murs de part et d'autre, et les abris."""
    x, y = home[0], home[1] - WALL_BACK_M
    placements = [_put("grande_porte", x, y, 90, terrain, (PORTE_SCALE,) * 3)]
    for side in (-1, 1):
        for k in range(WALLS):
            element = "mur_enceinte" if (k + (side > 0)) % 2 == 0 else "mur_enceinte_nu"
            placements.append(_put(element, x + side * (PORTE_WIDE_M / 2 + WALL_LONG_M * (k + 0.5)), y, 90, terrain))
    return placements + [_put(name, home[0] + east, home[1] + south, yaw, terrain) for name, east, south, yaw in COVER + RUBBLE]


def _around(name, center, reach, angle, yaw, terrain, scale=(1.0, 1.0, 1.0)):
    turn = math.radians(angle)
    return _put(name, center[0] + math.cos(turn) * reach, center[1] + math.sin(turn) * reach, yaw, terrain, scale)


def _put(name, x, y, yaw, terrain, scale=(1.0, 1.0, 1.0)):
    return Placement(name, x, y, terrain.height(x, y), yaw % 360, scale)
