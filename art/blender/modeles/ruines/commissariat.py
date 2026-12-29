"""Commissariat : casiers de munitions, plus vite ouverts au pied-de-biche. Voir lowpoly/shop.py."""
from lowpoly.shop import Shop, shop

OUTLINE = False
CENTERED = False
SPEC = Shop("POLICE", "shield", (0.12, 0.22, 0.46), (0.92, 0.93, 0.95), wall=(0.56, 0.58, 0.60), seed=54)


def build():
    return shop(SPEC)
