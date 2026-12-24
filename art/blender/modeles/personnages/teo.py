"""Teo Brandt : sweat à capuche déchiré, mitaines, jean troué, gros sac à dos.

Référence : art/concepts/personnages/teo-brandt.jpg. Taille 1,80 m.
"""
import math
import random

from lowpoly.figure.anatomy import Build, bare_forearm, block, neck, side_of, sleeve, strap, trouser
from lowpoly.figure.cloth import cloth, tint
from lowpoly.figure.decal import decal
from lowpoly.figure.hair import cap, lock
from lowpoly.figure.hands import hand_axis, open_hand
from lowpoly.figure.head import HeadLook, head, place
from lowpoly.figure.hood import hood
from lowpoly.figure.paint import paint, paint_where
from lowpoly.figure.rig import bind, skeleton, tag
from lowpoly.figure.shoes import ShoeLook, shoe
from lowpoly.survivor_arms import HANDS, LIGHT

CENTERED = False
SMOOTH_DEG = 32
OUTLINE_THICKNESS = 0.0035
VIEW = (0.55, 1.0, 0.12)

BODY = Build(shoulder=(0.178, -0.010, 1.392))
HOODIE, JEANS, SHIRT = (0.27, 0.29, 0.35), (0.25, 0.28, 0.31), (0.21, 0.19, 0.18)
CANVAS, RUST = (0.52, 0.46, 0.36), (0.52, 0.34, 0.21)
LOOK = HeadLook(skin=LIGHT, hair=(0.13, 0.15, 0.16), brow=0.62, brow_drop=-0.35, lid=0.25, jaw=1.0, frown=0.45)


def rig():
    return skeleton(BODY)


def build():
    legs = _legs()
    torso = _torso()
    return bind([*tag("head", _head()), *tag("torso", [neck(BODY, LIGHT, 0.047), *torso, *_front(torso[0])]), *tag("chest", _hood()), *tag("pack", _backpack()),
                 *tag("arm", _arms()), *tag("torso", legs[:1]), *tag("leg", [*legs[1:], *_shoes()])], BODY)


def _head():
    parts = head(LOOK, (0, 0, BODY.chin))
    hair = [cap(LOOK, (17.0, 16.5, 15.2, 12.8, 9.5, 5.5, 4.0), puff=1.3), *_locks()]
    place(hair, (0, 0, BODY.chin))
    return [*parts, *hair]


def _locks():
    """Frange en bataille, tempes, épis du dessus et nuque : (racine, pli, pointe, largeur, ton)."""
    fringe = [((-4.8, 7.4, 20.0), (-5.0, 10.2, 16.4), (-3.6, 10.4, 12.6), 1.5, 1), ((-2.4, 8.2, 20.8), (-2.2, 11.4, 16.8), (-0.4, 11.4, 12.9), 1.6, 2),
              ((0.4, 8.4, 21.0), (1.0, 11.4, 17.2), (3.0, 11.0, 13.4), 1.6, 1), ((3.0, 7.8, 20.6), (4.2, 10.4, 16.8), (5.8, 9.2, 12.4), 1.6, 0),
              ((-0.6, 8.6, 20.8), (-1.0, 11.6, 17.4), (-2.2, 11.6, 14.2), 1.2, 0)]
    crown = [*_layer(9, 3.0, 22.3, 7.6, 20.9, 8.9, 18.4, 3.0, 1), *_layer(8, 1.0, 23.0, 5.0, 23.0, 7.6, 21.2, 2.7, 2),
             ((-1.0, -1.0, 22.8), (-3.0, 1.6, 24.0), (-4.6, 5.2, 24.0), 2.0, 1), ((1.6, 0.0, 22.8), (4.4, 1.4, 24.0), (8.2, 2.4, 23.4), 2.1, 2),
             ((1.0, -3.4, 22.6), (3.6, -5.2, 23.4), (7.6, -6.4, 22.4), 2.2, 0)]
    sides = []
    for s in (-1, 1):
        sides += [((s * 5.8, 4.0, 19.4), (s * 8.6, 4.8, 15.0), (s * 8.2, 5.6, 9.6), 1.5, 1), ((s * 6.2, 1.2, 19.6), (s * 9.4, 1.6, 15.2), (s * 9.6, 2.2, 10.8), 1.5, 0),
                  ((s * 6.2, -2.2, 19.4), (s * 9.8, -2.8, 15.0), (s * 11.0, -2.6, 11.2), 1.7, 2), ((s * 5.4, -5.0, 18.6), (s * 8.8, -7.0, 13.4), (s * 9.4, -7.6, 7.6), 1.8, 1),
                  ((s * 3.4, -7.0, 17.0), (s * 5.4, -11.0, 11.0), (s * 6.0, -10.6, 3.4), 1.9, 0), ((s * 6.0, 0.0, 20.6), (s * 9.0, -0.6, 19.4), (s * 12.0, 0.6, 18.4), 1.4, 1)]
    nape = [((0, -8.0, 17.0), (0.2, -12.2, 10.6), (-0.8, -11.2, 2.6), 2.0, 1), ((-1.6, -8.0, 19.0), (-2.4, -12.4, 15.6), (-4.6, -14.0, 12.0), 1.8, 2),
            ((1.8, -8.0, 19.0), (2.6, -12.4, 15.0), (4.6, -13.6, 10.8), 1.8, 1)]
    return [lock(LOOK, *spec) for spec in fringe + crown + sides + nape]


def _layer(count, root, root_z, bend, bend_z, tip, tip_z, width, seed):
    """Une couche de mèches couchées sur le crâne, balayées dans le même sens, pointes à peine relevées."""
    rng = random.Random(seed)
    locks = []
    for i in range(count):
        a = 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / count
        at = lambda angle, r, z: (r * 1.02 * math.sin(angle), r * 1.14 * math.cos(angle) - 0.8, z)
        locks.append((at(a, root, root_z), at(a + 0.30, bend, bend_z), at(a + 0.72, tip + rng.uniform(-0.4, 1.4), tip_z + rng.uniform(-0.8, 1.0)), width * rng.uniform(0.85, 1.1), i % 3))
    return locks


def _torso():
    """Le sweat, son bord-côte, et le t-shirt sombre en lambeaux qui dépasse."""
    sweat = cloth("sweat", [((0, 0.000, 0.965), 0.178, 0.128), ((0, 0.004, 1.000), 0.200, 0.148), ((0, 0.004, 1.080), 0.198, 0.142), ((0, 0.002, 1.180), 0.196, 0.138),
                            ((0, 0.000, 1.290), 0.200, 0.138), ((0, -0.006, 1.360), 0.182, 0.126), ((0, -0.016, 1.412), 0.142, 0.102), ((0, -0.034, 1.446), 0.096, 0.050)],
                  HOODIE, fold=0.035, seed=4, sides=18, boxy=2.7)
    rib = cloth("bord_cote", [((0, 0, 0.915), 0.184, 0.132), ((0, 0, 0.940), 0.186, 0.134), ((0, 0, 0.975), 0.182, 0.130)], tint(HOODIE, 1.18), fold=0.02, torn=(0.022, 0), seed=9, sides=18, boxy=2.7)
    shirt = cloth("t_shirt", [((0, 0, 0.850), 0.182, 0.132), ((0, 0, 0.890), 0.178, 0.128), ((0, 0, 0.950), 0.172, 0.122)], SHIRT, fold=0.04, torn=(0.075, 0), seed=2, sides=18, boxy=2.6)
    return [sweat, rib, shirt]


def _creases(sweat):
    """Les ombres du sweat : sous les bras, en éventail vers la poche, sous la capuche."""
    dark, deep = tint(HOODIE, 0.80), tint(HOODIE, 0.66)
    paint_where(sweat, lambda p: abs(p.x) < 0.10 and p.y > -0.03 and p.z > 1.380 + abs(p.x) * 0.45, tint(LIGHT, 0.86))  # le haut du buste, dans le col
    for s in (-1, 1):
        for shape, color in (([(0.205, 1.330), (0.118, 1.190), (0.150, 1.020), (0.205, 1.010)], dark), ([(0.205, 1.260), (0.158, 1.130), (0.205, 1.030)], deep),
                             ([(0.098, 1.300), (0.052, 1.150), (0.086, 1.185)], dark), ([(0.200, 1.010), (0.110, 0.984), (0.200, 0.965)], deep)):
            paint(sweat, [(s * x, z) for x, z in shape], color)
            paint(sweat, [(s * x, z) for x, z in shape], color, toward=(0, 1, 0))
    paint(sweat, [(-0.036, 1.330), (0.036, 1.330), (0.004, 1.262)], dark)
    paint(sweat, [(-0.045, 1.230), (0.012, 1.140), (-0.030, 1.150)], tint(HOODIE, 1.10))


def _front(sweat):
    """Encolure, poche kangourou, cordons, bretelles du sac."""
    _creases(sweat)
    pocket = [(-0.095, 0.985), (0.095, 0.985), (0.118, 1.055), (0.078, 1.130), (0.030, 1.128), (0.012, 1.118), (-0.004, 1.130), (-0.078, 1.130), (-0.118, 1.055)]
    parts = [decal("encolure", [sweat], [(-0.070, 1.420), (0.070, 1.420), (0.044, 1.365), (0.000, 1.315), (-0.042, 1.365)], SHIRT, 0.003),
             decal("gorge", [sweat], [(-0.050, 1.420), (0.050, 1.420), (0.026, 1.374), (0.010, 1.380), (-0.004, 1.364), (-0.024, 1.378)], tint(LIGHT, 0.86), 0.006),
             decal("poche", [sweat], pocket, tint(HOODIE, 1.14), 0.009)]
    for s in (-1, 1):
        x = s * 0.040
        parts.append(strap("cordon", [(x * 1.0, 0.146, 1.388), (x * 1.1, 0.158, 1.345), (x * 1.25, 0.152, 1.270), (x * 1.1, 0.153, 1.205), (x, 0.152, 1.185)], 0.0055, 0.0045, (0.60, 0.56, 0.53)))
        parts += _pack_strap(s)
    return parts


def _pack_strap(s):
    webbing = tint(CANVAS, 0.62)
    pad = [(s * 0.128, 0.142, 1.215), (s * 0.130, 0.140, 1.290), (s * 0.132, 0.126, 1.365), (s * 0.140, 0.085, 1.432), (s * 0.144, 0.020, 1.474), (s * 0.140, -0.060, 1.468), (s * 0.126, -0.140, 1.420)]
    tail = [(s * 0.128, 0.146, 1.225), (s * 0.136, 0.150, 1.130), (s * 0.140, 0.152, 1.045)]
    band, bare = strap("bretelle", pad, 0.029, 0.010, CANVAS), tint(CANVAS, 1.22)
    for z, shape, color in ((1.375, [(-0.030, 0.020), (0.010, 0.026), (0.024, -0.010), (-0.008, -0.030)], bare), (1.330, [(-0.004, 0.012), (0.030, 0.016), (0.030, -0.018), (0.006, -0.010)], RUST),
                            (1.245, [(-0.030, 0.012), (0.004, 0.022), (0.030, 0.004), (0.030, -0.030), (-0.030, -0.030)], RUST)):
        paint(band, shape, color, origin=(s * 0.130, 0, z))
    return [band, strap("sangle_sac", tail, 0.013, 0.005, webbing),
            strap("sangle_flanc", [(s * 0.136, 0.146, 1.190), (s * 0.198, 0.060, 1.120), (s * 0.196, -0.060, 1.060), (s * 0.150, -0.150, 1.020)], 0.013, 0.006, webbing, across=(0, 0, 1)),
            block("boucle", (s * 0.129, 0.153, 1.205), (0.042, 0.012, 0.036), (0.45, 0.47, 0.50))]


def _hood():
    """La capuche rabattue, et sa poche qui pend derrière, contre le sac."""
    bag = cloth("capuche_fond", [((0, -0.140, 1.320), 0.060, 0.030), ((0, -0.150, 1.360), 0.105, 0.045), ((0, -0.140, 1.430), 0.115, 0.050), ((0, -0.125, 1.480), 0.090, 0.040)], tint(HOODIE, 0.94), fold=0.05, seed=6)
    return [hood(tint(HOODIE, 1.04), BODY.chin), bag]


def _arms():
    """À droite, manche longue déchirée au poignet ; à gauche, manche en lambeaux et bandage."""
    right = [sleeve(BODY, 1, [(-0.90, 0.060), (-0.35, 0.074), (0.06, 0.079), (0.40, 0.071), (0.62, 0.076), (0.82, 0.064), (1.00, 0.071), (1.18, 0.062), (1.42, 0.069), (1.62, 0.060), (1.74, 0.066), (1.80, 0.054)], HOODIE, seed=11),
             sleeve(BODY, 1, [(1.74, 0.050), (1.86, 0.047), (2.02, 0.046)], tint(HOODIE, 1.18), name="poignet", torn=(0, 0.018), seed=5, fold=0.03),
             bare_forearm(BODY, 1, LIGHT, 0.6), *open_hand(HANDS["teo"], *hand_axis(BODY, 1), 1)]
    left = [sleeve(BODY, -1, [(-0.90, 0.060), (-0.35, 0.074), (0.06, 0.079), (0.40, 0.071), (0.62, 0.077), (0.84, 0.066), (1.02, 0.074), (1.22, 0.068), (1.46, 0.078)], HOODIE, torn=(0, 0.045), seed=12),
            bare_forearm(BODY, -1, LIGHT, 0.2), *open_hand(HANDS["teo"], *hand_axis(BODY, -1), -1),
            *(sleeve(BODY, -1, [(a, 0.037), (a + 0.05, 0.041), (a + 0.15, 0.040), (a + 0.19, 0.036)], tint((0.52, 0.48, 0.42), k), name=f"bandage_{i}", seed=i, fold=0.07)
              for i, (a, k) in enumerate(((1.64, 0.92), (1.75, 1.05), (1.86, 0.96))))]
    patch = decal("coudiere", [right[0]], [(-0.030, 0.045), (0.018, 0.052), (0.034, 0.010), (0.022, -0.048), (-0.026, -0.040)], (0.42, 0.37, 0.35), 0.005,
                  toward=(-1, -0.25, 0), origin=(0.34, -0.02, 1.16), grid=0.02)
    _sleeve_folds(right[0], 1)
    _sleeve_folds(left[0], -1)
    return right + left + [patch, *_shoulder_tear(right[0])]


def _sleeve_folds(sleeve_, side):
    """Plis en dents de scie au creux du coude, ombre sous le bras, usure plus claire."""
    dark, light = tint(HOODIE, 0.74), tint(HOODIE, 1.12)
    x = lambda z: side * (BODY.shoulder[0] + (BODY.shoulder[2] - z) * 0.55)
    for toward in ((0, -1, 0), (0, 1, 0)):
        for z, shape, color in ((1.330, [(-0.070, 0.030), (0.004, -0.050), (-0.070, -0.070)], dark), (1.235, [(-0.075, 0.020), (0.030, -0.008), (-0.070, -0.022)], dark),
                                (1.165, [(0.080, 0.026), (-0.028, 0.002), (0.080, -0.014)], dark), (1.105, [(-0.080, 0.018), (0.024, -0.006), (-0.076, -0.026)], dark),
                                (1.040, [(0.080, 0.020), (-0.020, -0.004), (0.080, -0.020)], dark), (1.290, [(0.010, 0.030), (0.058, 0.004), (0.030, -0.040)], light)):
            paint(sleeve_, [(side * a, b) for a, b in shape], color, toward=toward, origin=(x(z), 0, z))


def _shoulder_tear(sleeve_):
    """La déchirure de l'épaule droite : la peau, sous un bord noirci."""
    look = dict(toward=(-0.75, -0.45, -0.55), origin=(0.205, 0.0, 1.415), grid=0.015)
    return [decal("dechirure_bord", [sleeve_], [(-0.050, 0.006), (-0.022, 0.026), (0.004, 0.018), (0.030, 0.030), (0.054, -0.004), (0.026, -0.014), (0.000, -0.026), (-0.028, -0.016)], tint(HOODIE, 0.45), 0.002, **look),
            decal("dechirure", [sleeve_], [(-0.038, 0.005), (-0.018, 0.017), (0.004, 0.009), (0.026, 0.020), (0.040, -0.002), (0.018, -0.008), (0.000, -0.017), (-0.022, -0.009)], tint(LIGHT, 0.95), 0.0035, **look)]


def _legs():
    hips = cloth("bassin", [((0, -0.004, 0.785), 0.150, 0.108), ((0, -0.004, 0.850), 0.172, 0.120), ((0, 0, 0.930), 0.168, 0.118)], JEANS, fold=0.02, seed=1, sides=16)
    parts = [hips]
    for s in (-1, 1):
        leg = trouser(BODY, s, [(0.860, 0.090, 0.114, -0.004), (0.760, 0.098, 0.112, -0.002), (0.670, 0.084, 0.098, 0.004), (0.610, 0.088, 0.098, 0.002), (0.530, 0.070, 0.086, 0.012),
                                (0.475, 0.076, 0.084, 0.008), (0.425, 0.066, 0.078, -0.004), (0.350, 0.073, 0.088, -0.016), (0.270, 0.062, 0.076, -0.020), (0.215, 0.070, 0.082, -0.018),
                                (0.170, 0.058, 0.070, -0.020), (0.128, 0.066, 0.078, -0.016)],
                      JEANS, torn=(0, 0.014), seed=20 + s, fold=0.045)
        _leg_folds(leg, s)
        parts.append(leg)
        parts += _wear(leg, s)
        x = s * 0.150  # les bretelles tombées, en boucle
        parts.append(strap("bretelle_tombee", [(x * 0.80, 0.108, 0.935), (x * 0.95, 0.122, 0.830), (x * 1.12, 0.112, 0.730), (x * 1.32, 0.040, 0.690), (x * 1.36, -0.040, 0.740), (x * 1.22, -0.070, 0.900)],
                           0.013, 0.005, (0.33, 0.35, 0.36)))
    return parts


def _leg_folds(leg, s):
    """Plis du jean : éventail à l'entrejambe, cassures du genou et de la cheville ; boue en bas."""
    dark, deep, light, mud = tint(JEANS, 0.78), tint(JEANS, 0.64), tint(JEANS, 1.22), (0.33, 0.26, 0.21)
    x = s * BODY.hip * 1.04
    front = ((0.800, [(-0.090, 0.040), (0.060, 0.000), (-0.080, -0.010)], dark), (0.745, [(-0.095, 0.020), (0.020, -0.030), (-0.090, -0.100)], deep),
             (0.450, [(-0.080, 0.016), (0.040, -0.004), (-0.080, -0.026)], dark), (0.545, [(0.090, 0.022), (-0.004, 0.004), (0.090, -0.012)], dark),
             (0.350, [(0.090, 0.060), (0.010, -0.070), (0.090, -0.100)], dark), (0.225, [(-0.080, 0.022), (0.036, 0.000), (-0.080, -0.016)], deep),
             (0.180, [(0.080, 0.018), (-0.020, -0.002), (0.080, -0.018)], dark), (0.700, [(0.010, 0.050), (0.044, 0.010), (0.022, -0.060), (-0.006, -0.020)], light),
             (0.390, [(-0.010, 0.030), (0.026, 0.020), (0.012, -0.050), (-0.022, -0.030)], light), (0.135, [(-0.080, 0.006), (0.000, 0.022), (0.080, 0.002), (0.080, -0.040), (-0.080, -0.040)], mud))
    back = ((0.520, [(-0.090, 0.018), (0.050, 0.000), (-0.090, -0.018)], dark), (0.460, [(0.090, 0.018), (-0.040, -0.002), (0.090, -0.020)], deep),
            (0.300, [(-0.080, 0.050), (0.020, -0.020), (-0.080, -0.060)], dark), (0.135, [(-0.080, 0.010), (0.010, 0.018), (0.080, 0.004), (0.080, -0.040), (-0.080, -0.040)], mud))
    for toward, folds in (((0, -1, 0), front), ((0, 1, 0), back)):
        for z, shape, color in folds:
            paint(leg, [(s * a, b) for a, b in shape], color, toward=toward, origin=(x, 0, z))


def _wear(leg, s):
    """Trous, rustine et taches : pas les mêmes à gauche et à droite."""
    x = s * BODY.hip * 1.04
    hole = [(-0.040, 0.004), (-0.012, 0.016), (0.030, 0.010), (0.044, -0.004), (0.010, -0.014), (-0.022, -0.012)]
    at = lambda dz, dx=0.0: (x + dx, 0, dz)
    if s > 0:
        return [decal("trou", [leg], hole, tint(LIGHT, 0.92), 0.003, origin=at(0.490)), decal("rustine", [leg], [(-0.040, 0.048), (0.038, 0.052), (0.044, -0.046), (-0.036, -0.050)], tint(JEANS, 1.28), 0.004, origin=at(0.585)),
                decal("trou", [leg], [(-0.018, 0.008), (0.022, 0.008), (0.004, -0.014)], tint(LIGHT, 0.92), 0.003, origin=at(0.665))]
    return [decal("trou", [leg], hole, tint(LIGHT, 0.92), 0.003, origin=at(0.520)), decal("rustine", [leg], [(-0.020, 0.032), (0.022, 0.034), (0.020, -0.030), (-0.022, -0.028)], (0.40, 0.34, 0.33), 0.004, origin=at(0.660, -0.02)),
            decal("tache", [leg], [(-0.012, 0.030), (0.010, 0.022), (0.014, -0.022), (-0.006, -0.034), (-0.018, -0.006)], (0.33, 0.25, 0.19), 0.0015, origin=at(0.300))]


def _shoes():
    look = ShoeLook(upper=(0.35, 0.34, 0.33), toe=(0.53, 0.47, 0.42), sole=(0.33, 0.28, 0.25), lace=(0.60, 0.55, 0.50), accent=(0.29, 0.29, 0.30))
    return [part for s in (-1, 1) for part in shoe(look, s * BODY.hip * 1.09, s)]


def _backpack():
    """Sac de toile : rabat, deux poches superposées, corde qui pend."""
    dark, y = tint(CANVAS, 0.80), -0.265
    parts = [block("sac", (0, y, 1.200), (0.330, 0.190, 0.440), CANVAS), block("rabat", (0, y - 0.008, 1.425), (0.350, 0.225, 0.090), dark),
             block("fond_sac", (0, y, 0.985), (0.320, 0.185, 0.060), tint(CANVAS, 0.55)),
             block("poche_haut", (0, y - 0.115, 1.290), (0.200, 0.075, 0.130), dark), block("poche_haut_rabat", (0, y - 0.122, 1.345), (0.212, 0.080, 0.045), CANVAS),
             block("poche_bas", (0, y - 0.120, 1.100), (0.230, 0.085, 0.160), dark), block("poche_bas_rabat", (0, y - 0.128, 1.170), (0.242, 0.090, 0.055), CANVAS)]
    for k, x, z, shape, color in ((1, -0.090, 1.440, [(-0.060, 0.030), (0.050, 0.040), (0.070, 0.000), (-0.020, -0.030)], tint(CANVAS, 1.12)), (0, 0.130, 1.060, [(-0.040, 0.050), (0.040, 0.070), (0.040, -0.060), (-0.010, -0.050)], RUST),
                                  (4, 0.060, 1.345, [(-0.030, 0.010), (0.034, 0.022), (0.040, -0.018), (-0.010, -0.024)], RUST), (6, 0.070, 1.172, [(-0.040, 0.024), (0.050, 0.028), (0.050, -0.030), (-0.010, -0.020)], tint(CANVAS, 1.15)),
                                  (3, -0.060, 1.250, [(-0.040, 0.020), (0.020, 0.010), (0.030, -0.030), (-0.040, -0.030)], tint(CANVAS, 0.66)), (5, -0.070, 1.060, [(-0.050, 0.030), (0.030, 0.006), (0.040, -0.050), (-0.050, -0.050)], RUST)):
        paint(parts[k], shape, color, toward=(0, 1, 0), origin=(x, 0, z))
    for s in (-1, 1):
        parts += [block("poche_cote", (s * 0.190, y + 0.010, 1.110), (0.070, 0.130, 0.180), dark), block("poche_cote_rabat", (s * 0.194, y + 0.010, 1.195), (0.080, 0.142, 0.050), CANVAS),
                  strap("sangle_poche", [(s * 0.234, y + 0.010, 1.215), (s * 0.236, y + 0.010, 1.150), (s * 0.232, y + 0.010, 1.090)], 0.012, 0.005, tint(CANVAS, 0.5), across=(0, 1, 0))]
    parts += [decal("ecusson", [parts[4], parts[3]], [(0, 0.030), (0.024, 0), (0, -0.030), (-0.024, 0)], (0.52, 0.24, 0.22), 0.004, toward=(0, 1, 0), origin=(0, 0, 1.285)),
              decal("rouille", [parts[6]], [(-0.080, 0.014), (-0.030, 0.020), (0.010, 0.006), (-0.020, -0.018), (-0.070, -0.014)], RUST, 0.0015, toward=(0, 1, 0), origin=(0, 0, 1.165))]
    for i, reach in enumerate((0.15, 0.21, 0.26)):
        x = 0.120 + 0.018 * i
        parts.append(strap("corde", [(x, y + 0.03, 0.990), (x + 0.010, y + 0.040, 0.990 - reach * 0.6), (x + 0.026, y + 0.048, 0.990 - reach * 0.93), (x + 0.045, y + 0.050, 0.990 - reach), (x + 0.066, y + 0.048, 0.990 - reach * 0.93), (x + 0.080, y + 0.045, 0.990 - reach * 0.6), (x + 0.085, y + 0.03, 1.010)], 0.008, 0.008, (0.55, 0.40, 0.24)))
    return parts
