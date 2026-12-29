"""Main droite fermée sur un manche vertical qui passe à l'origine (rayon ~18 mm), vue à la 1re personne.

Repère : +y devant, +x le dos de la main, z le long du manche ; le poignet est derrière (WRIST).
Les doigts font le tour par devant et reviennent côté paume, le pouce se referme par-dessus.
Références : art/concepts/ambiances/zone-2-ville-engloutie.jpg (mains nues) et art/concepts/personnages/
(gant de travail de Mara ; les mitaines des autres ne se voient que sur leur corps).
"""
from dataclasses import dataclass

from mathutils import Vector

from .limb import Slice, limb
from .materials import flat_material

WRIST = (0.024, -0.092, -0.003)
SKIN, GLOVE, SHADE, LIT, DIM = range(5)  # peau, gant, creux du gant, phalange éclairée, bout dans l'ombre

## Doigt : hauteur sur le manche, demi-épaisseur, longueur relative.
FINGERS = ((0.0385, 0.0126, 1.0), (0.0130, 0.0130, 1.07), (-0.0125, 0.0126, 1.02), (-0.0365, 0.0112, 0.90))


@dataclass
class HandLook:
    skin: tuple
    glove: tuple
    fingerless: bool = True
    back: str = "hole"     # sur le dos : hole (trou), patch (pièce cousue), plate (coque)
    accent: tuple = (0.45, 0.42, 0.36)
    bare: bool = False     # main nue : ni gant, ni ourlet


def fist(look):
    materials = hand_materials(look)
    parts = [_palm(materials), _heel(materials), _thumb(look, materials)] + ([] if look.bare else [_back(look)])
    parts += [_finger(i, look, materials) for i in range(4)]
    if look.fingerless:
        parts.append(_thumb_nail(look))
    return plane_tones(parts, look) if look.bare else parts


def hand_materials(look):
    glove = look.skin if look.bare else look.glove
    return [flat_material("peau", look.skin), flat_material("gant", glove),
            flat_material("gant_creux", _tint(glove, 0.90 if look.bare else 0.62)), flat_material("peau_claire", _tint(look.skin, 1.12)),
            flat_material("peau_ombre", (look.skin[0] * 0.80, look.skin[1] * 0.70, look.skin[2] * 0.70))]


## Peau nue, taillée par plans : chaque face prend un ton selon qu'elle regarde le ciel ou le sol.
PLANES = ((0.74, 0.64, 0.64), (0.88, 0.81, 0.80), (1.0, 0.98, 0.97), (1.10, 1.11, 1.10))
SKY = Vector((-0.30, -0.15, 0.94))


def plane_tones(parts, look):
    tones = [flat_material(f"peau_plan_{i}", tuple(min(1.0, c * k) for c, k in zip(look.skin, plane))) for i, plane in enumerate(PLANES)]
    for part in parts:
        if part.name.startswith("ongle"):
            continue
        part.data.materials.clear()
        for tone in tones:
            part.data.materials.append(tone)
        for face in part.data.polygons:
            facing = face.normal.dot(SKY)
            face.material_index = 0 if facing < -0.45 else 1 if facing < 0.10 else 2 if facing < 0.72 else 3
    return parts


def _tint(color, k):
    return tuple(min(1.0, c * k) for c in color)


def _palm(materials):
    return limb("paume", [Slice((0.024, -0.104, -0.003), 0.0330, 0.0250, GLOVE), Slice((0.024, -0.092, -0.003), 0.0325, 0.0245, GLOVE),
                          Slice((0.028, -0.066, -0.001), 0.0425, 0.0250, GLOVE), Slice((0.034, -0.030, 0.001), 0.0510, 0.0225, GLOVE),
                          Slice((0.039, -0.002, 0.001), 0.0520, 0.0185, SHADE), Slice((0.0395, 0.006, 0.001), 0.0490, 0.0140, SHADE)],
                (0, 0, 1), materials)


def _heel(materials):
    """Le gras de la main, côté paume, qui cale le manche."""
    return limb("talon", [Slice((0.018, -0.088, -0.010), 0.018, 0.012, GLOVE), Slice((0.012, -0.060, -0.014), 0.026, 0.014, GLOVE),
                          Slice((0.012, -0.034, -0.016), 0.024, 0.010, GLOVE)], (0, 0, 1), materials)


def _finger(index, look, materials):
    z, half, length = FINGERS[index]
    path = [(0.037, -0.012), (0.043, 0.009), (0.0400, 0.027), (0.0390, 0.030), (0.029, 0.0425), (0.013, 0.0455),
            (-0.003, 0.0405), (-0.017, 0.030), (-0.0255, 0.014), (-0.0275, 0.004), (-0.0265, -0.002)]
    swell = [1.00, 1.16, 1.12, 0.98, 1.05, 0.97, 1.02, 0.93, 0.90, 0.82, 0.50]  # les articulations ressortent
    slices = []
    for i, ((x, y), k) in enumerate(zip(path, swell)):
        stretch = 1 + (length - 1) * (1.0 if i > 2 else 0.4)
        gloved = i < 3 or not look.fingerless
        size = half * k * (1.08 if gloved and i > 2 else 1.0)
        slices.append(Slice((x * stretch, y * stretch, z * (1.0 - 0.012 * i)), size, size * 0.95, GLOVE if gloved else SKIN if i < 4 else LIT if i < 6 else SKIN if i < 8 else DIM))
    if look.fingerless:
        slices[2].material = SHADE  # l'ourlet de la mitaine
    else:
        slices[4].material = SHADE  # le pli du cuir sur la phalange
    return limb(f"doigt_{index}", slices, (0, 0, 1), materials)


def _thumb(look, materials):
    tip = SKIN if look.fingerless else GLOVE
    hem = SHADE if look.fingerless else GLOVE
    lit = LIT if look.fingerless else GLOVE
    return limb("pouce", [Slice((0.022, -0.084, 0.012), 0.021, 0.019, GLOVE), Slice((0.004, -0.062, 0.032), 0.0245, 0.0205, GLOVE),
                          Slice((-0.016, -0.040, 0.046), 0.0200, 0.0180, GLOVE), Slice((-0.0245, -0.026, 0.0505), 0.0182, 0.0170, hem),
                          Slice((-0.0258, -0.0235, 0.0510), 0.0156, 0.0146, tip), Slice((-0.0345, -0.004, 0.0535), 0.0165, 0.0148, lit),
                          Slice((-0.0365, 0.012, 0.0535), 0.0158, 0.0130, tip), Slice((-0.0330, 0.028, 0.0525), 0.0128, 0.0105, tip),
                          Slice((-0.0300, 0.036, 0.0518), 0.0072, 0.0056, tip)], (0.25, 0, 1), materials)


def _thumb_nail(look):
    nail = flat_material("ongle", tuple(min(1.0, c * 1.18 + 0.03) for c in look.skin))
    return limb("ongle", [Slice((-0.0400, 0.010, 0.0668), 0.0022, 0.0090), Slice((-0.0368, 0.0250, 0.0640), 0.0022, 0.0088),
                          Slice((-0.0345, 0.0310, 0.0615), 0.0014, 0.0055)], (-0.35, 0, 1), [nail])


def _back(look):
    """Ce qui distingue le gant, au dos de la main : la large déchirure près du poignet (Teo, Ilian), la
    pièce cousue (Mara), la coque (Nadia)."""
    color = {"hole": look.skin, "patch": look.accent, "plate": look.accent}[look.back]
    thick = 0.0060 if look.back == "plate" else 0.0016
    if look.back == "hole":
        cut = [Slice((0.0525, -0.066, 0.012), 0.017, thick), Slice((0.0540, -0.057, 0.009), 0.027, thick), Slice((0.0565, -0.036, 0.009), 0.024, thick)]
    else:
        cut = [Slice((0.0535, -0.062, 0.002), 0.022, thick), Slice((0.0575, -0.024, 0.003), 0.027, thick)]
    return limb("dos", cut, (0, 0, 1), [flat_material("dos_gant", color)], bevel=0.8)
