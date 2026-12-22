"""Tronc couché : arbre tombé, écorce moussue, une branche cassée qui pointe.

Forêts et lisières. Longueur ~6 m.
"""
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shapes import blob, cylinder


def build():
    bark = flat_material("bois")
    log = cylinder("tronc", 0.38, 6.0, bark, vertices=7, location=(0, 0, 0.34),
                   rotation_deg=(0, 90, 0), radius_top=0.28)
    end = cylinder("coupe", 0.37, 0.03, flat_material("bois_clair"), vertices=7, location=(-3.0, 0, 0.34),
                   rotation_deg=(0, 90, 0))
    branch = tube("branche", [(1.2, 0.1, 0.6), (1.6, 0.4, 1.3), (1.7, 0.5, 1.8)], [0.1, 0.07, 0.03], bark,
                  sides=5)
    moss = flat_material("mousse")
    mosses = [blob(f"mousse_{i}", 0.35, moss, scale=(1.6, 1.0, 0.4), location=(x, 0.05, 0.66))
              for i, x in enumerate((-1.6, 0.4))]
    return [log, end, branch, *mosses]
