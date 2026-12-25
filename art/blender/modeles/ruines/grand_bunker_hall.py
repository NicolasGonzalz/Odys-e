"""Le quai d'arrivée et le grand hall du bunker, au cœur de la montagne. Dimensions et
collisions : tools/worldgen/odyssee_world/grand_bunker.py ; dessin : lowpoly/grand_bunker/hall.py.
"""
from lowpoly.grand_bunker.hall import hall_parts

OUTLINE = False
CENTERED = False
VIEW = (-0.6, -0.5, 0.9)


def build():
    return hall_parts()
