"""Quincaillerie : rayons de métal et de piles. Voir lowpoly/shop.py."""
from lowpoly.shop import Shop, shop

OUTLINE = False
CENTERED = False
SPEC = Shop("QUINCAILLERIE", "hammer", (0.80, 0.62, 0.14), (0.15, 0.14, 0.13), wall=(0.50, 0.36, 0.28), seed=53)


def build():
    return shop(SPEC)
