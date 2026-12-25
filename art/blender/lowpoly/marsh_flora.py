"""Pièces communes de la flore de Gaïa (zone 3) : grandes feuilles pliées en rosette, tiges courbes."""
import math

from mathutils import Vector

from .leaves import leaves
from .organic import tube


def polar(angle, reach, height=0.0):
    return Vector((math.cos(angle) * reach, math.sin(angle) * reach, height))


def rosette(name, count, reach, height, width, material, turn=0.0):
    """Feuilles en deux lames qui montent puis retombent, tout autour du pied."""
    blades = []
    for i in range(count):
        angle = turn + i * 2 * math.pi / count + 0.25 * math.sin(i * 5.1)
        long = reach * (0.82 + 0.18 * math.sin(i * 3.7))
        bend, tip = polar(angle, long * 0.55, height), polar(angle, long, height * 0.55)
        blades += [(polar(angle, 0.03), bend + (bend - polar(angle, 0.03)) * 0.12, width), (bend - (tip - bend) * 0.25, tip, width * 0.85)]
    return leaves(name, blades, material)


def stem(name, foot, top, radius, material, lean=0.12):
    middle = foot.lerp(top, 0.5) + Vector((lean, lean * 0.5, 0))
    return tube(name, [foot, middle, top], [radius, radius * 0.8, radius * 0.55], material, sides=5)
