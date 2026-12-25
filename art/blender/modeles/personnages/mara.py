"""Mara Velin : bleu de mécano aux manches roulées, baudrier et ceinture à outils, gants de travail, chignon.

Référence : art/concepts/personnages/mara-velin.jpg. Taille 1,70 m.
"""
from math import cos, pi, sin

from lowpoly.figure.anatomy import Build, bare_forearm, block, neck, sleeve, strap, trouser
from lowpoly.figure.cloth import cloth, tint
from lowpoly.figure.collar import collar
from lowpoly.figure.decal import decal
from lowpoly.figure.folds import leg_folds, sleeve_folds, stains
from lowpoly.figure.hair import cap, lock
from lowpoly.figure.hands import hand_axis, open_hand
from lowpoly.figure.head import HeadLook, head, place
from lowpoly.figure.paint import paint, paint_where
from lowpoly.figure.plate import band_outline, plate
from lowpoly.figure.rig import bind, skeleton, tag
from lowpoly.figure.shoes import ShoeLook, shoe
from lowpoly.survivor_arms import HANDS, LIGHT, WORK_GLOVE

CENTERED = False
SMOOTH_DEG = 32
OUTLINE_THICKNESS = 0.0035
VIEW = (0.55, 1.0, 0.12)

BODY = Build(chin=1.436, shoulder=(0.150, -0.010, 1.312), elbow=(0.292, -0.030, 1.100), wrist=(0.392, 0.030, 0.895), hip=0.086, knee=0.480)
BLUE, LEATHER, STEEL, TEE, MUD, OIL, DUST = (0.24, 0.28, 0.44), (0.47, 0.27, 0.16), (0.55, 0.57, 0.60), (0.80, 0.76, 0.67), (0.33, 0.27, 0.24), (0.22, 0.20, 0.25), (0.42, 0.38, 0.36)
LOOK = HeadLook(skin=LIGHT, hair=(0.16, 0.15, 0.16), jaw=0.86, width=0.93, brow=0.33, brow_drop=0.30, lips=1.0, lip_color=(0.83, 0.55, 0.46), frown=0.12)


def rig():
    return skeleton(BODY)


def build():
    torso, (belt, pouches) = _torso(), _belt()
    return bind([*tag("head", _head()), *tag("torso", [neck(BODY, LIGHT, 0.043), *torso, *_harness(torso), belt]), *tag("chest", [collar(BLUE, lift=0.014), *_shoulder_straps()]),
                 *tag("hips", pouches), *tag("arm", _arms()), *tag("leg", [*_legs(), *_boots()])], BODY)


def _head():
    parts = head(LOOK, (0, 0, BODY.chin), 0.97)
    hair = [cap(LOOK, (17.2, 16.6, 15.4, 13.4, 11.6, 7.0, 5.0), puff=0.9), *_bun(), *_strands()]
    place(hair, (0, 0, BODY.chin), 0.97)
    return [*parts, *hair]


def _bun():
    """Cheveux tirés en arrière vers un chignon rond, attaché derrière le haut du crâne ; quelques pointes s'échappent."""
    pulled = []
    for s in (-1, 1):
        for x, y, z, tone in ((1.4, 9.4, 17.0, 2), (3.6, 8.6, 17.0, 1), (5.6, 6.6, 16.2, 0), (7.0, 3.6, 15.2, 2), (7.6, 0.4, 13.0, 1), (7.4, -3.6, 9.0, 0), (5.0, -8.2, 6.4, 1)):
            high = max(0.0, (z - 6) / 11)
            pulled.append(lock(LOOK, (s * x, y, z), (s * x * 0.92, (y - 8.5) * 0.5, z + 5.8 * high), (s * 0.8, -9.6, 18.6), 1.9, tone, thick=0.28))
    center = (0.0, -13.4, 20.6)
    turns = [lock(LOOK, (cos(a) * 3.3, center[1] + 1.6, center[2] + sin(a) * 3.3), (cos(a + 0.8) * 4.3, center[1] - 1.2, center[2] + sin(a + 0.8) * 4.3), (cos(a + 1.7) * 2.2, center[1] - 3.6, center[2] + sin(a + 1.7) * 2.2), 2.7, k % 3, thick=0.6)
             for k, a in enumerate(2 * pi * i / 7 for i in range(7))]
    core = [lock(LOOK, (0, -9.0, 19.6), (0, -13.4, 20.6), (0, -18.6, 21.0), 4.2, 1, thick=1.0)]
    ends = [lock(LOOK, (0.6, -12.6, 24.2), (-0.2, -12.0, 27.2), (-2.4, -11.4, 28.6), 0.8, 1), lock(LOOK, (3.4, -13.4, 22.6), (6.0, -13.4, 24.0), (7.4, -13.0, 22.4), 0.8, 0),
            lock(LOOK, (-1.8, -14.6, 17.4), (-2.6, -16.4, 14.8), (-1.6, -16.0, 12.0), 0.8, 1)]
    ring = [strap("elastique", [(cos(a) * 2.9, -10.6 - sin(a) * 0.4, 19.9 + sin(a) * 2.9) for a in (2 * pi * i / 10 for i in range(11))], 0.55, 0.45, (0.55, 0.30, 0.18), across=(0, 1, 0))]
    return [*pulled, *core, *turns, *ends, *ring]


def _strands():
    """Les mèches échappées qui encadrent le visage."""
    return [lock(LOOK, (-1.0, 9.0, 17.8), (-3.6, 10.8, 14.8), (-5.8, 8.8, 10.8), 0.9, 1), lock(LOOK, (1.0, 9.0, 17.8), (3.2, 10.6, 15.6), (5.8, 9.0, 13.0), 0.8, 0),
            lock(LOOK, (6.4, 4.4, 15.6), (8.0, 4.8, 8.6), (6.6, 6.0, 0.6), 0.85, 1), lock(LOOK, (-6.4, 4.4, 15.6), (-8.0, 4.8, 8.8), (-7.0, 5.8, 1.4), 0.85, 1),
            lock(LOOK, (1.0, -8.0, 7.0), (1.6, -10.4, 3.0), (3.0, -9.4, -1.6), 0.9, 0)]


def _torso():
    suit = cloth("bleu", [((0, -0.004, 0.800), 0.150, 0.112), ((0, -0.008, 0.870), 0.178, 0.130), ((0, -0.002, 0.950), 0.164, 0.116), ((0, 0.002, 1.030), 0.138, 0.104), ((0, 0.006, 1.120), 0.148, 0.114),
                          ((0, 0.010, 1.205), 0.164, 0.128), ((0, 0.002, 1.280), 0.156, 0.114), ((0, -0.012, 1.335), 0.122, 0.094), ((0, -0.030, 1.372), 0.082, 0.050)],
                 BLUE, fold=0.03, seed=4, sides=18, boxy=2.4)
    _suit_folds(suit)
    opening = decal("t_shirt", [suit], [(-0.050, 1.345), (0.050, 1.345), (0.034, 1.285), (0.000, 1.215), (-0.034, 1.285)], TEE, 0.003)
    skin = decal("decollete", [suit], [(-0.048, 1.345), (0.048, 1.345), (0.032, 1.300), (0.000, 1.282), (-0.032, 1.300)], tint(LIGHT, 0.95), 0.006)
    placket = decal("patte", [suit], [(-0.013, 1.215), (0.013, 1.215), (0.013, 0.990), (-0.013, 0.990)], tint(BLUE, 0.86), 0.004)
    pockets = [decal("poche", [suit], [(s * 0.050, 1.195), (s * 0.116, 1.195), (s * 0.114, 1.125), (s * 0.083, 1.112), (s * 0.052, 1.125)], tint(BLUE, 1.12), 0.004) for s in (-1, 1)]
    return [suit, opening, skin, placket, *pockets]


def _suit_folds(suit):
    """Ombres des flancs et de la taille, cambouis ; la peau dans l'encolure."""
    paint_where(suit, lambda p: abs(p.x) < 0.09 and p.y > -0.02 and p.z > 1.305 + abs(p.x) * 0.45, tint(LIGHT, 0.86))
    dark, deep = tint(BLUE, 0.78), tint(BLUE, 0.64)
    for toward in ((0, -1, 0), (0, 1, 0)):
        for s in (-1, 1):
            for shape, color in (([(0.180, 1.270), (0.106, 1.130), (0.120, 1.020), (0.180, 1.010)], dark), ([(0.180, 1.120), (0.070, 1.045), (0.180, 1.020)], deep), ([(0.190, 0.930), (0.060, 0.905), (0.190, 0.870)], dark)):
                paint(suit, [(s * x, z) for x, z in shape], color, toward=toward)
    stains(suit, [(0.095, 1.050, 0.026, MUD), (0.066, 1.075, 0.018, OIL), (-0.100, 1.255, 0.024, MUD), (-0.082, 1.160, 0.016, OIL), (0.050, 1.235, 0.016, MUD), (-0.095, 0.885, 0.026, DUST)])


def _harness(torso):
    """Le baudrier croisé : la grande sangle descend de l'épaule droite à la hanche gauche, avec sacoche, douilles et clés."""
    suit, parts = torso[0], []
    for start, end in (((0.112, 1.335), (-0.128, 0.985)), ((-0.112, 1.335), (0.008, 1.150))):
        parts.append(decal("baudrier", [suit], band_outline(start, end, 0.042), LEATHER, 0.010, grid=0.025))
        parts.append(decal("baudrier_dos", [suit], band_outline((start[0], 1.335), (-start[0], 1.000), 0.042), LEATHER, 0.010, toward=(0, 1, 0), grid=0.025))
    slope = lambda z: 0.112 - (1.335 - z) * 0.240 / 0.350  # l'axe de la grande sangle
    dark = tint(LEATHER, 0.78)
    for z, size, color in ((1.165, 0.036, LEATHER), (1.108, 0.028, dark), (1.066, 0.024, LEATHER), (1.028, 0.024, dark)):
        x = slope(z)
        parts.append(plate("sacoche", [(x + a * size, 0.158, z + b * size) for a, b in ((-1.1, 0.35), (0.35, 1.2), (1.1, -0.35), (-0.35, -1.2))], (0, -0.034, 0), color))
    for z in (1.222, 1.198):
        x = slope(z)
        parts.append(strap("douille", [(x + 0.034, 0.146, z - 0.022), (x - 0.034, 0.150, z + 0.022)], 0.011, 0.011, STEEL, across=(0, 1, 0)))
    for z in (1.105, 1.062):
        x = slope(z) - 0.030
        parts += [strap("petite_cle", [(x + 0.030, 0.146, z - 0.016), (x - 0.012, 0.146, z + 0.008)], 0.006, 0.005, STEEL, across=(0, 0, 1)), block("petite_cle_tete", (x - 0.018, 0.146, z + 0.012), (0.024, 0.012, 0.024), STEEL)]
    return parts


def _shoulder_straps():
    parts = []
    for s in (-1, 1):
        parts.append(strap("baudrier_epaule", [(s * 0.090, 0.140, 1.284), (s * 0.104, 0.112, 1.332), (s * 0.108, 0.060, 1.376), (s * 0.106, -0.020, 1.390), (s * 0.108, -0.080, 1.362), (s * 0.110, -0.106, 1.315)], 0.022, 0.007, LEATHER))
        parts.append(block("boucle", (s * 0.091, 0.148, 1.292), (0.056, 0.014, 0.016), STEEL))
    return parts


def _belt():
    belt = cloth("ceinture", [((0, 0, 0.955), 0.178, 0.130), ((0, 0, 0.960), 0.181, 0.133), ((0, 0, 1.005), 0.176, 0.130), ((0, 0, 1.010), 0.172, 0.126)], LEATHER, fold=0.01, sides=18, boxy=2.4)
    parts = [block("boucle_ceinture", (0, 0.140, 0.982), (0.066, 0.014, 0.062), STEEL), block("boucle_trou", (0, 0.146, 0.982), (0.042, 0.010, 0.038), tint(LEATHER, 0.7))]
    for s in (-1, 1):
        x = s * 0.190
        parts += [block("trousse", (x, 0.045, 0.880), (0.095, 0.085, 0.150), LEATHER, taper=1.05), block("trousse_poche", (x * 1.02, 0.092, 0.858), (0.075, 0.030, 0.085), tint(LEATHER, 0.86)),
                  block("trousse_dos", (s * 0.185, -0.070, 0.895), (0.080, 0.080, 0.130), tint(LEATHER, 0.86))]
        tools = ((STEEL, 0.10), ((0.30, 0.33, 0.38), 0.075), ((0.36, 0.38, 0.42), 0.055)) if s > 0 else (((0.72, 0.16, 0.14), 0.085), ((0.80, 0.70, 0.22), 0.10), ((0.72, 0.16, 0.14), 0.06))
        for i, (color, tall) in enumerate(tools):
            at = (x + (i - 1) * 0.026, 0.040 + 0.014 * (i % 2))
            parts.append(strap("outil", [(*at, 0.930), (*at, 0.950 + tall)], 0.010, 0.010, color))
    return belt, parts + _wrench()


def _wrench():
    """La clé à molette pendue devant la hanche droite."""
    x, y = 0.105, 0.148
    return [strap("cle_manche", [(x, y, 0.790), (x, y, 0.985)], 0.015, 0.006, STEEL), block("cle_oeil", (x, y, 0.785), (0.040, 0.013, 0.036), STEEL),
            plate("cle_tete", [(x - 0.018, y + 0.007, 0.980), (x + 0.020, y + 0.007, 0.980), (x + 0.036, y + 0.007, 1.015), (x + 0.028, y + 0.007, 1.050), (x + 0.008, y + 0.007, 1.040), (x + 0.012, y + 0.007, 1.014),
                                 (x - 0.010, y + 0.007, 1.014), (x - 0.012, y + 0.007, 1.044), (x - 0.034, y + 0.007, 1.040), (x - 0.034, y + 0.007, 1.005)], (0, -0.013, 0), STEEL),
            block("cle_passant", (x, y + 0.004, 0.955), (0.050, 0.020, 0.030), tint(LEATHER, 0.86))]


def _arms():
    parts = []
    for s in (-1, 1):
        arm = sleeve(BODY, s, [(-0.90, 0.054), (-0.35, 0.064), (0.06, 0.068), (0.35, 0.061), (0.60, 0.065), (0.78, 0.057), (0.90, 0.060)], BLUE, seed=8 + s)
        sleeve_folds(BODY, arm, s, BLUE, lowest=1.12)
        stains(arm, [(s * 0.215, 1.215, 0.024, MUD), (s * 0.240, 1.180, 0.014, OIL)])
        cuff = sleeve(BODY, s, [(0.84, 0.060), (0.87, 0.070), (1.06, 0.072), (1.12, 0.069)], tint(BLUE, 1.36), name="revers", seed=3 + s, fold=0.05)
        paint(cuff, [(-0.060, 0.030), (0.020, 0.000), (-0.050, -0.040)], tint(BLUE, 1.08), origin=(s * 0.292, 0, 1.095))
        parts += [arm, cuff, bare_forearm(BODY, s, LIGHT, 0.0, 0.92), *open_hand(HANDS["mara"], *hand_axis(BODY, s), s),
                  sleeve(BODY, s, [(1.80, 0.046), (1.83, 0.045), (1.96, 0.034), (2.06, 0.031)], WORK_GLOVE, name="manchette", seed=1, fold=0.03)]
    return parts


def _legs():
    parts = []
    for s in (-1, 1):
        leg = trouser(BODY, s, [(0.850, 0.088, 0.114, -0.006), (0.740, 0.094, 0.112, -0.004), (0.640, 0.084, 0.100, 0.002), (0.560, 0.081, 0.094, 0.006), (0.490, 0.073, 0.086, 0.010), (0.430, 0.078, 0.088, 0.000),
                                (0.360, 0.071, 0.086, -0.014), (0.300, 0.079, 0.090, -0.020), (0.255, 0.062, 0.072, -0.022), (0.240, 0.056, 0.064, -0.022)], BLUE, seed=20 + s)
        x = s * BODY.hip * 1.05
        leg_folds(BODY, leg, s, BLUE)
        stains(leg, [(x - 0.020, 0.315, 0.036, MUD), (x + 0.034, 0.290, 0.034, OIL), (x + s * 0.020, 0.640 if s < 0 else 0.600, 0.028, DUST if s < 0 else MUD), (x - s * 0.030, 0.425, 0.018, DUST)])
        parts.append(leg)
        if s > 0:
            knee = decal("genouillere_cousue", [leg], [(-0.038, 0.050), (0.034, 0.044), (0.038, -0.036), (0.0, -0.048), (-0.040, -0.038)], tint(BLUE, 1.42), 0.004, origin=(x, 0, 0.500), grid=0.018)
            stains(knee, [(x, 0.480, 0.018, MUD)])
            parts.append(knee)
    return parts


def _boots():
    look = ShoeLook(upper=(0.38, 0.34, 0.27), toe=(0.37, 0.29, 0.22), sole=(0.27, 0.23, 0.18), lace=(0.36, 0.23, 0.16), shaft=0.275, accent=(0.36, 0.33, 0.28))
    parts = [part for s in (-1, 1) for part in shoe(look, s * BODY.hip * 1.08, s)]
    patches = [(s * BODY.hip * 1.08 + dx, z, size, color) for s in (-1, 1) for dx, z, size, color in ((-0.030, 0.215, 0.016, MUD), (0.036, 0.170, 0.018, DUST), (0.030, 0.090, 0.016, MUD), (-0.028, 0.060, 0.016, DUST))]
    for part in parts:
        if part.name.startswith(("tige", "empeigne")):
            stains(part, patches)
    return parts
