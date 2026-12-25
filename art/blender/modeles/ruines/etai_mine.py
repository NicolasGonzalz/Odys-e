"""Étai de mine : deux poteaux, une traverse et une lampe grillagée. S'aligne dans un tunnel de 5 × 4 m (largeur selon y)."""
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.4, 0.2)
AXES = ((1, 0, 0), (0, 1, 0), UP)


def build():
    quads = Quads()
    wood, pale = flat_material("bois_mine", (0.36, 0.27, 0.22)), flat_material("bois_mine_clair", (0.46, 0.35, 0.27))
    steel, frost = flat_material("acier_rouille", (0.36, 0.24, 0.20)), flat_material("givre", (0.80, 0.89, 0.97))
    lamp = flat_material("lampe_mine", (1.0, 0.74, 0.36), emission=1.8)
    for side in (-1, 1):
        quads.beam((0, side * 2.25, -0.1), (0, side * 2.05, 3.55), 0.30, wood)
        quads.beam((0, side * 2.1, 2.5), (0, side * 1.25, 3.5), 0.18, pale)
        quads.box((0, side * 2.12, 2.9), AXES, (0.36, 0.36, 0.14), steel)
    quads.box((0, 0, 3.65), AXES, (0.36, 4.9, 0.32), pale)
    quads.box((0, 0.7, 3.84), AXES, (0.30, 2.6, 0.08), frost)
    quads.box((0, 0, 3.38), AXES, (0.10, 0.10, 0.22), steel)
    quads.box((0, 0, 3.18), AXES, (0.22, 0.22, 0.22), lamp)
    return [quads.build("etai")]
