"""Main droite libre, à demi ouverte, dos vers le haut (vue à la 1re personne) : celle qui ne tient rien.

Référence : la main gauche d'art/concepts/ambiances/zone-2-ville-engloutie.jpg (le jeu la montre en miroir).
Repère : +y vers le bout des doigts, -x côté pouce, +z le dos de la main ; le poignet est derrière (WRIST).
"""
import math

from .hand import DIM, GLOVE, LIT, SHADE, SKIN, hand_materials, plane_tones
from .limb import Slice, limb

WRIST = (0.0, -0.095, 0.0)

## Doigt, de l'index à l'auriculaire : départ (x, y, z), demi-épaisseur, longueur, écart (°), pentes des trois phalanges (°).
FINGERS = (((-0.0345, 0.000, -0.001), 0.0118, 1.00, -9, (4, 24, 44)), ((-0.0110, 0.006, 0.002), 0.0124, 1.08, -2, (12, 38, 62)),
           ((0.0125, 0.002, 0.000), 0.0118, 1.00, 4, (20, 50, 76)), ((0.0345, -0.009, -0.005), 0.0102, 0.80, 12, (26, 56, 80)))
PHALANGES_M = (0.044, 0.028, 0.022)


def free_hand(look):
    materials = hand_materials(look)
    parts = [_palm(materials), _thumb(look, materials)] + [_finger(look, materials, *finger) for finger in FINGERS]
    return plane_tones(parts, look) if look.bare else parts


def _palm(materials):
    return limb("paume", [Slice((0.0, -0.108, 0.0), 0.0315, 0.0235, GLOVE), Slice((0.0, -0.094, 0.0), 0.0305, 0.0225, GLOVE),
                          Slice((-0.002, -0.066, 0.000), 0.0390, 0.0225, GLOVE), Slice((-0.001, -0.030, -0.001), 0.0465, 0.0200, GLOVE),
                          Slice((0.000, -0.002, -0.003), 0.0470, 0.0165, SHADE), Slice((0.000, 0.009, -0.006), 0.0430, 0.0110, SHADE)],
                (1, 0, 0), materials)


def _finger(look, materials, start, half, length, spread, slopes):
    """Trois phalanges qui plongent un peu plus à chaque articulation ; l'articulation ressort."""
    x, y, z = start
    name = f"doigt_{x:.3f}"
    out = math.radians(spread)
    tones = (SKIN, SKIN, LIT, SKIN, SKIN, DIM) if look.fingerless else (GLOVE,) * 6
    slices = [Slice((x, y - 0.020, z - 0.001), half * 1.05, half * 0.95, GLOVE), Slice((x, y, z), half * 1.20, half * 1.16, tones[0])]
    for i, (reach, slope) in enumerate(zip(PHALANGES_M, slopes)):
        down = math.radians(slope)
        for part, swell in ((0.5, 0.95 - 0.07 * i), (1.0, 1.04 - 0.12 * i)):
            step = reach * length * 0.5
            x, y, z = x + math.sin(out) * math.cos(down) * step, y + math.cos(out) * math.cos(down) * step, z - math.sin(down) * step
            slices.append(Slice((x, y, z), half * swell, half * swell * 0.95, tones[min(5, 2 * i + (part == 1.0))]))
    down = math.radians(slopes[2] + 14)
    slices.append(Slice((x + math.sin(out) * 0.003, y + math.cos(down) * 0.006, z - math.sin(down) * 0.006), half * 0.45, half * 0.45, tones[5]))
    return limb(name, slices, (1, 0, 0), materials)


def _thumb(look, materials):
    tip, lit = (SKIN, LIT) if look.fingerless else (GLOVE, GLOVE)
    return limb("pouce", [Slice((-0.012, -0.084, -0.008), 0.0190, 0.0170, GLOVE), Slice((-0.034, -0.056, -0.018), 0.0195, 0.0170, GLOVE),
                          Slice((-0.050, -0.030, -0.028), 0.0160, 0.0150, tip), Slice((-0.0555, -0.006, -0.036), 0.0142, 0.0132, lit),
                          Slice((-0.0530, 0.012, -0.042), 0.0136, 0.0118, tip), Slice((-0.0470, 0.027, -0.047), 0.0104, 0.0088, tip),
                          Slice((-0.0435, 0.033, -0.049), 0.0050, 0.0044, tip)], (0.5, 0.0, 0.8), materials)
