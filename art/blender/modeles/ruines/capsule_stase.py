"""Capsule de stase du centre de départ : socle octogonal, anneau lumineux, quatre montants, capot
d'où partent les tuyaux, colonne technique au dos avec sa console. La vitre n'est pas dans le
modèle : le client la pose à part (matériau transparent), ouverte ou brisée selon la capsule.

Debout, emprise ~1,5 m, hauteur ~2,5 m. Le dos (colonne, tuyaux) est vers +y.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import two_tone
from lowpoly.shapes import box, cylinder, roughen

RADIUS, BASE_H, TOP = 0.62, 0.28, 2.15
METAL_LIGHT, METAL_DARK = (0.62, 0.65, 0.66), (0.32, 0.34, 0.36)


def build():
    return [*_base(), *_ribs(), *_hood(), *_spine(), *_pipes()]


def _worn(piece, seed):
    """Métal clair dessus, sombre et sale vers le bas et le dos."""
    return two_tone(piece, METAL_LIGHT, METAL_DARK, "capsule", dark_side=(0.0, 0.5, -1.0),
                    threshold=0.15, spread=0.15, seed=seed)


def _base():
    """Socle à deux étages, plaque de sol et anneau lumineux à la base de la vitre."""
    metal = flat_material("metal")
    glow = flat_material("lueur_stase", (0.45, 0.85, 1.0), emission=4.0)
    return [_worn(cylinder("socle", RADIUS + 0.16, 0.16, metal, vertices=8, location=(0, 0, 0.08),
                           rotation_deg=(0, 0, 22.5)), 1),
            _worn(cylinder("socle_haut", RADIUS + 0.06, BASE_H - 0.16, metal, vertices=8,
                           location=(0, 0, 0.16 + (BASE_H - 0.16) / 2), rotation_deg=(0, 0, 22.5)), 2),
            cylinder("anneau", RADIUS + 0.01, 0.04, glow, vertices=16, location=(0, 0, BASE_H + 0.02)),
            cylinder("plancher", RADIUS - 0.04, 0.03, flat_material("metal_sombre"), vertices=16,
                     location=(0, 0, BASE_H + 0.03))]


def _ribs():
    """Quatre montants en diagonale qui tiennent le capot (la vitre passe entre eux)."""
    metal = flat_material("metal_sombre")
    parts = []
    for index in range(4):
        angle = math.radians(45 + 90 * index)
        x, y = (RADIUS + 0.02) * math.cos(angle), (RADIUS + 0.02) * math.sin(angle)
        parts.append(box(f"montant_{index}", (0.07, 0.07, TOP - BASE_H), metal,
                         location=(x, y, (TOP + BASE_H) / 2), rotation_deg=(0, 0, 45 + 90 * index)))
    return parts


def _hood():
    """Capot : couronne, dôme aplati, voyant et bouche d'aération."""
    metal = flat_material("metal")
    light = flat_material("lueur_stase", (0.45, 0.85, 1.0), emission=4.0)
    return [_worn(cylinder("couronne", RADIUS + 0.1, 0.18, metal, vertices=8, location=(0, 0, TOP + 0.09),
                           rotation_deg=(0, 0, 22.5)), 3),
            _worn(cylinder("dome", RADIUS + 0.06, 0.22, metal, vertices=8, location=(0, 0, TOP + 0.29),
                           rotation_deg=(0, 0, 22.5), radius_top=0.3), 4),
            cylinder("hublot", 0.16, 0.04, flat_material("metal_sombre"), vertices=8,
                     location=(0, 0, TOP + 0.41)),
            box("voyant", (0.22, 0.03, 0.05), light, location=(0, -(RADIUS + 0.11), TOP + 0.1)),
            cylinder("lueur_dessous", RADIUS - 0.04, 0.02, light, vertices=16, location=(0, 0, TOP - 0.01))]


def _spine():
    """Colonne technique au dos, console inclinée avec son écran, grille d'aération."""
    metal = flat_material("metal")
    dark = flat_material("metal_sombre")
    screen = flat_material("ecran_stase", (0.40, 0.95, 0.60), emission=2.5)
    y = RADIUS + 0.2
    column = roughen(box("colonne", (0.42, 0.26, TOP + 0.2), metal, location=(0, y, (TOP + 0.2) / 2)),
                     0.004, seed=5)
    return [_worn(column, 5),
            box("console", (0.36, 0.14, 0.26), dark, location=(0.32, y - 0.06, 1.25), rotation_deg=(-25, 0, 0)),
            box("ecran", (0.26, 0.02, 0.16), screen, location=(0.32, y - 0.135, 1.27), rotation_deg=(-25, 0, 0)),
            *[box(f"grille_{i}", (0.3, 0.02, 0.025), dark, location=(0, y - 0.135, 0.5 + 0.06 * i))
              for i in range(5)]]


def _pipes():
    """Gros tuyaux du capot vers le haut de la colonne, câbles qui retombent au sol."""
    pipe = flat_material("tuyau", (0.30, 0.34, 0.36))
    cable = flat_material("cable", (0.10, 0.10, 0.11))
    y = RADIUS + 0.2
    parts = [tube(f"tuyau_{side}", [(side * 0.28, 0.1, TOP + 0.32), (side * 0.22, y - 0.05, TOP + 0.45),
                                    (side * 0.14, y, TOP + 0.1)], [0.05, 0.05, 0.05], pipe, sides=6)
             for side in (-1, 1)]
    parts += [tube(f"cable_{i}", [(-0.15 + 0.1 * i, y + 0.12, 1.6), (-0.2 + 0.12 * i, y + 0.3, 0.6),
                                  (-0.25 + 0.15 * i, y + 0.45, 0.02)], [0.018, 0.018, 0.018], cable, sides=4)
              for i in range(3)]
    return parts
