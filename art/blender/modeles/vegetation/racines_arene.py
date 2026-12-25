"""Un pan du cercle de racines de la Mère des marais : des racines grosses comme des troncs sortent du sol, se
croisent et replongent, hérissées d'épines ; des spores luisent dans les creux. 7,5 m de long (selon y), 6 à 8 m de haut.

Mis bout à bout en cercle par tools/worldgen/odyssee_world/arenas.py. Référence : art/concepts/ambiances/zones-1-3-5-lieux.jpeg.
"""
import math
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import blob, cone

CENTERED = False
OUTLINE = False
VIEW = (1.0, 0.5, 0.35)
SEED = 21
# (y de sortie, y de retour, hauteur, avancée vers le dehors, rayon)
ARCHES = [(-3.9, 1.6, 6.8, 0.7, 0.62), (3.9, -1.4, 7.6, -0.5, 0.66), (-2.4, 3.6, 4.4, -0.8, 0.50), (2.6, -3.6, 3.6, 0.9, 0.46), (-0.6, 4.0, 2.4, 0.3, 0.42),
          (0.8, -4.0, 2.0, -0.4, 0.40)]


def build(seed=SEED, arches=ARCHES, horn=1):
    rng = random.Random(seed)
    barks = [flat_material("racine_mere", (0.25, 0.17, 0.17)), flat_material("racine_mere_claire", (0.34, 0.24, 0.21))]
    parts = []
    for i, arch in enumerate(arches):
        path, radii = _arch(arch, rng)
        parts.append(tube(f"racine_{i}", path, radii, barks[i % 2], sides=7))
        parts += _thorns(i, path, radii, rng)
    parts.append(_horn(barks[1], horn))
    return parts + _spores(rng)


def _arch(arch, rng):
    """Une racine qui sort de terre, monte de travers et replonge."""
    start, end, height, out, radius = arch
    path, radii = [], []
    for k in range(10):
        t = k / 9
        rise = math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.8
        path.append(Vector((out * math.sin(math.pi * t) + rng.uniform(-0.22, 0.22), start + (end - start) * t + rng.uniform(-0.25, 0.25), rise * height - 0.9)))
        radii.append(radius * (1.15 - 0.55 * t) * rng.uniform(0.92, 1.08))
    return path, radii


def _thorns(index, path, radii, rng):
    """Des épines pâles, plantées vers l'extérieur de la courbe."""
    pale, parts = flat_material("epine", (0.62, 0.52, 0.42)), []
    for k in range(2, 8):
        side = Vector((rng.choice((-1, 1)), rng.uniform(-0.4, 0.4), rng.uniform(0.2, 1.0))).normalized()
        length = rng.uniform(0.5, 0.95)
        thorn = cone(f"epine_{index}_{k}", 0.13, length, pale, vertices=5, location=path[k] + side * (radii[k] + length * 0.38))
        thorn.rotation_euler = side.to_track_quat("Z", "Y").to_euler()
        parts.append(thorn)
    return parts


def _horn(bark, way):
    """Une racine morte qui se dresse seule et se recourbe vers le centre de l'arène."""
    path = [(0.3, way * 0.6, -0.8), (0.6, way * 0.9, 2.2), (0.5, way * 1.4, 5.0), (-0.4, way * 1.7, 7.2), (-2.0, way * 1.6, 8.2), (-3.2, way * 1.4, 7.8)]
    return tube("corne", path, [0.75, 0.62, 0.46, 0.32, 0.18, 0.05], bark, sides=7)


def _spores(rng):
    glow = flat_material("spore_verte", (0.35, 1.0, 0.50), emission=1.1)
    return [blob(f"spore_{k}", rng.uniform(0.12, 0.24), glow, subdivisions=1, location=(rng.uniform(-0.9, 0.9), rng.uniform(-3.2, 3.2), rng.uniform(0.3, 3.4)))
            for k in range(9)]
