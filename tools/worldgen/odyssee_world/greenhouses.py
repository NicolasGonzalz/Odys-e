"""Les grandes serres de Gaïa, au cœur des Terres noyées : cinq serres en cercle, leurs pignons ouverts vers une
clairière où attend la Mère des marais, entourée de ses cocons (docs/ZONES.md, zone 3)."""
import math

from .noise import seeded_random
from .placement import Placement

RING_M = 64            # du centre de la clairière au centre d'une serre
ANGLES = (18, 90, 162, 234, 306)  # degrés, sens horaire depuis l'est ; on arrive par les intervalles
HALF_LONG_M, HALF_WIDE_M = 17, 8
# (élément, nombre, distance au centre de la clairière, tailles)
CLEARING = [("cocon", 16, (24, 40), (0.9, 1.3)), ("champignon_lumineux", 26, (20, 46), (0.8, 2.2)), ("plante_lumineuse", 18, (22, 46), (0.9, 1.6)),
            ("arbre_marais", 9, (88, 112), (0.9, 1.25)), ("plante_carnivore", 9, (84, 112), (0.9, 1.3)), ("futs_toxiques", 8, (84, 104), (1.0, 1.1)),
            ("cuve_chimique", 6, (86, 104), (1.0, 1.2)), ("gros_tuyau", 5, (90, 112), (1.0, 1.0)), ("panneau_danger", 6, (104, 118), (1.0, 1.0)),
            ("lys_lumineux", 24, (20, 110), (0.9, 1.6)), ("souche_geante", 3, (92, 112), (1.0, 1.3)),
            ("lames_rouges", 16, (22, 108), (0.8, 1.4)), ("racine_lianes", 6, (90, 108), (0.9, 1.25)), ("tas_pneus", 3, (92, 110), (1.0, 1.0))]
# Dans chaque serre : la jungle a pris la place des cultures.
INSIDE = [("plante_carnivore", 3, (0.8, 1.2)), ("champignon_lumineux", 6, (0.8, 1.8)), ("plante_lumineuse", 6, (0.9, 1.5)),
          ("fougere", 9, (1.0, 1.7)), ("lys_lumineux", 6, (0.9, 1.5)), ("buisson", 3, (0.8, 1.1)), ("cocon", 2, (0.9, 1.1)),
          ("lames_rouges", 5, (0.9, 1.5))]
AISLE_M = 2.2          # l'allée centrale reste libre
COLLAPSED, FALLEN_M = 2, 6.0  # cette serre a perdu son plancher : la cave du Décontamineur est dessous
STAIR_FROM_M, STAIR_TO_M, STAIR_HALF_M = 16, 34, 6  # l'escalier qui en remonte, dehors, dans l'axe de la serre


def dress_greenhouses(place, terrain, seed):
    x, y = place["pos"]
    placements = []
    for index, angle in enumerate(ANGLES):
        turn = math.radians(angle)
        gx, gy = x + math.cos(turn) * RING_M, y + math.sin(turn) * RING_M
        placements.append(_put("serre_gaia", gx, gy, terrain, angle, 1.0))
        jungle = _jungle(gx, gy, turn, terrain, seeded_random(seed, "serre", index))
        placements += [plant for plant in jungle if index != COLLAPSED or abs(_local(plant, gx, gy, turn)[0]) > FALLEN_M]
    clearing = _clearing(x, y, terrain, seeded_random(seed, "clairiere"))
    return placements + [item for item in clearing if not _on_stair(item, x, y)]


def _on_stair(item, x, y):
    turn = math.radians(ANGLES[COLLAPSED])
    along, across = _local(item, x + math.cos(turn) * RING_M, y + math.sin(turn) * RING_M, turn)
    return STAIR_FROM_M < along < STAIR_TO_M and abs(across) < STAIR_HALF_M


def _local(item, gx, gy, turn):
    """(le long de la serre, en travers) depuis son centre."""
    dx, dy = item.x - gx, item.y - gy
    return dx * math.cos(turn) + dy * math.sin(turn), dy * math.cos(turn) - dx * math.sin(turn)


def _jungle(gx, gy, turn, terrain, rng):
    """Des plantes de part et d'autre de l'allée."""
    placements = []
    for name, count, sizes in INSIDE:
        for _ in range(count):
            along = rng.uniform(-HALF_LONG_M + 2, HALF_LONG_M - 2)
            across = rng.uniform(AISLE_M, HALF_WIDE_M - 1.3) * rng.choice((-1, 1))
            px = gx + math.cos(turn) * along - math.sin(turn) * across
            py = gy + math.sin(turn) * along + math.cos(turn) * across
            placements.append(_put(name, px, py, terrain, rng.uniform(0, 360), rng.uniform(*sizes)))
    return placements


def _clearing(x, y, terrain, rng):
    placements = []
    for name, count, (near, far), sizes in CLEARING:
        for k in range(count):
            angle = (k + rng.uniform(-0.35, 0.35)) * 2 * math.pi / count
            reach = rng.uniform(near, far)
            placements.append(_put(name, x + math.cos(angle) * reach, y + math.sin(angle) * reach, terrain, rng.uniform(0, 360), rng.uniform(*sizes)))
    return placements


def _put(name, x, y, terrain, yaw, size):
    return Placement(name, x, y, terrain.height(x, y), yaw, (size, size, size))
