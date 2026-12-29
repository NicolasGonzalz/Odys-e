"""Les casernes, les générateurs et les capsules de stase du grand bunker. Dimensions et
collisions : tools/worldgen/odyssee_world/grand_bunker.py ; dessin : lowpoly/grand_bunker/wings.py.
"""
from lowpoly.grand_bunker.wings import wings_parts

OUTLINE = False
CENTERED = False
VIEW = (-0.4, -0.6, 0.9)


def build():
    return wings_parts()
