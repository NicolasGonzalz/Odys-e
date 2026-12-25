"""Une balle de pistolet, seule : les douilles qui tombent du barillet."""
from lowpoly.cartridge import revolver_round
from lowpoly.finish import posed

SOFT_DEG = 58
VIEW = (0.35, -1.0, 0.8)
OUTLINE_THICKNESS = 0.0006


def build():
    return posed(revolver_round("balle"), (0, 90, 0), (0, 0, 0.01))
