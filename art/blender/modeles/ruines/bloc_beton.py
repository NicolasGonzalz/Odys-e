"""Mur pare-balles ébréché : de quoi s'abriter de la rafale de la Sentinelle. 5,2 m de long (selon y), 2,9 m de haut."""
import random

from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.5, 0.35)
AXES = ((1, 0, 0), (0, 1, 0), UP)
TOPS = [1.5, 2.6, 2.9, 2.7, 2.9, 2.2, 1.9]


def build():
    rng, quads = random.Random(4), Quads()
    wall = [flat_material("beton_bloc", (0.50, 0.52, 0.56)), flat_material("beton_bloc_sombre", (0.44, 0.46, 0.51))]
    dark, rust = flat_material("beton_casse", (0.60, 0.60, 0.61)), flat_material("rouille", (0.50, 0.27, 0.16))
    snow, yellow = flat_material("neige", (0.90, 0.94, 0.99)), flat_material("danger_jaune", (0.76, 0.54, 0.16))
    step = 5.2 / (len(TOPS) - 1)
    for k, (a, b) in enumerate(zip(TOPS, TOPS[1:])):
        y0, y1 = -2.6 + step * k, -2.6 + step * (k + 1)
        for side in (-1, 1):
            quads.face([(side * 0.55, y0, -0.3), (side * 0.55, y1, -0.3), (side * 0.38, y1, b), (side * 0.38, y0, a)], Vector((side, 0, 0.1)), wall[k % 2])
        slope = Vector((0, a - b, step)).normalized()
        quads.face([(-0.38, y0, a), (0.38, y0, a), (0.38, y1, b), (-0.38, y1, b)], slope, snow if abs(a - b) < 0.5 else dark)
    quads.face([(-0.55, -2.6, -0.3), (0.55, -2.6, -0.3), (0.38, -2.6, TOPS[0]), (-0.38, -2.6, TOPS[0])], Vector((0, -1, 0)), dark)
    quads.face([(-0.55, 2.6, -0.3), (0.55, 2.6, -0.3), (0.38, 2.6, TOPS[-1]), (-0.38, 2.6, TOPS[-1])], Vector((0, 1, 0)), dark)
    for side in (-1, 1):
        quads.box((side * 0.485, 0.4, 1.05), AXES, (0.05, 3.4, 0.34), yellow)
        quads.face([(side * 0.5, -2.6, 0.55), (side * 0.5, 2.6, 0.35), (side * 1.7, 2.6, -0.25), (side * 1.9, -2.6, -0.25)], Vector((side, 0, 1.4)).normalized(), snow)
    for y, lean in ((-2.2, 0.35), (-1.9, -0.2), (2.3, 0.3)):
        quads.beam((0, y, 1.4), (lean, y + rng.uniform(-0.2, 0.2), 2.6), 0.05, rust)
    return [quads.build("bloc")]
