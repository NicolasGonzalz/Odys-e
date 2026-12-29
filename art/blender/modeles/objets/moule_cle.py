"""Le moule de la Grande Clé : un bloc de pierre cerclé de planches, l'empreinte du disque en creux."""
import math
import random

from mathutils import Vector

from lowpoly.gate_key import OUTER, STEP_DEG, TOOTH
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

ICON = True
VIEW = (0.7, -0.6, 0.9)
WIDE, HIGH, DEEP = 0.46, 0.10, 0.035
AXES = ((1, 0, 0), (0, 1, 0), UP)


def build():
    quads = Quads()
    stone, dark, wood, iron = (flat_material(f"moule_{n}", c) for n, c in (("pierre", (0.56, 0.52, 0.47)), ("creux", (0.33, 0.29, 0.26)), ("bois", (0.50, 0.36, 0.23)), ("fer", (0.30, 0.31, 0.34))))
    _block(quads, stone, dark)
    for way in (-1, 1):
        quads.box((0, way * (WIDE / 2 + 0.014), HIGH / 2), AXES, (WIDE + 0.10, 0.028, HIGH + 0.012), wood)
        quads.box((way * (WIDE / 2 + 0.014), 0, HIGH / 2), AXES, (0.028, WIDE, HIGH + 0.012), wood)
        for x in (-0.15, 0.15):
            quads.box((x, way * (WIDE / 2 + 0.03), HIGH / 2), AXES, (0.03, 0.008, HIGH * 0.7), iron)
    return [quads.build_solid("moule")]


def _block(quads, stone, dark):
    """Le dessus percé du disque cranté : le pourtour rayonne jusqu'au bord carré, le fond est plus bas."""
    count, half, low = round(360 / STEP_DEG), WIDE / 2, HIGH - DEEP
    def ring(k, radius, z):
        turn = math.radians(k * STEP_DEG)
        return Vector((math.cos(turn) * radius, math.sin(turn) * radius, z))
    def edge(k):
        turn = math.radians(k * STEP_DEG)
        reach = half / max(abs(math.cos(turn)), abs(math.sin(turn)))
        return ring(k, reach, HIGH)
    for k in range(count):
        radius = OUTER + (TOOTH if k % 2 else 0)
        quads.face([ring(k, radius, HIGH), edge(k), edge(k + 1), ring(k + 1, radius, HIGH)], UP, stone)
        inward = -(ring(k, 1, 0) + ring(k + 1, 1, 0)).normalized()
        quads.face([ring(k, radius, low), ring(k + 1, radius, low), ring(k + 1, radius, HIGH), ring(k, radius, HIGH)], inward, dark)
        quads.face([ring(k, 0.055, low), ring(k, radius, low), ring(k + 1, radius, low), ring(k + 1, 0.055, low)], UP, dark)
        quads.face([ring(k, 0.055, low), ring(k + 1, 0.055, low), ring(k + 1, 0.055, HIGH), ring(k, 0.055, HIGH)], -inward, stone)
        quads.face([ring(k, 0.0, HIGH), ring(k, 0.055, HIGH), ring(k + 1, 0.055, HIGH)], UP, stone)
        if k % 2:
            along = (ring(k + 1, 1, 0) - ring(k, 1, 0)).normalized()
            for side, normal in ((k, along), (k + 1, -along)):
                quads.face([ring(side, OUTER, low), ring(side, radius, low), ring(side, radius, HIGH), ring(side, OUTER, HIGH)], normal, dark)
    quads.face([(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)], -UP, stone)
