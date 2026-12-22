"""Cocon de Gaïa : une gousse végétale à taille d'homme, dressée entre des racines, fermée par de
longues feuilles qui se recouvrent. Une lueur verte passe par la fente ; on y devine une silhouette.
Pris pour une plante ou une tombe dans la zone 1 (docs/ZONES.md). Hauteur ~2,1 m.
"""
import math
import random

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import shade_variants
from lowpoly.shapes import blob, cone

HUSK, ROOT = (0.27, 0.36, 0.20), (0.30, 0.23, 0.15)


def build():
    return [*_heart(), *_husk(), *_roots(), *_sprouts()]


def _heart():
    """L'intérieur lumineux et la silhouette sombre, recroquevillée, vue par la fente (+x)."""
    glow = flat_material("seve_lumineuse", (0.42, 0.85, 0.48), emission=1.0)
    shadow = flat_material("silhouette", (0.10, 0.20, 0.13))
    return [blob("seve", 0.42, glow, subdivisions=2, scale=(0.95, 0.95, 2.0), location=(0, 0, 1.05)),
            blob("tete", 0.12, shadow, scale=(0.6, 1, 1.15), location=(0.36, 0, 1.42)),
            blob("corps", 0.15, shadow, scale=(0.5, 0.95, 1.9), location=(0.37, 0.02, 1.0))]


def _husk():
    """Feuilles-écailles tout autour, sauf devant : bandes courbes du pied à la pointe."""
    greens = shade_variants("ecorce_cocon", HUSK, 0.18, 4)
    rng, parts = random.Random(4), []
    for i in range(11):
        angle = math.radians(46 + i * 26.8)  # la fente reste ouverte vers +x
        lean = rng.uniform(-0.12, 0.12)
        points = []
        for z, radius in ((0.0, 0.26), (0.4, 0.42), (0.95, 0.5), (1.45, 0.42), (1.85, 0.22), (2.1 + rng.uniform(-0.05, 0.1), 0.05)):
            turn = angle + lean * z
            points.append((math.cos(turn) * radius, math.sin(turn) * radius, z))
        parts.append(tube(f"ecaille_{i}", points, [0.09, 0.15, 0.17, 0.15, 0.09, 0.02], greens[i % 4], sides=5))
    return parts


def _roots():
    bark, parts = shade_variants("racine", ROOT, 0.15, 3), []
    rng = random.Random(9)
    for i in range(8):
        angle = math.radians(i * 45 + rng.uniform(-14, 14))
        reach, points = rng.uniform(0.8, 1.2), []
        for t, z in ((0.25, 0.4), (0.5, 0.16), (0.8, 0.08), (1.0, -0.05)):
            bend = angle + (t - 0.25) * rng.uniform(-0.5, 0.5)
            points.append((math.cos(bend) * reach * t, math.sin(bend) * reach * t, z))
        parts.append(tube(f"racine_{i}", points, [0.12, 0.1, 0.06, 0.02], bark[i % 3], sides=5))
    return parts


def _sprouts():
    """Jeunes pousses et quelques bulbes qui luisent entre les racines."""
    rng, parts = random.Random(12), []
    greens = shade_variants("pousse", (0.33, 0.45, 0.22), 0.15, 3)
    glow = flat_material("seve_lumineuse", (0.42, 0.85, 0.48), emission=1.0)
    for i in range(12):
        angle, reach = rng.uniform(0, 2 * math.pi), rng.uniform(0.7, 1.2)
        at = (math.cos(angle) * reach, math.sin(angle) * reach)
        height = rng.uniform(0.18, 0.35)
        parts.append(cone(f"pousse_{i}", 0.05, height, greens[i % 3], vertices=4, location=(*at, height / 2),
                          rotation_deg=(rng.uniform(-20, 20), rng.uniform(-20, 20), 0)))
        if i % 3 == 0:
            parts.append(blob(f"bulbe_{i}", 0.06, glow, location=(at[0] * 0.85, at[1] * 0.85, 0.1)))
    return parts
