"""Baraque de l'avant-poste : tôle ondulée sur ossature de bois, toit chargé de neige, porte dégondée ; on y entre. 7 m sur 5, la porte
vers +x. Référence : zone-4-site-des-portes-lieux.jpeg (L'Avant-poste)."""
import random

from lowpoly.materials import flat_material
from lowpoly.quads import Quads
from lowpoly.snowy import AXES, blanket, drift, icicles

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.6, 0.35)
LONG, WIDE, LOW, HIGH = 5.0, 7.0, 2.6, 3.7   # profondeur (x), largeur (y), gouttières, faîte


def build():
    rng, quads = random.Random(5), Quads()
    sheets = [flat_material("tole_baraque", (0.42, 0.45, 0.50)), flat_material("tole_baraque_sombre", (0.36, 0.38, 0.44)), flat_material("rouille", (0.50, 0.27, 0.16))]
    wood, dark = flat_material("bois_baraque", (0.42, 0.31, 0.24)), flat_material("interieur", (0.20, 0.17, 0.18))
    quads.box((0, 0, 0.0), AXES, (LONG + 0.2, WIDE + 0.2, 0.3), wood)
    _walls(quads, rng, sheets, wood)
    for side in (-1, 1):
        corners = [(-LONG / 2 - 0.4, side * (WIDE / 2 + 0.4), LOW - 0.08), (LONG / 2 + 0.7, side * (WIDE / 2 + 0.4), LOW - 0.08), (LONG / 2 + 0.7, 0, HIGH), (-LONG / 2 - 0.4, 0, HIGH)]
        normal = (0, side * (HIGH - LOW), WIDE / 2)
        quads.face(corners, normal, sheets[1])
        quads.face(corners[::-1], tuple(-n for n in normal), dark)
        blanket(quads, corners, 0.34, rng, (5, 3), 0.06)
        icicles(quads, corners[0], corners[1], 16, 0.6, rng)
    quads.beam((LONG / 2 + 0.1, 0.75, 1.1), (LONG / 2 + 0.95, 1.35, 1.1), 0.07, wood)  # la porte, ouverte de travers
    along = (0.82, 0.57, 0)
    quads.box((LONG / 2 + 0.5, 1.05, 1.2), (along, (-0.57, 0.82, 0), (0, 0, 1)), (0.95, 0.07, 2.1), wood)
    quads.box((-1.7, -2.4, 0.55), AXES, (0.9, 1.9, 0.8), dark)      # une couchette
    quads.box((-1.7, -2.4, 1.0), AXES, (0.85, 1.8, 0.14), flat_material("couverture", (0.44, 0.20, 0.17)))
    quads.box((-2.0, 0.4, 0.75), AXES, (0.7, 1.4, 1.2), wood)
    for x, y in ((-LONG / 2 - 0.6, 1.0), (0.4, -WIDE / 2 - 0.6), (0.8, WIDE / 2 + 0.6)):
        drift(quads, (x, y, 0.1), (2.6, 2.6, rng.uniform(0.5, 0.9)), rng)
    return [quads.build("baraque")]


def _walls(quads, rng, sheets, wood):
    def panel(x, y, along_x, top, bottom=0.0):
        size = (0.48, 0.09, top - bottom) if along_x else (0.09, 0.48, top - bottom)
        quads.box((x, y, (top + bottom) / 2), AXES, size, sheets[min(2, int(rng.random() * 2.2))])

    for side in (-1, 1):
        for k in range(10):
            x, window = -LONG / 2 + 0.25 + 0.5 * k, k in (4, 5)
            panel(x, side * WIDE / 2, True, 1.1 if window else LOW)
            if window:
                panel(x, side * WIDE / 2, True, LOW, 2.05)
        quads.box((0, side * (WIDE / 2 + 0.05), 1.58), AXES, (1.15, 0.08, 0.08), wood)
        quads.box((0, side * (WIDE / 2 + 0.05), 1.58), AXES, (0.08, 0.08, 1.0), wood)
    for k in range(14):
        y = -WIDE / 2 + 0.25 + 0.5 * k
        roof = HIGH - (HIGH - LOW) * abs(y) / (WIDE / 2)
        panel(-LONG / 2, y, False, roof)
        panel(LONG / 2, y, False, roof, 2.2 if abs(y) < 0.7 else 0.0)
    for x in (-LONG / 2, LONG / 2):
        for y in (-WIDE / 2, WIDE / 2):
            quads.beam((x, y, 0), (x, y, LOW), 0.16, wood)
