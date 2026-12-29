"""Pharmacie : armoires à pharmacie (soins). Voir lowpoly/shop.py."""
from lowpoly.shop import Shop, shop

OUTLINE = False
CENTERED = False
SPEC = Shop("PHARMACIE", "cross", (0.12, 0.46, 0.24), (0.90, 0.94, 0.88), wall=(0.74, 0.72, 0.66), seed=51)


def build():
    return shop(SPEC)
