"""Le socle de la Grande Porte : un pupitre de béton et d'acier, l'empreinte crantée où poser la Grande Clé. Face à +x."""
import math

from mathutils import Vector

from lowpoly.gate_key import OUTER, STEP_DEG, TOOTH
from lowpoly.grand_bunker.colors import palette
from lowpoly.quads import UP, Quads

OUTLINE = False
VIEW = (1.0, 0.5, 0.6)
AXES = ((1, 0, 0), (0, 1, 0), UP)
LEAN = math.radians(50)                       # le plateau penche vers qui le regarde
FACE = Vector((math.sin(LEAN), 0, math.cos(LEAN)))
DOWN = Vector((math.cos(LEAN), 0, -math.sin(LEAN)))
SIDE = Vector((0, 1, 0))
CENTER = Vector((0.10, 0, 1.22))              # comme quest_props.gd (KEY_AT)
GROW = 1.6                                    # la clé y est à cette échelle


def build():
    c, quads = palette(), Quads()
    quads.box((0, 0, 0.12), AXES, (1.1, 1.3, 0.24), c["wall"][0])
    quads.box((-0.05, 0, 0.6), AXES, (0.6, 0.85, 0.8), c["wall"][2])
    for way in (-1, 1):
        quads.box((-0.05, way * 0.44, 0.6), AXES, (0.66, 0.06, 0.84), c["iron"])
    quads.box(CENTER - FACE * 0.13, (FACE, SIDE, DOWN), (0.14, 0.96, 0.96), c["iron"])
    _print(quads, c)
    for k, tone in enumerate(("amber", "gaia", "azure")):                                # les trois voyants des trois morceaux
        turn = math.radians(90 + 120 * k)
        quads.box(CENTER + SIDE * math.cos(turn) * 0.40 - DOWN * math.sin(turn) * 0.40, (FACE, SIDE, DOWN), (0.05, 0.08, 0.08), c[tone])
    quads.box((0.255, 0, 0.42), AXES, (0.03, 0.5, 0.16), c["yellow"])
    for way in (-1, 1):
        quads.beam((-0.32, way * 0.25, 0.9), (-0.42, way * 0.25, 0.1), 0.09, c["black"])
    return [quads.build("socle")]


def _print(quads, c):
    """L'empreinte : le plateau percé du disque cranté, son fond plus bas."""
    count, half, deep = round(360 / STEP_DEG), 0.48, 0.05
    def ring(k, radius, lift):
        turn = math.radians(k * STEP_DEG)
        return CENTER + SIDE * math.cos(turn) * radius * GROW - DOWN * math.sin(turn) * radius * GROW + FACE * lift
    def edge(k):
        turn = math.radians(k * STEP_DEG)
        reach = half / max(abs(math.cos(turn)), abs(math.sin(turn)))
        return CENTER + SIDE * math.cos(turn) * reach - DOWN * math.sin(turn) * reach
    for k in range(count):
        radius = OUTER + 0.004 + (TOOTH if k % 2 else 0)
        quads.face([ring(k, radius, 0), edge(k), edge(k + 1), ring(k + 1, radius, 0)], FACE, c["iron_dark"])
        quads.face([ring(k, radius, -deep), ring(k + 1, radius, -deep), ring(k + 1, radius, 0), ring(k, radius, 0)], CENTER - (ring(k, radius, 0) + ring(k + 1, radius, 0)) / 2, c["yellow"])
        quads.face([CENTER - FACE * deep, ring(k, radius, -deep), ring(k + 1, radius, -deep)], FACE, c["black"])
        a, b = edge(k), edge(k + 1)
        quads.face([a, b, b - FACE * 0.07, a - FACE * 0.07], (a + b) / 2 - CENTER, c["iron_dark"])
