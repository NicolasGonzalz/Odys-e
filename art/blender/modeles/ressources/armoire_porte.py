"""Un battant de l'armoire de boutique, à part pour que le jeu l'ouvre. L'origine est sur les gonds : le battant
part vers +y, son dehors regarde +x. Tourné d'un demi-tour, il sert de battant opposé (voir armoire.py)."""
from lowpoly.materials import flat_material
from lowpoly.shapes import bevel, box
from modeles.ressources.armoire import HEIGHT, WIDTH

CENTERED = False
ICON = False
LEAF_M = WIDTH / 2 - 0.01


def build():
    door, dark = flat_material("porte", (0.76, 0.79, 0.77)), flat_material("fond", (0.22, 0.25, 0.26))
    parts = [box("battant", (0.04, LEAF_M, HEIGHT - 0.18), door, location=(0, LEAF_M / 2, HEIGHT / 2))]
    parts += [box("poignee", (0.05, 0.04, 0.24), dark, location=(side * 0.04, LEAF_M - 0.06, 1.05)) for side in (-1, 1)]
    parts += [box("fente", (0.045, LEAF_M - 0.16, 0.02), dark, location=(0, LEAF_M / 2, HEIGHT - 0.30 - 0.06 * i)) for i in range(3)]
    return [bevel(p, 0.008) or p for p in parts]
