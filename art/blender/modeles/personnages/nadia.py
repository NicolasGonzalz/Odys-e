"""Nadia Okoro : combinaison de police bleue, gilet pare-balles, coudières et genouillères, étui à la cuisse.

Référence : art/concepts/personnages/nadia-okoro.jpg. Taille 1,76 m.
"""
from lowpoly.figure.anatomy import Build, block, neck, sleeve, strap, trouser
from lowpoly.figure.cloth import cloth, tint
from lowpoly.figure.collar import collar
from lowpoly.figure.decal import decal
from lowpoly.figure.folds import leg_folds, sleeve_folds, stains
from lowpoly.figure.gear import arm_band, leg_band, shell_pad
from lowpoly.figure.hair import cap
from lowpoly.figure.hands import hand_axis, open_hand
from lowpoly.figure.head import HeadLook, head, place
from lowpoly.figure.paint import paint, paint_where
from lowpoly.figure.rig import bind, skeleton, tag
from lowpoly.figure.shoes import ShoeLook, shoe
from lowpoly.survivor_arms import HANDS

CENTERED = False
SMOOTH_DEG = 32
OUTLINE_THICKNESS = 0.0035
VIEW = (0.55, 1.0, 0.12)

BODY = Build(chin=1.468, shoulder=(0.172, -0.010, 1.352), elbow=(0.318, -0.030, 1.115), wrist=(0.424, 0.030, 0.905), hip=0.096, knee=0.490)
SKIN = HANDS["nadia"].skin
BLUE, VEST, PANEL, OLIVE, STEEL, DUST = (0.25, 0.29, 0.43), (0.24, 0.27, 0.34), (0.32, 0.35, 0.41), (0.23, 0.24, 0.20), (0.50, 0.51, 0.54), (0.42, 0.38, 0.37)
LOOK = HeadLook(skin=SKIN, hair=(0.14, 0.13, 0.15), jaw=1.0, width=0.97, brow=0.48, brow_drop=0.55, lips=1.25, lip_color=tint(SKIN, 0.78), frown=0.30)
LEG = [(0.860, 0.092, 0.116, -0.006), (0.750, 0.099, 0.116, -0.004), (0.650, 0.088, 0.102, 0.002), (0.590, 0.090, 0.100, 0.004), (0.530, 0.076, 0.088, 0.010), (0.450, 0.072, 0.084, 0.004),
       (0.400, 0.080, 0.090, -0.008), (0.335, 0.072, 0.088, -0.018), (0.295, 0.080, 0.092, -0.020), (0.262, 0.064, 0.074, -0.022), (0.245, 0.057, 0.066, -0.022)]
# Col officier : pied intérieur, bord, ventre, base (voir figure/collar.py).
STAND = (((0.034, 0.100, 1.335), (0.044, 0.106, 1.372), (0.058, 0.116, 1.360), (0.052, 0.124, 1.315)), ((0.058, 0.066, 1.360), (0.082, 0.076, 1.440), (0.097, 0.082, 1.426), (0.092, 0.092, 1.335)),
         ((0.064, 0.010, 1.375), (0.094, 0.010, 1.474), (0.108, 0.010, 1.460), (0.112, 0.012, 1.350)), ((0.056, -0.050, 1.375), (0.078, -0.070, 1.486), (0.091, -0.082, 1.472), (0.094, -0.084, 1.350)),
         ((0.000, -0.070, 1.375), (0.000, -0.098, 1.488), (0.000, -0.112, 1.474), (0.000, -0.114, 1.345)))


def rig():
    return skeleton(BODY)


def build():
    legs, strapped = _legs()
    return bind([*tag("head", _head()), *tag("torso", [neck(BODY, SKIN, 0.046), *_torso()]), *tag("chest", [collar(BLUE, STAND), *_shoulder_straps()]), *tag("hips", _belt()),
                 *tag("arm", _arms()), *tag("leg", [*legs, *_boots()]), *tag("thigh", strapped)], BODY)


def _head():
    parts = head(LOOK, (0, 0, 0))
    skull = parts[0]
    scar = tint(SKIN, 1.05)
    scar = (scar[0], scar[1] * 0.62, scar[2] * 0.72)
    for shape in ([(0.0280, 0.158), (0.0310, 0.158), (0.0350, 0.128), (0.0320, 0.128)], [(0.0385, 0.092), (0.0415, 0.094), (0.0475, 0.058), (0.0450, 0.058)]):
        paint(skull, shape, scar, name="cicatrice")
    hair = [cap(LOOK, (16.4, 16.2, 15.6, 12.4, 10.6, 5.6, 4.2), puff=0.9, dome=True)]
    place(hair, (0, 0, 0))
    paint(hair[0], [(-0.07, 0.205), (0.07, 0.205), (0.09, 0.185), (-0.09, 0.185)], tint(LOOK.hair, 1.35))
    everything = [*parts, *hair]
    for obj in everything:
        for v in obj.data.vertices:
            v.co.z += BODY.chin
    return everything


def _torso():
    suit = cloth("combinaison", [((0, -0.004, 0.800), 0.158, 0.114), ((0, -0.006, 0.870), 0.182, 0.130), ((0, 0, 0.960), 0.172, 0.120), ((0, 0.002, 1.060), 0.160, 0.114), ((0, 0.004, 1.180), 0.170, 0.122),
                                 ((0, 0, 1.290), 0.176, 0.120), ((0, -0.010, 1.352), 0.150, 0.100), ((0, -0.026, 1.392), 0.096, 0.056)], BLUE, fold=0.025, seed=5, sides=18, boxy=2.6)
    under = cloth("col_roule", [((0, -0.004, 1.310), 0.080, 0.106), ((0, -0.010, 1.360), 0.068, 0.082), ((0, -0.014, 1.420), 0.056, 0.060), ((0, -0.014, 1.428), 0.051, 0.055)], tint(OLIVE, 0.85), fold=0.02, sides=12, boxy=2.1)
    paint_where(suit, lambda p: abs(p.x) < 0.11 and p.y > -0.02 and p.z > 1.318, tint(OLIVE, 0.85))
    vest = cloth("gilet", [((0, 0.002, 1.020), 0.172, 0.128), ((0, 0.002, 1.032), 0.184, 0.140), ((0, 0.004, 1.120), 0.186, 0.144), ((0, 0.004, 1.210), 0.176, 0.148), ((0, 0.002, 1.290), 0.152, 0.140), ((0, 0, 1.325), 0.130, 0.128), ((0, 0, 1.332), 0.118, 0.118)],
                 VEST, fold=0.0, sides=20, boxy=3.0)
    return [suit, under, vest, *_plates(vest)]


def _plates(vest):
    """Grande plaque, puis deux rangées de panneaux, devant comme derrière."""
    parts, light = [], tint(PANEL, 1.12)
    for toward in ((0, -1, 0), (0, 1, 0)):
        look = dict(toward=toward, grid=0.045)
        main = decal("plaque", [vest], [(-0.118, 1.145), (0.118, 1.145), (0.136, 1.200), (0.126, 1.270), (0.090, 1.308), (-0.090, 1.308), (-0.126, 1.270), (-0.136, 1.200)], PANEL, 0.012, **look)
        paint(main, [(-0.15, 1.215), (0.15, 1.215), (0.15, 1.320), (-0.15, 1.320)], light, toward=toward)
        parts.append(main)
        for low, high in ((1.085, 1.130), (1.034, 1.078)):
            for left, right in ((-0.178, -0.078), (-0.070, 0.070), (0.078, 0.178)):
                parts.append(decal("panneau", [vest], [(left, low), (right, low), (right, high), (left, high)], light if left == -0.070 else PANEL, 0.009, **look))
    stains(parts[0], [(-0.075, 1.225, 0.020, DUST)])
    return parts


def _shoulder_straps():
    parts = []
    for s in (-1, 1):
        parts.append(strap("bretelle", [(s * 0.098, 0.150, 1.292), (s * 0.118, 0.118, 1.352), (s * 0.128, 0.050, 1.396), (s * 0.130, -0.030, 1.402), (s * 0.122, -0.100, 1.362), (s * 0.104, -0.148, 1.296)], 0.028, 0.009, OLIVE))
        for y in (0.158, -0.156):
            parts += [block("boucle", (s * 0.098, y, 1.290), (0.066, 0.014, 0.034), STEEL), block("boucle_creux", (s * 0.098, y * 1.03, 1.292), (0.044, 0.012, 0.014), tint(OLIVE, 0.8))]
    return parts


def _belt():
    parts = [cloth("ceinturon", [((0, 0, 0.945), 0.180, 0.128), ((0, 0, 0.950), 0.184, 0.132), ((0, 0, 0.995), 0.182, 0.130), ((0, 0, 1.000), 0.176, 0.126)], OLIVE, fold=0.0, sides=18, boxy=2.6),
             block("boucle_ceinturon", (0, 0.138, 0.972), (0.076, 0.020, 0.056), STEEL), block("boucle_fente", (0, 0.146, 0.972), (0.030, 0.012, 0.030), tint(STEEL, 0.8))]
    pouches = [(0.104, 0.142, 0.075, 0.050, 0.110), (-0.104, 0.142, 0.075, 0.050, 0.110), (0.196, 0.030, 0.060, 0.090, 0.120), (0.138, -0.140, 0.085, 0.060, 0.115), (-0.138, -0.140, 0.085, 0.060, 0.115), (0.0, -0.152, 0.150, 0.060, 0.090)]
    for x, y, wide, deep, tall in pouches:
        front = 1 if y > 0 else -1
        parts += [block("pochette", (x, y, 0.952), (wide, deep, tall), tint(OLIVE, 1.12)), block("pochette_rabat", (x, y + front * 0.004, 0.952 + tall * 0.30), (wide * 1.08, deep * 1.10, tall * 0.42), tint(OLIVE, 1.32)),
                  block("pochette_attache", (x, y + front * deep * 0.56, 0.950), (0.014, 0.008, 0.034), STEEL)]
    return parts + _radio()


def _radio():
    x, y, dark = -0.204, 0.035, (0.22, 0.24, 0.28)
    return [block("radio", (x, y, 0.945), (0.050, 0.050, 0.150), dark), block("radio_facade", (x - 0.004, y + 0.022, 0.975), (0.036, 0.016, 0.050), tint(dark, 1.6)),
            strap("antenne", [(x, y, 1.010), (x, y, 1.100)], 0.007, 0.007, dark), block("radio_bouton", (x - 0.014, y, 1.026), (0.014, 0.014, 0.018), STEEL)]


def _arms():
    parts = []
    for s in (-1, 1):
        arm = sleeve(BODY, s, [(-0.90, 0.058), (-0.35, 0.074), (0.06, 0.078), (0.40, 0.070), (0.64, 0.074), (0.84, 0.062), (1.00, 0.066), (1.25, 0.060), (1.50, 0.062), (1.72, 0.052), (1.80, 0.055), (1.90, 0.048)], BLUE, seed=14 + s, fold=0.045)
        sleeve_folds(BODY, arm, s, BLUE)
        stains(arm, [(s * 0.225, 1.265, 0.026, DUST), (s * 0.390, 0.975, 0.024, DUST)])
        elbow = (s * BODY.elbow[0], BODY.elbow[1], BODY.elbow[2])
        parts += [arm, sleeve(BODY, s, [(1.78, 0.052), (1.80, 0.057), (1.92, 0.054), (1.94, 0.049)], tint(BLUE, 1.15), name="poignet", fold=0.02, seed=2), *open_hand(HANDS["nadia"], *hand_axis(BODY, s), s),
                  arm_band(BODY, s, 0.74, 0.10, 0.075, OLIVE), arm_band(BODY, s, 1.10, 0.11, 0.072, OLIVE), *shell_pad(arm, elbow, 0.066, OLIVE, STEEL, toward=(-s * 0.35, 1, 0.1)), *_badge(arm, s)]
    return parts


def _badge(arm, s):
    look = dict(toward=(-s, -0.45, -0.30), origin=(s * 0.215, 0, 1.300), grid=0.02)
    shield = lambda k: [(-0.030 * k, 0.034 * k), (0.0, 0.042 * k), (0.030 * k, 0.034 * k), (0.030 * k, -0.010 * k), (0.0, -0.046 * k), (-0.030 * k, -0.010 * k)]
    return [decal("ecusson_bord", [arm], shield(1.0), (0.50, 0.53, 0.60), 0.004, **look), decal("ecusson", [arm], shield(0.80), tint(BLUE, 1.25), 0.0055, **look),
            decal("ecusson_coeur", [arm], [(-0.011, 0.004), (0.0, 0.014), (0.011, 0.004), (0.0, -0.018)], (0.72, 0.68, 0.36), 0.007, **look)]


def _legs():
    legs, strapped = [], []
    for s in (-1, 1):
        x = s * BODY.hip * 1.04
        leg = trouser(BODY, s, LEG, BLUE, seed=30 + s, fold=0.045)
        leg_folds(BODY, leg, s, BLUE)
        stains(leg, [(x + s * 0.030, 0.620, 0.026, DUST), (x, 0.310, 0.032, DUST), (x + s * 0.050, 0.790, 0.024, DUST)])
        legs += [leg, leg_band(BODY, s, LEG, 0.525, 0.030, OLIVE), leg_band(BODY, s, LEG, 0.440, 0.030, OLIVE), *shell_pad(leg, (x, 0, 0.486), 0.072, OLIVE, STEEL)]
        for z in (0.735, 0.655) if s > 0 else (0.735,):
            strapped.append(leg_band(BODY, s, LEG, z, 0.034, OLIVE, name="sangle_cuisse"))
            if s > 0:
                strapped.append(block("boucle_cuisse", (x + 0.012, 0.122, z), (0.044, 0.020, 0.044), STEEL))
    return legs, strapped + _holster() + _thigh_pouch()


def _holster():
    x = 0.214
    dark = (0.19, 0.20, 0.23)
    return [block("etui_plaque", (x - 0.012, 0.012, 0.705), (0.020, 0.110, 0.170), tint(STEEL, 0.72)), block("etui", (x + 0.018, 0.016, 0.695), (0.048, 0.080, 0.180), tint(OLIVE, 1.05)),
            block("etui_rabat", (x + 0.020, 0.018, 0.770), (0.054, 0.086, 0.034), tint(OLIVE, 1.30)), strap("crosse", [(x + 0.018, 0.010, 0.780), (x + 0.018, -0.006, 0.826), (x + 0.018, -0.018, 0.850)], 0.022, 0.014, dark, across=(0, 1, 0)),
            strap("suspente", [(x - 0.014, 0.020, 0.790), (x - 0.020, 0.015, 0.950)], 0.014, 0.005, OLIVE, across=(0, 1, 0))]


def _thigh_pouch():
    x = -0.222
    return [block("sacoche_cuisse", (x, 0.010, 0.735), (0.062, 0.115, 0.150), tint(OLIVE, 1.12)), block("sacoche_rabat", (x - 0.004, 0.012, 0.785), (0.070, 0.124, 0.060), tint(OLIVE, 1.32)),
            block("sacoche_attache", (x - 0.038, 0.012, 0.752), (0.008, 0.016, 0.036), STEEL)]


def _boots():
    look = ShoeLook(upper=(0.24, 0.25, 0.21), toe=(0.27, 0.28, 0.24), sole=(0.26, 0.26, 0.27), lace=(0.36, 0.36, 0.39), shaft=0.275, accent=(0.20, 0.21, 0.18))
    return [part for s in (-1, 1) for part in shoe(look, s * BODY.hip * 1.08, s)]
