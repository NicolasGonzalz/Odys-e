"""Ilian Sorel : long manteau délavé au col relevé, blouse de laboratoire en lambeaux, gilet, lunettes rondes fêlées.

Référence : art/concepts/personnages/ilian-sorel.jpg. Taille 1,88 m.
"""
from math import cos, pi, sin

from lowpoly.figure.anatomy import Build, block, neck, sleeve, strap, trouser
from lowpoly.figure.cloth import cloth, tint
from lowpoly.figure.collar import collar
from lowpoly.figure.decal import decal
from lowpoly.figure.folds import leg_folds, sleeve_folds, stains
from lowpoly.figure.gear import arm_band
from lowpoly.figure.hair import cap, lock
from lowpoly.figure.hands import hand_axis, open_hand
from lowpoly.figure.head import HeadLook, head, place
from lowpoly.figure.paint import paint, paint_where
from lowpoly.figure.plate import hoop, open_coat, plate
from lowpoly.figure.rig import bind, skeleton, tag
from lowpoly.figure.shoes import ShoeLook, shoe
from lowpoly.survivor_arms import HANDS, PALE

CENTERED = False
SMOOTH_DEG = 32
OUTLINE_THICKNESS = 0.0035
VIEW = (0.55, 1.0, 0.12)

BODY = Build(chin=1.540, shoulder=(0.182, -0.010, 1.420), elbow=(0.335, -0.030, 1.170), wrist=(0.446, 0.030, 0.945), hip=0.092, knee=0.525)
COAT, CREAM, VEST, SHIRT, TROUSERS = (0.35, 0.34, 0.29), (0.80, 0.77, 0.66), (0.20, 0.16, 0.17), (0.45, 0.44, 0.35), (0.29, 0.30, 0.26)
LEATHER, STEEL, RUST, GOLD = (0.38, 0.26, 0.19), (0.48, 0.48, 0.49), (0.40, 0.28, 0.20), (0.38, 0.31, 0.16)
LOOK = HeadLook(skin=PALE, hair=(0.37, 0.36, 0.33), iris=(0.34, 0.46, 0.46), jaw=0.82, width=0.92, brow=0.60, brow_drop=0.25, lips=0.6, lip_color=tint(PALE, 0.80), lid=0.20, frown=0.18)
# Grand col relevé, du bas du revers à la nuque (voir figure/collar.py).
COLLAR = (((0.074, 0.142, 1.205), (0.080, 0.152, 1.225), (0.140, 0.158, 1.285), (0.128, 0.146, 1.280)), ((0.060, 0.138, 1.330), (0.068, 0.150, 1.352), (0.172, 0.142, 1.372), (0.158, 0.130, 1.360)),
          ((0.060, 0.126, 1.378), (0.070, 0.136, 1.400), (0.138, 0.130, 1.385), (0.126, 0.118, 1.376)), ((0.070, 0.092, 1.420), (0.084, 0.106, 1.462), (0.176, 0.106, 1.430), (0.160, 0.094, 1.420)),
          ((0.076, 0.010, 1.450), (0.104, 0.014, 1.556), (0.164, 0.004, 1.470), (0.146, 0.002, 1.450)), ((0.062, -0.070, 1.450), (0.084, -0.092, 1.585), (0.122, -0.128, 1.480), (0.106, -0.110, 1.450)),
          ((0.000, -0.088, 1.450), (0.000, -0.114, 1.592), (0.000, -0.152, 1.485), (0.000, -0.128, 1.450)))


def rig():
    return skeleton(BODY)


def build():
    legs, coat = _legs(), _coats()
    return bind([*tag("head", _head()), *tag("torso", [neck(BODY, PALE, 0.045), *_waistcoat()]), *tag("coat", coat), *tag("chest", [collar(COAT, COLLAR), *_harness()]), *tag("hips", [*_belt(), *_pockets()]),
                 *tag("arm", _arms()), *tag("leg", [*legs, *_boots()])], BODY)


def _head():
    parts = head(LOOK, (0, 0, 0), 100)  # en centimètres : la barbe se peint avant la mise en place
    hair = [cap(LOOK, (18.0, 17.4, 16.4, 12.6, 9.6, 5.6, 4.4), puff=0.9), *_swept()]
    paint_where(parts[0], lambda p: p.z < 5.6 and p.y > -1.0, (PALE[0] * 0.86, PALE[1] * 0.90, PALE[2] * 0.96), name="barbe", bare=True)
    _wrinkles(parts[0])
    everything = [*parts, *hair, *_glasses()]
    place(everything, (0, 0, BODY.chin), 1.0)
    return everything


def _wrinkles(skull):
    """Front plissé, sillons du nez à la bouche, joues creuses."""
    line = tint(PALE, 0.70)
    for s in (-1, 1):
        for w, z in ((3.0, 15.4), (2.4, 14.5)):
            paint(skull, [(0, z + 0.02), (0, z + 0.26), (s * w, z)], line, name="ride")
        paint(skull, [(s * 3.4, 7.6), (s * 6.6, 9.0), (s * 5.4, 4.6)], tint(PALE, 0.80), name="joue")
        paint(skull, [(s * 1.9, 6.7), (s * 2.25, 6.6), (s * 3.4, 4.3), (s * 3.1, 4.2)], line, name="ride")


def _swept():
    """Cheveux gris rejetés en arrière, en mèches pointues, plus hauts devant."""
    locks = []
    for s in (-1, 1):
        for root, bend, tip, width, tone in (((1.4, 8.4, 18.4), (2.0, 7.0, 23.4), (3.6, 0.6, 25.0), 1.9, 2), ((3.8, 7.6, 18.0), (5.0, 5.0, 22.6), (7.4, -1.4, 23.2), 1.9, 1), ((5.8, 5.4, 17.0), (7.4, 2.4, 20.6), (9.8, -4.0, 20.8), 1.8, 0),
                                             ((6.8, 2.6, 15.0), (8.4, -1.4, 17.4), (10.6, -7.6, 17.2), 1.8, 2), ((7.2, -0.6, 12.6), (8.6, -5.0, 14.0), (9.8, -10.6, 12.6), 1.8, 1), ((6.4, -4.4, 9.6), (7.2, -8.8, 9.6), (7.4, -12.6, 6.4), 1.8, 0),
                                             ((1.6, 1.0, 22.0), (2.4, -4.0, 23.8), (4.4, -10.2, 22.4), 2.4, 1), ((4.4, -1.6, 20.8), (5.8, -6.6, 21.0), (7.6, -12.0, 18.4), 2.3, 2), ((2.4, -7.0, 18.0), (3.6, -11.0, 15.0), (4.4, -13.6, 10.6), 2.3, 0)):
            locks.append(lock(LOOK, *((s * p[0], p[1], p[2]) for p in (root, bend, tip)), width, tone))
    loose = [((0.6, 8.6, 18.6), (-0.4, 8.0, 24.0), (-2.6, 4.0, 26.4), 1.7, 1), ((3.2, 8.4, 18.4), (4.4, 10.0, 16.4), (4.2, 10.0, 13.4), 0.9, 1), ((-3.4, 8.0, 18.4), (-5.4, 8.8, 21.4), (-8.0, 7.6, 21.8), 1.3, 2),
             ((0, -7.0, 20.0), (0, -12.0, 17.4), (0.6, -14.2, 12.4), 2.4, 1), ((0, -9.0, 11.0), (0, -11.8, 7.0), (-0.6, -11.6, 3.0), 2.4, 0)]
    return locks + [lock(LOOK, *spec) for spec in loose]


def _glasses():
    """Monture ronde ; le verre gauche est fêlé."""
    frame, parts = (0.23, 0.18, 0.16), []
    for s in (-1, 1):
        parts += [hoop("lunettes", (s * 3.25, 10.7, 10.25), 2.50, 0.15, frame, sides=16), strap("branche", [(s * 5.5, 10.4, 10.6), (s * 6.9, 8.0, 10.8), (s * 7.7, 0.4, 11.0)], 0.14, 0.12, frame, across=(0, 0, 1)),
                  plate("reflet", [(s * 3.25 - 1.5, 10.72, 11.2), (s * 3.25 - 0.9, 10.72, 11.75), (s * 3.25 + 0.2, 10.72, 11.95), (s * 3.25 - 1.3, 10.72, 10.5)], (0, -0.06, 0), (0.82, 0.86, 0.86))]
    parts.append(strap("pont", [(-1.0, 10.8, 10.7), (0, 11.2, 11.1), (1.0, 10.8, 10.7)], 0.16, 0.14, frame, across=(0, 0, 1)))
    for a, b in (((-3.0, 10.4), (-4.3, 12.0)), ((-3.0, 10.4), (-1.6, 9.0)), ((-3.0, 10.4), (-4.9, 9.4)), ((-3.6, 9.9), (-3.4, 8.2))):
        parts.append(strap("felure", [(a[0], 10.8, a[1]), (b[0], 10.8, b[1])], 0.07, 0.05, (0.30, 0.30, 0.31), across=(0, 0, 1)))
    return parts


def _waistcoat():
    """Chemise ouverte et gilet sombre à éclats dorés, trois boutons."""
    vest = cloth("gilet", [((0, 0, 0.985), 0.158, 0.112), ((0, 0.002, 1.060), 0.156, 0.114), ((0, 0.004, 1.180), 0.164, 0.120), ((0, 0.002, 1.300), 0.170, 0.120), ((0, -0.006, 1.380), 0.150, 0.106), ((0, -0.020, 1.430), 0.100, 0.066)],
                 VEST, fold=0.02, torn=(0.012, 0), seed=3, sides=18, boxy=2.6)
    paint_where(vest, lambda p: abs(p.x) < 0.09 and p.y > -0.02 and p.z > 1.385, tint(PALE, 0.86))
    stains(vest, [(x, z, 0.014, GOLD) for x, z in ((0.040, 1.240), (-0.046, 1.210), (0.052, 1.130), (-0.034, 1.090), (-0.050, 1.300), (0.030, 1.050))])
    parts = [vest, decal("chemise", [vest], [(-0.066, 1.412), (0.066, 1.412), (0.040, 1.330), (0.000, 1.255), (-0.040, 1.330)], SHIRT, 0.004), decal("gorge", [vest], [(-0.046, 1.415), (0.046, 1.415), (0.022, 1.365), (0.000, 1.322), (-0.022, 1.365)], tint(PALE, 0.86), 0.007)]
    parts += [decal("bouton", [vest], [(0.010 * cos(a), z + 0.010 * sin(a)) for a in (2 * pi * i / 8 for i in range(8))], STEEL, 0.007) for z in (1.215, 1.145, 1.075)]
    return parts


def _belt():
    return [cloth("ceinture", [((0, 0, 0.970), 0.160, 0.114), ((0, 0, 0.975), 0.164, 0.118), ((0, 0, 1.012), 0.162, 0.116), ((0, 0, 1.017), 0.158, 0.112)], LEATHER, fold=0.0, sides=18, boxy=2.5),
            block("boucle", (0, 0.122, 0.994), (0.058, 0.014, 0.052), STEEL), block("boucle_creux", (0.004, 0.128, 0.994), (0.036, 0.010, 0.032), tint(LEATHER, 0.8))]


def _coats():
    lab = open_coat("blouse", [(1.440, -0.012, 0.130, 0.088, 0.040), (1.380, -0.004, 0.176, 0.122, 0.050), (1.240, 0.002, 0.186, 0.136, 0.056), (1.000, 0.002, 0.182, 0.136, 0.060), (0.800, 0.000, 0.196, 0.146, 0.074), (0.610, 0.000, 0.208, 0.156, 0.090)],
                    CREAM, tint(CREAM, 0.72), torn=0.060, seed=4, columns=21)
    paint_where(lab, lambda p: p.z < 0.655, tint(RUST, 1.5))
    coat = open_coat("manteau", [(1.462, -0.022, 0.120, 0.086, 0.066), (1.405, -0.012, 0.178, 0.122, 0.086), (1.250, 0.000, 0.206, 0.152, 0.104), (1.000, 0.000, 0.206, 0.156, 0.112), (0.800, 0.000, 0.232, 0.172, 0.126), (0.600, -0.002, 0.260, 0.190, 0.142), (0.430, -0.004, 0.286, 0.206, 0.156)],
                     COAT, tint(COAT, 0.45), torn=0.085, seed=7, columns=25)
    _coat_marks(coat)
    buttons = [decal("bouton_manteau", [coat], [(0.140 + 0.011 * cos(a), z + 0.014 * sin(a)) for a in (2 * pi * i / 8 for i in range(8))], (0.17, 0.17, 0.17), 0.006) for z in (1.080, 0.930, 0.790)]
    return [lab, coat, *buttons]


def _coat_marks(coat):
    """Grands plis verticaux, rouille en bas."""
    dark, light = tint(COAT, 0.78), tint(COAT, 1.12)
    for toward in ((0, -1, 0), (0, 1, 0)):
        for s in (-1, 1):
            for shape, color in (([(0.215, 1.300), (0.140, 1.120), (0.215, 1.000)], dark), ([(0.270, 0.760), (0.190, 0.420), (0.300, 0.400)], dark), ([(0.170, 0.700), (0.215, 0.660), (0.200, 0.470)], light), ([(0.230, 0.980), (0.130, 0.930), (0.250, 0.850)], dark)):
                paint(coat, [(s * x, z) for x, z in shape], color, toward=toward)
        for x, z, size in ((0.225, 0.430, 0.040), (0.175, 0.395, 0.034), (-0.230, 0.420, 0.040), (-0.185, 0.450, 0.034)):
            stains(coat, [(x, z, size, RUST)], toward=toward)
    for x, z in ((0.060, 0.420), (-0.050, 0.400), (0.000, 0.450), (0.120, 0.400), (-0.130, 0.420)):
        stains(coat, [(x, z, 0.038, RUST)], toward=(0, 1, 0))
    paint(coat, [(-0.030, 0.900), (0.030, 0.900), (0.012, 0.400), (-0.012, 0.400)], tint(COAT, 0.66), toward=(0, 1, 0))


def _harness():
    """Les sangles de cuir par-dessus le manteau, croisées dans le dos."""
    parts = []
    for s in (-1, 1):
        parts += [strap("sangle_cuir", [(s * 0.176, 0.132, 1.235), (s * 0.180, 0.126, 1.330), (s * 0.176, 0.080, 1.420), (s * 0.166, 0.000, 1.462), (s * 0.150, -0.090, 1.430), (s * 0.100, -0.150, 1.340), (0, -0.166, 1.220), (-s * 0.110, -0.160, 1.090)], 0.021, 0.007, LEATHER),
                  strap("sangle_bout", [(s * 0.172, 0.138, 1.225), (s * 0.166, 0.146, 1.130), (s * 0.160, 0.150, 1.040)], 0.016, 0.005, LEATHER), block("sangle_boucle", (s * 0.175, 0.142, 1.230), (0.048, 0.014, 0.040), STEEL),
                  block("sangle_anneau", (s * 0.160, 0.153, 1.030), (0.040, 0.010, 0.034), STEEL), strap("sangle_flanc", [(s * 0.174, 0.140, 1.200), (s * 0.212, 0.070, 1.130), (s * 0.212, -0.060, 1.090), (s * 0.110, -0.158, 1.085)], 0.015, 0.006, LEATHER, across=(0, 0, 1))]
    return parts


def _pockets():
    """Poches plaquées du manteau : bocal à droite ; fioles et carnet à gauche."""
    glass, cork, leaf = (0.72, 0.80, 0.76), (0.47, 0.31, 0.20), (0.27, 0.36, 0.17)
    parts = [block("poche", (s * 0.218, 0.075, 0.780), (0.070, 0.150, 0.200), tint(COAT, 0.92)) for s in (-1, 1)]
    parts += [strap("bocal", [(0.222, 0.100, 0.850), (0.222, 0.100, 0.925)], 0.030, 0.030, glass, across=(0, 1, 0)), strap("bocal_plante", [(0.232, 0.122, 0.880), (0.228, 0.124, 0.912)], 0.011, 0.012, leaf, across=(1, 0, 0)), strap("bocal_couvercle", [(0.222, 0.100, 0.925), (0.222, 0.100, 0.946)], 0.033, 0.033, cork, across=(0, 1, 0))]
    for y, top in ((0.124, 0.930), (0.082, 0.955)):
        parts += [strap("fiole", [(-0.222, y, 0.850), (-0.222, y, top)], 0.015, 0.015, glass, across=(0, 1, 0)), strap("fiole_plante", [(-0.232, y, 0.860), (-0.232, y, top - 0.020)], 0.008, 0.007, leaf, across=(0, 1, 0)), strap("fiole_bouchon", [(-0.222, y, top), (-0.222, y, top + 0.024)], 0.012, 0.012, cork, across=(0, 1, 0))]
    parts += [block("carnet", (-0.236, 0.035, 0.870), (0.026, 0.092, 0.120), (0.38, 0.36, 0.22)), block("carnet_pages", (-0.236, 0.037, 0.872), (0.018, 0.096, 0.122), (0.80, 0.75, 0.62))]
    return parts


def _arms():
    parts = []
    for s in (-1, 1):
        arm = sleeve(BODY, s, [(-0.90, 0.064), (-0.35, 0.082), (0.06, 0.088), (0.40, 0.080), (0.64, 0.085), (0.84, 0.074), (1.00, 0.080), (1.25, 0.074), (1.50, 0.082), (1.66, 0.076), (1.84, 0.084), (1.90, 0.080)], COAT, seed=17 + s, fold=0.05)
        sleeve_folds(BODY, arm, s, COAT)
        stains(arm, [(s * 0.430, 0.985, 0.022, RUST)])
        parts += [arm, sleeve(BODY, s, [(1.80, 0.050), (1.96, 0.048), (2.02, 0.044)], tint(CREAM, 0.80), name="chemise_poignet", torn=(0, 0.014), seed=6), *open_hand(HANDS["ilian"], *hand_axis(BODY, s), s), arm_band(BODY, s, 1.64, 0.13, 0.089, LEATHER)]
    x, z = -0.262, 1.300  # la pochette sanglée au bras gauche
    parts += [arm_band(BODY, -1, 0.44, 0.10, 0.091, LEATHER), block("pochette_bras", (x - 0.080, 0.010, z + 0.010), (0.058, 0.080, 0.110), tint(COAT, 0.82)), block("pochette_bras_rabat", (x - 0.082, 0.012, z + 0.046), (0.066, 0.088, 0.048), (0.40, 0.36, 0.23))]
    return parts


def _legs():
    parts = [cloth("bassin", [((0, -0.004, 0.800), 0.146, 0.106), ((0, -0.004, 0.880), 0.162, 0.114), ((0, 0, 0.985), 0.154, 0.108)], TROUSERS, fold=0.02, seed=1, sides=16)]
    for s in (-1, 1):
        x = s * BODY.hip * 1.04
        leg = trouser(BODY, s, [(0.880, 0.084, 0.106, -0.004), (0.780, 0.090, 0.104, -0.002), (0.680, 0.078, 0.092, 0.004), (0.600, 0.078, 0.088, 0.004), (0.530, 0.068, 0.080, 0.010), (0.460, 0.074, 0.082, 0.000), (0.390, 0.066, 0.080, -0.014),
                                (0.330, 0.074, 0.086, -0.020), (0.285, 0.060, 0.070, -0.022), (0.262, 0.054, 0.064, -0.022)], TROUSERS, seed=40 + s, fold=0.05)
        leg_folds(BODY, leg, s, TROUSERS)
        stains(leg, [(x - s * 0.020, 0.360, 0.030, RUST), (x + s * 0.020, 0.700, 0.026, RUST)])
        parts.append(leg)
        if s > 0:
            parts.append(decal("rustine", [leg], [(-0.036, 0.050), (0.040, 0.044), (0.044, -0.044), (-0.032, -0.052)], (0.30, 0.28, 0.27), 0.004, origin=(x, 0, 0.560), grid=0.02))
    return parts


def _boots():
    look = ShoeLook(upper=(0.35, 0.33, 0.25), toe=(0.33, 0.25, 0.18), sole=(0.24, 0.20, 0.17), lace=(0.22, 0.19, 0.17), shaft=0.285, accent=(0.30, 0.29, 0.25))
    parts = [part for s in (-1, 1) for part in shoe(look, s * BODY.hip * 1.08, s)]
    for part in parts:
        if part.name.startswith(("tige", "empeigne")):
            stains(part, [(s * BODY.hip * 1.08 + dx, z, 0.018, RUST) for s in (-1, 1) for dx, z in ((-0.030, 0.220), (0.034, 0.160), (0.028, 0.085))])
    return parts
