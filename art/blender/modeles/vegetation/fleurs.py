"""Massif de fleurs des champs : marguerites, boutons d'or et campanules, tiges un peu courbes,
feuilles au pied.

Hauteur ~0,5 m. Pas de contour : dessiné par milliers.
"""
import math

from mathutils import Vector

from lowpoly.leaves import leaves
from lowpoly.materials import flat_material
from lowpoly.shapes import blob

OUTLINE = False
WHITE, YELLOW, VIOLET = (0.90, 0.88, 0.80), (0.90, 0.72, 0.20), (0.52, 0.38, 0.72)
FLOWERS = [  # (pied, hauteur, couleur, nombre de pétales, rayon)
    ((0.02, 0.0), 0.50, WHITE, 7, 0.085),
    ((0.20, 0.10), 0.38, YELLOW, 5, 0.06),
    ((-0.17, 0.15), 0.45, VIOLET, 5, 0.07),
    ((0.08, -0.20), 0.34, WHITE, 7, 0.075),
    ((-0.20, -0.12), 0.36, YELLOW, 5, 0.06),
    ((0.24, -0.10), 0.29, VIOLET, 5, 0.06),
]


def build():
    stems, petals, hearts = [], {WHITE: [], YELLOW: [], VIOLET: []}, []
    for i, ((x, y), height, color, count, radius) in enumerate(FLOWERS):
        head = Vector((x * 1.25, y * 1.25, height))
        stems += _stem(Vector((x, y, 0)), head, turn=i * 1.9)
        petals[color] += _corolla(head, count, radius)
        hearts.append(blob(f"coeur_{i}", radius * 0.34, flat_material("coeur", (0.72, 0.50, 0.14)), subdivisions=0,
                           scale=(1, 1, 0.7), location=head + Vector((0, 0, 0.012))))
    green = flat_material("tige", (0.31, 0.45, 0.20))
    corollas = [leaves(f"petales_{k}", blades, flat_material(f"petales_{k}", color))
                for k, (color, blades) in enumerate(petals.items())]
    return [leaves("tiges", stems, green), *corollas, *hearts]


def _stem(foot, head, turn):
    """Une tige fine et deux feuilles allongées au pied."""
    blades = [(foot, head, 0.012)]
    for way in (0, 2.6):
        out = Vector((math.cos(turn + way), math.sin(turn + way), 0))
        blades.append((foot, foot + out * 0.13 + Vector((0, 0, 0.12)), 0.024))
    return blades


def _corolla(head, count, radius):
    """Pétales en étoile, un peu relevés."""
    blades = []
    for k in range(count):
        angle = 2 * math.pi * k / count
        out = Vector((math.cos(angle), math.sin(angle), 0.28))
        blades.append((head, head + out * radius, radius * 0.36))
    return blades
