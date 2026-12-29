"""Un pan de la muraille qui enferme la zone 5 : des racines énormes, dressées et tressées, hérissées d'épines, le lierre dans
les trous, des champignons qui luisent. 11 m de long (selon y), 10 m de haut, posé bout à bout (odyssee_world/scatter.py)."""
import random

from mathutils import Vector

from lowpoly.grand_bunker.colors import palette
from lowpoly.grand_bunker.growth import ivy, root, shelf_fungus
from lowpoly.materials import flat_material
from lowpoly.shapes import cone

CENTERED = False
OUTLINE = False
VIEW = (1.0, 0.5, 0.35)
HALF, HIGH = 5.5, 10.0


def build(seed=51):
    rng, colors = random.Random(seed), palette()
    barks = [flat_material("muraille_sombre", (0.23, 0.17, 0.14)), flat_material("muraille_claire", (0.33, 0.25, 0.18))]
    parts = _standing(barks, rng) + _woven(barks, rng)
    for k in range(4):
        way = 1 if k % 2 else -1
        parts += shelf_fungus(f"polypore_{k}", (way * 1.35, -4.2 + 2.8 * k, rng.uniform(1.2, 4.0)), (way, 0, 0), 1.6, colors, rng)
    clumps = [((way * 0.9, y, z), (way, 0, 0), 1.7, 4.5, 170) for way, y, z in ((1, -3.6, 7.6), (1, 0.6, 8.6), (1, 4.2, 6.6), (-1, -2.4, 8.4), (-1, 2.2, 7.0), (-1, 5.0, 8.2))]
    return parts + [ivy("lierre_muraille", clumps, rng)]


def _standing(barks, rng):
    """Les troncs : serrés, chacun penché vers son voisin, la pointe recourbée."""
    parts = []
    for k in range(9):
        y, x = -HALF + 0.6 + 1.25 * k, 0.75 * (-1) ** k + rng.uniform(-0.2, 0.2)
        lean, tall = rng.uniform(-1.6, 1.6), HIGH * rng.uniform(0.78, 1.08)
        path = [(x * 1.5, y, -1.4), (x, y + lean * 0.2, tall * 0.3), (x * 0.4, y + lean * 0.7, tall * 0.65), (-x * 0.6, y + lean * 1.1, tall * 0.92), (-x * 1.9, y + lean * 1.7, tall)]
        parts.append(root(f"tronc_{k}", path, rng.uniform(0.72, 0.95), barks[k % 2], rng))
        parts += _thorns(k, path, rng)
    return parts


def _woven(barks, rng):
    """Les racines couchées passent devant puis derrière les troncs, d'un pan à l'autre."""
    parts = []
    for k in range(6):
        z = 0.8 + 1.35 * k
        path = [(1.25 * (-1) ** (k + j), -HALF - 0.6 + 2.44 * j, z + (rng.uniform(-0.7, 0.7) if 0 < j < 5 else 0.0)) for j in range(6)]
        parts.append(root(f"tresse_{k}", path if k % 2 else path[::-1], 0.62 - 0.03 * k, barks[(k + 1) % 2], rng))
    return parts


def _thorns(index, path, rng):
    pale, parts = flat_material("epine", (0.62, 0.52, 0.42)), []
    for k in range(3):
        a, b = Vector(path[1 + k % 3]), Vector(path[2 + k % 3])
        side = Vector((rng.choice((-1, 1)), rng.uniform(-0.3, 0.3), rng.uniform(0.1, 0.6))).normalized()
        long = rng.uniform(0.9, 1.4)
        thorn = cone(f"epine_{index}_{k}", 0.18, long, pale, vertices=5, location=a.lerp(b, rng.uniform(0.0, 0.5)) + side * (0.35 + long * 0.4))
        thorn.rotation_euler = side.to_track_quat("Z", "Y").to_euler()
        parts.append(thorn)
    return parts
