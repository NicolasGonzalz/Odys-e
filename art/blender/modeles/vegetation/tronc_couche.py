"""Tronc couché : arbre tombé avec sa souche arrachée, écorce à deux tons, coupe cassée claire, une
branche morte dressée, mousse à même l'écorce et champignons sur le flanc.

Forêts et lisières. Longueur ~6 m.
"""
import math
import random

from lowpoly.finish import outward_normals
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import shade_variants, two_tone
from lowpoly.shapes import cone, cylinder

BARK, BARK_DARK = (0.38, 0.26, 0.16), (0.24, 0.16, 0.10)
MOSS = (0.31, 0.39, 0.19)


def build():
    return [_trunk(), *_broken_end(), *_roots(), *_branches(), *_mushrooms()]


def _bark(piece, seed):
    outward_normals(piece)  # avant de trier les faces claires et sombres
    return two_tone(piece, BARK, BARK_DARK, "ecorce", dark_side=(0, 0, -1), threshold=0.2, spread=0.14, seed=seed)


def _trunk():
    """Le fût, un peu tordu, en tranches courtes : la mousse y fait des plaques sur le dessus."""
    rng = random.Random(3)
    points, radii = [], []
    for i in range(13):
        x = -2.7 + i * 0.45
        points.append((x, 0.07 * math.sin(x * 1.3), 0.34 - 0.005 * i + rng.uniform(-0.015, 0.015)))
        radii.append(0.38 - 0.010 * i + rng.uniform(-0.02, 0.02))
    trunk = _bark(tube("tronc", points, radii, flat_material("bois"), sides=9), 3)
    first = len(trunk.data.materials)
    for material in shade_variants("mousse_ecorce", MOSS, 0.16, 2):
        trunk.data.materials.append(material)
    for face in trunk.data.polygons:
        patch = min(abs(face.center.x - x) for x in (-1.5, 0.6, 1.7))
        if face.normal.z > 0.35 and patch < rng.uniform(0.3, 0.75):
            face.material_index = first + rng.randrange(2)
    return trunk


def _broken_end():
    """Bout cassé : bois clair et longues échardes."""
    wood, rng = flat_material("bois_clair"), random.Random(6)
    parts = [cylinder("coupe", 0.24, 0.05, wood, vertices=9, location=(2.71, -0.03, 0.29), rotation_deg=(0, 90, 0))]
    for i in range(7):
        angle, length = i * 0.9, rng.uniform(0.2, 0.45)
        parts.append(cone(f"echarde_{i}", 0.06, length, wood, vertices=4, rotation_deg=(0, 90, 0),
                          location=(2.7 + length / 2, 0.15 * math.cos(angle) - 0.03, 0.29 + 0.15 * math.sin(angle))))
    return parts


def _roots():
    """Racines arrachées en étoile au pied de l'arbre."""
    rng, parts = random.Random(8), []
    for i in range(7):
        angle, reach = i * 0.9 + rng.uniform(-0.2, 0.2), rng.uniform(0.5, 0.8)
        y, z = math.cos(angle), math.sin(angle)
        points = [(-2.5, y * 0.2, 0.36 + z * 0.2), (-2.8, y * reach * 0.6, max(0.06, 0.36 + z * reach * 0.6)),
                  (-3.0 - rng.uniform(0, 0.15), y * reach, max(0.03, 0.36 + z * reach))]
        parts.append(_bark(tube(f"racine_{i}", points, [0.17, 0.09, 0.025], flat_material("bois"), sides=5), i))
    return parts


def _branches():
    dead = flat_material("bois_sombre")
    return [tube("branche", [(1.1, 0.1, 0.5), (1.5, 0.35, 1.1), (1.55, 0.5, 1.65)], [0.1, 0.06, 0.02], dead, sides=5),
            tube("rameau", [(1.42, 0.3, 0.98), (1.75, 0.25, 1.35)], [0.045, 0.015], dead, sides=4),
            tube("chicot", [(-0.6, -0.2, 0.45), (-0.7, -0.6, 0.72)], [0.09, 0.05], dead, sides=5)]


def _mushrooms():
    """Polypores en étagères sur le flanc."""
    cap = flat_material("polypore", (0.72, 0.56, 0.36))
    return [cylinder(f"polypore_{i}", radius, 0.05, cap, vertices=7, radius_top=radius * 0.6, location=(x, -0.36, z))
            for i, (x, z, radius) in enumerate(((0.05, 0.36, 0.15), (0.32, 0.45, 0.12), (0.2, 0.24, 0.1)))]
