"""Marteau de charpentier (à panne fendue), le même partout : l'outil du joueur (construction, en
mode bac à sable) et celui posé sur l'établi.

Construit debout (manche selon z, pied à l'origine, tête en haut, face de frappe vers +x), dans
le style des outils (lowpoly/tool_parts.py) : manche en bois avec son fil, tête en acier usé,
face de frappe plus claire (polie par les coups), plaques de rouille.
"""
from .finish import outward_normals
from .materials import flat_material
from .organic import tube
from .shading import blotches, two_tone
from .shapes import box, cylinder
from .tool_parts import TOOL_COLORS, haft, material

LENGTH = 0.4         # manche (m) : plus grand que nature, pour se lire en main (vue 1re pers.)
HEAD_SCALE = 1.25    # tête plus massive, même raison

# La tête, en unités HEAD_SCALE autour du haut du manche (x vers la frappe) :
# (x, z, rayon) du corps octogonal, du manche à la table de frappe évasée.
POLL = [(-0.014, 0.0, 0.015), (0.014, 0.0, 0.0165), (0.024, -0.001, 0.0115), (0.040, -0.001, 0.0115),
        (0.047, -0.001, 0.0165), (0.062, -0.001, 0.0165)]
# Une dent de la panne fendue, vue de côté : elle part de l'œil et plonge vers l'arrière.
CLAW = [(-0.008, 0.001, 0.0125), (-0.030, 0.002, 0.0110), (-0.052, -0.008, 0.0080), (-0.068, -0.024, 0.0050),
        (-0.078, -0.040, 0.0020)]
CLAW_GAP = 0.0065  # demi-écart entre les deux dents, au bout


def _head(top, seed):
    """Corps, table de frappe polie et deux dents écartées : une vraie tête, pas une plaque."""
    parts = [_steel(tube("marteau_corps", _placed(POLL, top), _radii(POLL), material("metal"), sides=8), seed)]
    parts.append(cylinder("marteau_table", 0.0145 * HEAD_SCALE, 0.003, material("metal_clair"), vertices=8,
                          location=(0.0628 * HEAD_SCALE, 0, top - 0.001 * HEAD_SCALE), rotation_deg=(0, 90, 0)))
    for side in (-1, 1):
        spread = [side * CLAW_GAP * HEAD_SCALE * k / 2 for k in (0.6, 1.4, 2.0, 2.3, 2.4)]
        parts.append(_steel(tube(f"marteau_dent_{side}", _placed(CLAW, top, spread), _radii(CLAW), material("metal"),
                                 sides=6), seed + side + 2))
    blotches(parts[0], material("rouille"), count=2, radius=0.012, seed=seed)
    return parts


def _placed(stations, top, spread=None):
    spread = spread or [0.0] * len(stations)
    return [(x * HEAD_SCALE, y, top + z * HEAD_SCALE) for (x, z, _), y in zip(stations, spread)]


def _radii(stations):
    return [radius * HEAD_SCALE for _, _, radius in stations]


def _steel(piece, seed):
    outward_normals(piece)  # avant de trier les faces claires et sombres
    return two_tone(piece, TOOL_COLORS["metal"], TOOL_COLORS["metal_sombre"], "marteau_metal",
                    dark_side=(0.2, 0.5, -1.0), threshold=0.2, seed=seed)


def hammer(seed=0):
    """Toutes les pièces du marteau, debout (voir l'en-tête)."""
    parts, _, _ = haft("marteau_manche", LENGTH, 0.0165, 0.0135, bend=0.004, seed=seed,
                       bare=(0.15, 0.8))
    top = LENGTH - 0.022 * HEAD_SCALE
    parts += _head(top, seed)
    parts.append(box("marteau_coin", (0.006, 0.02, 0.006),  # coin qui bloque la tête
                     flat_material("marteau_coin", TOOL_COLORS["metal_sombre"]),
                     location=(0.0, 0.0, top + 0.017 * HEAD_SCALE)))
    return parts
