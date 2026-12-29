"""Une cartouche de fusil, seule : celle qu'on pousse dans le magasin, celle qui saute après un tir."""
from lowpoly.cartridge import shotgun_shell
from lowpoly.finish import posed

SOFT_DEG = 58
VIEW = (0.35, -1.0, 0.8)
OUTLINE_THICKNESS = 0.0008


def build():
    return posed(shotgun_shell("cartouche"), (0, 90, 0), (0, 0, 0.01))
