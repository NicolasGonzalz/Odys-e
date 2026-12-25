"""Main droite ouverte, paume vers le haut, doigts repliés en coupe (vue à la 1re personne) : ce qu'on porte sans
manche y repose, à l'origine.

Repère : +y vers le bout des doigts, +x côté pouce, +z vers l'objet ; le poignet est derrière (WRIST).
Même peau et même gant que le poing (hand.py).
"""
from .hand import DIM, GLOVE, LIT, SHADE, SKIN, _tint
from .limb import Slice, limb
from .materials import flat_material

WRIST = (0.0, -0.095, -0.030)

## Doigt, de l'auriculaire à l'index : place en travers, demi-épaisseur, longueur relative.
FINGERS = ((-0.0385, 0.0112, 0.84), (-0.0130, 0.0126, 0.97), (0.0125, 0.0130, 1.0), (0.0375, 0.0126, 0.94))


def open_palm(look):
    materials = [flat_material("peau", look.skin), flat_material("gant", look.glove),
                 flat_material("gant_creux", _tint(look.glove, 0.62)), flat_material("peau_claire", _tint(look.skin, 1.12)),
                 flat_material("peau_ombre", (look.skin[0] * 0.80, look.skin[1] * 0.70, look.skin[2] * 0.70))]
    return [_palm(materials), _mound(materials), _thumb(look, materials)] + [_finger(i, look, materials) for i in range(4)]


def _palm(materials):
    return limb("paume", [Slice((0.0, -0.107, -0.030), 0.0330, 0.0250, GLOVE), Slice((0.0, -0.095, -0.030), 0.0325, 0.0245, GLOVE),
                          Slice((0.001, -0.066, -0.028), 0.0430, 0.0240, GLOVE), Slice((0.0, -0.026, -0.025), 0.0510, 0.0205, GLOVE),
                          Slice((-0.001, 0.010, -0.022), 0.0515, 0.0165, SHADE), Slice((-0.001, 0.022, -0.020), 0.0490, 0.0130, SHADE)],
                (1, 0, 0), materials)


def _mound(materials):
    """La base du pouce, charnue."""
    return limb("mont", [Slice((0.014, -0.086, -0.018), 0.017, 0.013, GLOVE), Slice((0.026, -0.058, -0.012), 0.022, 0.015, GLOVE),
                         Slice((0.034, -0.030, -0.012), 0.016, 0.010, GLOVE)], (1, 0, 0), materials)


def _finger(index, look, materials):
    x, half, length = FINGERS[index]
    path = [(0.008, -0.022), (0.030, -0.021), (0.044, -0.017), (0.049, -0.015), (0.066, -0.004), (0.078, 0.012),
            (0.083, 0.029), (0.082, 0.041), (0.080, 0.047)]
    swell = [1.00, 1.14, 1.08, 0.97, 1.05, 0.96, 0.93, 0.84, 0.50]  # les articulations ressortent
    slices = []
    for i, ((y, z), k) in enumerate(zip(path, swell)):
        gloved = i < 3 or not look.fingerless
        size = half * k * (1.08 if gloved and i > 2 else 1.0)
        reach = 0.008 + (y - 0.008) * length
        tone = GLOVE if gloved else SKIN if i < 5 else LIT if i < 7 else DIM
        slices.append(Slice((x * (1.0 - 0.018 * i), reach, -0.022 + (z + 0.022) * length), size, size * 0.95, tone))
    slices[2 if look.fingerless else 4].material = SHADE  # l'ourlet de la mitaine, ou le pli du cuir
    return limb(f"doigt_{index}", slices, (1, 0, 0), materials)


def _thumb(look, materials):
    tip, lit = (SKIN, LIT) if look.fingerless else (GLOVE, GLOVE)
    hem = SHADE if look.fingerless else GLOVE
    return limb("pouce", [Slice((0.026, -0.072, -0.018), 0.0195, 0.0190, GLOVE), Slice((0.050, -0.050, -0.006), 0.0185, 0.0180, GLOVE),
                          Slice((0.0625, -0.034, 0.004), 0.0165, 0.0165, hem), Slice((0.0640, -0.031, 0.006), 0.0145, 0.0145, tip),
                          Slice((0.0705, -0.012, 0.019), 0.0150, 0.0142, lit), Slice((0.0705, 0.004, 0.031), 0.0138, 0.0125, tip),
                          Slice((0.0665, 0.015, 0.041), 0.0110, 0.0098, tip), Slice((0.0635, 0.020, 0.046), 0.0062, 0.0055, tip)],
                (0.6, 0.6, -0.4), materials)
