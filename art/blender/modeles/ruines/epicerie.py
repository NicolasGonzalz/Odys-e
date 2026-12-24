"""Épicerie : rayons de conserves et frigos (nourriture, eau). Voir lowpoly/shop.py."""
from lowpoly.shop import Shop, shop

OUTLINE = False
CENTERED = False
SPEC = Shop("ÉPICERIE", "food", (0.80, 0.40, 0.12), (0.96, 0.92, 0.80), wall=(0.68, 0.58, 0.44), seed=52)


def build():
    return shop(SPEC)
