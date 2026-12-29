"""Hache en pierre (niveau 1) : l'outil du début, fabriqué avec les moyens du bord.

Style : art/concepts/ambiances/zone-1-plaine.jpg (hache trapue en main : manche épais, grosse tête
facettée, tissu enroulé sous la tête). Pièces et couleurs communes : lowpoly/tool_parts.py.
Pierre taillée vers -x, glissée dans le manche fendu, ligaturée en corde.
"""
from lowpoly.tool_parts import cloth_band, grip, haft, knapped, lashing

ICON = True
VIEW = (0.55, -1.0, 0.35)

LENGTH = 0.68
HEAD_Z = 0.585

# Stations de la pierre : (x, demi-épaisseur, demi-hauteur, centre z). Talon épais à droite
# (il dépasse du manche) ; elle s'élargit, puis se referme en un tranchant arrondi, un peu tombant.
STONE = [
    (0.062, 0.022, 0.034, HEAD_Z + 0.004),
    (0.030, 0.034, 0.044, HEAD_Z + 0.003),
    (-0.045, 0.032, 0.050, HEAD_Z),
    (-0.150, 0.021, 0.082, HEAD_Z - 0.010),
    (-0.196, 0.004, 0.094, HEAD_Z - 0.016),
    (-0.214, 0.002, 0.050, HEAD_Z - 0.018),
]


def build():
    parts, center_x, radius_at = haft("manche", LENGTH, 0.029, 0.024, seed=1, bare=(0.3, 0.56))
    head = knapped("tete", STONE, seed=3, jitter=0.05)
    tie = lashing("ligature", center_x, radius_at, HEAD_Z - 0.07, HEAD_Z + 0.07, extra=0.017)
    band = cloth_band("bande", center_x, radius_at, HEAD_Z - 0.17, HEAD_Z - 0.075, seed=4)
    hand = grip("poignee", center_x, radius_at, 0.03, 0.19, seed=1)
    return parts + [head] + tie + band + hand
