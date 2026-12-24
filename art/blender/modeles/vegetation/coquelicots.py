"""Coquelicots : corolles rouges en coupe sur de fines tiges velues, quelques boutons penchés.

Hauteur ~0,6 m. Pas de contour : dessinés par milliers, en nappes dans la plaine.
"""
import math

from mathutils import Vector

from lowpoly.leaves import leaves
from lowpoly.materials import flat_material
from lowpoly.shapes import blob

OUTLINE = False
HEADS = [  # (pied, hauteur, rayon de la fleur)
    ((0.0, 0.03), 0.58, 0.085), ((0.22, 0.08), 0.46, 0.075), ((-0.19, 0.14), 0.52, 0.08),
    ((0.10, -0.21), 0.42, 0.07), ((-0.22, -0.13), 0.36, 0.065),
]


def build():
    stems, petals, hearts = [], [], []
    for i, ((x, y), height, radius) in enumerate(HEADS):
        foot, head = Vector((x, y, 0)), Vector((x * 1.3, y * 1.3, height))
        stems += [(foot, head, 0.010), *_foliage(foot, i * 1.7)]
        petals += _cup(head, radius, i * 0.6)
        hearts.append(blob(f"coeur_{i}", radius * 0.28, flat_material("coeur", (0.08, 0.06, 0.07)), subdivisions=0,
                           location=head + Vector((0, 0, 0.018))))
    return [leaves("tiges", stems, flat_material("tige", (0.36, 0.48, 0.24))),
            leaves("petales", petals, flat_material("petale", (0.88, 0.16, 0.08))), *hearts]


def _foliage(foot, turn):
    """Feuilles découpées au pied."""
    blades = []
    for k in range(3):
        a = turn + k * 2.1
        blades.append((foot, foot + Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 0.13)), 0.022))
    return blades


def _cup(head, radius, turn):
    """Cinq larges pétales qui forment une coupe ouverte."""
    blades = []
    for k in range(5):
        a = turn + 2 * math.pi * k / 5
        out = Vector((math.cos(a), math.sin(a), 0.55))
        blades.append((head, head + out * radius, radius * 0.95))
    return blades
