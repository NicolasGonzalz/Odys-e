"""Charrette abandonnée sur la place du village : plateau de planches à ridelles, une roue cassée
(la charrette penche de ce côté), brancards posés au sol, quelques sacs et un tonneau dedans.

~3,6 × 1,7 m, hauteur ~1,4 m. Les brancards sont vers +x.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import blob, box, cylinder, roughen

LENGTH, WIDTH = 2.4, 1.4
DECK_Z = 0.75
LEAN = 9  # degrés, côté de la roue cassée (-y)


def build():
    return [*_deck(), *_wheels(), *_shafts(), *_load()]


def _plank(name, size, at, rotation=(0, 0, 0), seed=0):
    return roughen(box(name, size, flat_material("bois"), location=at, rotation_deg=rotation), 0.01, seed=seed)


def _tilted(z, y):
    """Hauteur d'un point du plateau penché vers -y."""
    return z + y * math.sin(math.radians(LEAN))


def _deck():
    parts = []
    for i in range(6):
        y = -WIDTH / 2 + (i + 0.5) * WIDTH / 6
        parts.append(_plank(f"planche_{i}", (LENGTH, WIDTH / 6 - 0.02, 0.06), (0, y, _tilted(DECK_Z, y)),
                            rotation=(LEAN, 0, 0), seed=i))
    for side in (-1, 1):
        y = side * (WIDTH / 2 - 0.04)
        parts.append(_plank(f"ridelle_{side}", (LENGTH, 0.06, 0.4), (0, y, _tilted(DECK_Z + 0.25, y)),
                            rotation=(LEAN, 0, 0), seed=10 + side))
    parts.append(_plank("ridelle_fond", (0.06, WIDTH, 0.4), (-LENGTH / 2 + 0.03, 0, DECK_Z + 0.25),
                        rotation=(LEAN, 0, 0), seed=13))
    return parts


def _wheels():
    """Roue intacte à +y ; à -y, la roue a cassé : moitié au sol, l'essieu touche presque terre."""
    wood = flat_material("bois_sombre")
    iron = flat_material("rouille")
    parts = [cylinder("roue", 0.62, 0.08, wood, vertices=14, location=(0, WIDTH / 2 + 0.1, 0.62),
                      rotation_deg=(90, 0, 0)),
             cylinder("cerclage", 0.64, 0.06, iron, vertices=14, location=(0, WIDTH / 2 + 0.1, 0.62),
                      rotation_deg=(90, 0, 0)),
             box("roue_cassee", (1.1, 0.08, 0.5), wood, location=(0.2, -WIDTH / 2 - 0.5, 0.05),
                 rotation_deg=(90, 0, 20)),
             box("essieu", (0.12, WIDTH + 0.3, 0.12), iron, location=(0, 0, 0.5), rotation_deg=(LEAN, 0, 0))]
    for k in range(6):
        parts.append(box(f"rayon_{k}", (0.06, 0.05, 1.15), wood, location=(0, WIDTH / 2 + 0.1, 0.62),
                         rotation_deg=(0, k * 30, 0)))
    return parts


def _shafts():
    """Brancards : deux longues perches vers +x qui retombent au sol."""
    wood = flat_material("bois_sombre")
    return [tube(f"brancard_{side}", [(LENGTH / 2 - 0.3, side * 0.5, DECK_Z - 0.05),
                                      (LENGTH / 2 + 1.0, side * 0.5, 0.35), (LENGTH / 2 + 1.9, side * 0.48, 0.04)],
                 [0.05, 0.045, 0.04], wood, sides=5) for side in (-1, 1)]


def _load():
    sack = flat_material("toile", (0.62, 0.54, 0.40))
    return [blob("sac_0", 0.3, sack, scale=(1.4, 0.9, 0.6), location=(-0.5, 0.2, DECK_Z + 0.16)),
            blob("sac_1", 0.28, sack, scale=(1.3, 0.9, 0.6), location=(-0.4, -0.35, DECK_Z + 0.13)),
            cylinder("tonneau", 0.3, 0.7, flat_material("bois"), vertices=10, location=(0.6, 0.0, DECK_Z + 0.35),
                     radius_top=0.27),
            cylinder("tonneau_cercle", 0.31, 0.06, flat_material("rouille"), vertices=10,
                     location=(0.6, 0.0, DECK_Z + 0.55))]
