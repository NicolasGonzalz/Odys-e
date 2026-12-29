"""La salle de contrôle, la Porte éteinte et le tunnel vers la zone 5. Dimensions et
collisions : tools/worldgen/odyssee_world/grand_bunker.py ; dessin : lowpoly/grand_bunker/gate.py.
"""
from lowpoly.grand_bunker.gate import gate_parts

OUTLINE = False
CENTERED = False
VIEW = (-0.8, -0.4, 0.7)


def build():
    return gate_parts()
