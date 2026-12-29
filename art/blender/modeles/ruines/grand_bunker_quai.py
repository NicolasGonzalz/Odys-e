"""Le quai du grand bunker et l'escalier qui y descend depuis la Grande Porte. Dimensions et
collisions : tools/worldgen/odyssee_world/grand_bunker.py ; dessin : lowpoly/grand_bunker/quay.py.
"""
from lowpoly.grand_bunker.quay import quay_parts

OUTLINE = False
CENTERED = False
VIEW = (0.6, -0.5, 0.9)


def build():
    return quay_parts()
