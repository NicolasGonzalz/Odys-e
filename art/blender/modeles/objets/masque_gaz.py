"""Masque à gaz : il arrête les spores et les gaz des Terres noyées tant que sa cartouche tient
(docs/GAMEPLAY.md § 8). Porté sur le visage (touche G) et posé au sol.

Pas sur les planches : dessiné dans leur style (contours sombres, métal usé, sangles de cuir comme sur
objets-interactifs.jpg). Masque militaire en caoutchouc vert-de-gris : deux gros hublots cerclés de métal,
groin de métal, cartouche orange rouille vissée sur la joue, trois sangles qui font le tour de la tête.
Visage vers -y, à la taille d'une tête : 0,2 × 0,24 m, 0,25 m de haut.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import blotches, two_tone
from lowpoly.shapes import bevel, blob, box, cylinder

SOFT_DEG = 50

ICON = True
VIEW = (0.55, -1.0, 0.25)

RUBBER = (0.33, 0.37, 0.31)
RUBBER_DARK = (0.20, 0.23, 0.20)
RIM = (0.56, 0.55, 0.52)
METAL_DARK = (0.27, 0.27, 0.28)
GLASS = (0.62, 0.78, 0.60)
GLASS_LIGHT = (0.86, 0.95, 0.82)
CAN = (0.72, 0.42, 0.20)
CAN_DARK = (0.50, 0.27, 0.14)
STRAP = (0.34, 0.22, 0.14)

FACE = (0.092, 0.095, 0.122)   # demi-axes de la coque
BACK_Y = 0.012                 # elle s'arrête aux oreilles
EYE = (0.041, -0.079, 0.026)
EYE_OUT_DEG = 24               # hublots tournés vers les côtés
MOUTH = (0.0, -0.095, -0.052)
CHEEK = (0.066, -0.076, -0.052)


def _shell():
    """La coque de caoutchouc : l'avant d'un œuf, menton plus étroit, arêtes du nez et des joues."""
    shell = blob("masque", 1.0, flat_material("masque_caoutchouc", RUBBER), subdivisions=3, scale=FACE)
    for vertex in shell.data.vertices:
        x, y, z = vertex.co
        narrow = 1.0 - 0.24 * max(0.0, -z / FACE[2])
        nose = 0.012 * math.exp(-(x / 0.02) ** 2) * max(0.0, 1.0 - abs(z + 0.02) / 0.07)
        vertex.co = (x * narrow, min(y - (nose if y < 0 else 0.0), BACK_Y), z)
    return two_tone(shell, RUBBER, RUBBER_DARK, "masque_caoutchouc", dark_side=(0.5, 0.5, -0.6), threshold=0.15, spread=0.04, seed=3)


def _eye(side):
    x, y, z = EYE
    turn = (90 - 6, 0, side * EYE_OUT_DEG)
    out = (math.sin(math.radians(side * EYE_OUT_DEG)), -math.cos(math.radians(EYE_OUT_DEG)))

    def disc(name, radius, depth, color, ahead, vertices=14):
        return cylinder(f"{name}_{side}", radius, depth, flat_material(f"masque_{name}", color), vertices=vertices,
                        location=(side * x + out[0] * ahead, y + out[1] * ahead, z), rotation_deg=turn)

    glint = box(f"reflet_{side}", (0.008, 0.026, 0.002), flat_material("masque_reflet", GLASS_LIGHT),
                location=(side * x + out[0] * 0.0225 - 0.009, y + out[1] * 0.0225, z + 0.008), rotation_deg=(84, 24, side * EYE_OUT_DEG))
    return [disc("joint", 0.040, 0.024, RUBBER_DARK, 0.0), disc("cercle", 0.035, 0.020, RIM, 0.010),
            disc("hublot", 0.028, 0.012, GLASS, 0.0155), glint]


def _snout():
    """Le groin : embase, grille d'expiration et ses fentes."""
    x, y, z = MOUTH
    dark = flat_material("masque_metal_sombre", METAL_DARK)
    parts = [cylinder("groin_base", 0.036, 0.03, flat_material("masque_joint", RUBBER_DARK), vertices=10, location=(x, y, z), rotation_deg=(104, 0, 0)),
             bevel(cylinder("groin", 0.029, 0.026, flat_material("masque_cercle", RIM), vertices=10, location=(x, y - 0.018, z - 0.005), rotation_deg=(104, 0, 0)), 0.004)]
    for k in (-1, 0, 1):
        parts.append(box(f"fente_{k}", (0.034 - abs(k) * 0.008, 0.006, 0.005), dark, location=(x, y - 0.030 + k * 0.0026, z - 0.008 + k * 0.0115), rotation_deg=(14, 0, 0)))
    return parts


def cartridge(at, axis_deg, name="cartouche"):
    """La cartouche filtrante : boîte ronde cannelée, bague de vissage, grille au bout (`at` : son embase)."""
    from lowpoly.finish import posed
    can = cylinder(name, 0.034, 0.042, flat_material("cartouche", CAN), vertices=12, location=(0, 0, 0.031))
    two_tone(can, CAN, CAN_DARK, "cartouche", dark_side=(0.6, 0.4, -0.3), threshold=0.2, seed=2)
    parts = [cylinder(f"{name}_vis", 0.019, 0.016, flat_material("masque_cercle", RIM), vertices=12, location=(0, 0, 0.004)), can]
    for k, z in enumerate((0.014, 0.048)):
        parts.append(cylinder(f"{name}_bague_{k}", 0.0365, 0.007, flat_material("cartouche_bague", CAN_DARK), vertices=12, location=(0, 0, z)))
    parts.append(cylinder(f"{name}_grille", 0.027, 0.006, flat_material("masque_metal_sombre", METAL_DARK), vertices=12, location=(0, 0, 0.0535)))
    for k in (-1, 0, 1):
        parts.append(box(f"{name}_barreau_{k}", (0.046 - abs(k) * 0.010, 0.004, 0.004), flat_material("masque_cercle", RIM), location=(0, k * 0.012, 0.0572)))
    return posed(parts, axis_deg, at)


def _straps():
    """Trois sangles de cuir, du bord de la coque jusque derrière la tête, et leurs boucles."""
    strap = flat_material("masque_sangle", STRAP)
    parts = []
    for k, (z, rise, reach) in enumerate(((0.075, 0.012, 0.105), (0.012, 0.02, 0.118), (-0.055, 0.03, 0.10))):
        half = FACE[0] * math.sqrt(max(0.05, 1 - (z / FACE[2]) ** 2)) * (1.0 - 0.24 * max(0.0, -z / FACE[2]))
        ring = []
        for step in range(11):
            angle = math.pi * step / 10
            ring.append(((half + 0.010 * math.sin(angle)) * math.cos(angle), BACK_Y - 0.014 + (reach + 0.014) * math.sin(angle), z + rise * math.sin(angle)))
        parts.append(tube(f"sangle_{k}", ring, [0.0085] * len(ring), strap, sides=6, flatten=0.45))
        for side in (-1, 1):
            parts.append(box(f"boucle_{k}_{side}", (0.008, 0.022, 0.020), flat_material("masque_cercle", RIM), location=(side * half * 1.0, BACK_Y - 0.006, z + 0.001)))
    return parts


def build():
    return [_shell()] + _eye(-1) + _eye(1) + _snout() + cartridge(CHEEK, (100, 0, 42)) + _straps()
