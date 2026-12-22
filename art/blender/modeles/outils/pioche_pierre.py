"""Pioche en pierre (niveau 1) : une pierre allongée à deux pointes, ligaturée en travers.

Même style que la hache en pierre (lowpoly/tool_parts.py) : manche épais, tissu sous la tête,
ligature en corde, poignée bandée. La pointe droite descend, comme sur la pioche du concept.
"""
from lowpoly.tool_parts import cloth_band, grip, haft, knapped, lashing

ICON = True
VIEW = (0.55, -1.0, 0.35)

LENGTH = 0.80
HEAD_Z = 0.70

# Stations : (x, demi-épaisseur, demi-hauteur, centre z), d'une pointe à l'autre.
STONE = [
    (-0.262, 0.007, 0.010, HEAD_Z - 0.030),
    (-0.185, 0.024, 0.030, HEAD_Z - 0.010),
    (-0.085, 0.037, 0.045, HEAD_Z + 0.004),
    (0.000, 0.040, 0.050, HEAD_Z + 0.006),
    (0.085, 0.036, 0.044, HEAD_Z - 0.002),
    (0.165, 0.023, 0.029, HEAD_Z - 0.026),
    (0.238, 0.007, 0.010, HEAD_Z - 0.064),
]


def build():
    parts, center_x, radius_at = haft("manche", LENGTH, 0.030, 0.025, seed=2, bare=(0.26, 0.66))
    head = knapped("tete", STONE, seed=5)
    tie = lashing("ligature", center_x, radius_at, HEAD_Z - 0.068, HEAD_Z + 0.068, extra=0.018)
    band = cloth_band("bande", center_x, radius_at, HEAD_Z - 0.17, HEAD_Z - 0.073, seed=6)
    hand = grip("poignee", center_x, radius_at, 0.03, 0.19, seed=2)
    return parts + [head] + tie + band + hand
