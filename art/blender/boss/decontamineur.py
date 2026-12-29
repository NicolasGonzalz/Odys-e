"""Le Décontamineur, mini-boss des Terres noyées : couleurs et mouvements (docs/BOSS.md). Le serveur suit les mêmes durées et
les mêmes instants (server/src/boss/sheets/Decontamineur.cpp) ; un test vérifie qu'ils s'accordent.

Un homme des serres que les champignons ont gardé debout dans sa combinaison : il souffle lourdement sous sa
cuve, la lance pend, la main griffue tressaille.
"""
from math import pi, sin

from clip import Clip
from gestes import part, shake, still, sway
from pose import Body

SOURCE, RIG = "decontamineur", "DC_squelette"
EXTRA_BONES = {}
TOP = ((0.12, 0.13, 0.05), 0.35)
MELTED = ("DC_chair", "DC_chair_claire")  # une seule peau, aux teintes fondues

# Matière -> (couleur, usure 0 à 1, rugosité, métal, lumière).
COLORS = {
    "DC_bande": ((0.52, 0.54, 0.48), 0.4, 0.5, 0.0, 0.0),
    "DC_blanc": ((0.60, 0.60, 0.56), 0.5, 0.85, 0.0, 0.0),
    "DC_boue": ((0.105, 0.075, 0.04), 0.0, 0.85, 0.0, 0.0),
    "DC_caoutchouc": ((0.03, 0.034, 0.032), 0.0, 0.7, 0.0, 0.0),
    "DC_chair": ((0.105, 0.085, 0.055), 0.0, 0.85, 0.0, 0.0),
    "DC_chair_claire": ((0.20, 0.17, 0.07), 0.0, 0.85, 0.0, 0.0),
    "DC_chapeau": ((0.15, 0.065, 0.12), 0.0, 0.85, 0.0, 0.0),
    "DC_chapeau_sombre": ((0.065, 0.03, 0.055), 0.0, 0.85, 0.0, 0.0),
    "DC_combinaison": ((0.58, 0.37, 0.035), 0.45, 0.75, 0.0, 0.0),
    "DC_combinaison_sale": ((0.33, 0.215, 0.045), 0.45, 0.85, 0.0, 0.0),
    "DC_cuve": ((0.40, 0.42, 0.39), 0.8, 0.65, 0.0, 0.0),
    "DC_eventail": ((0.40, 0.23, 0.09), 0.0, 0.85, 0.0, 0.0),
    "DC_eventail_bord": ((0.62, 0.47, 0.24), 0.0, 0.85, 0.0, 0.0),
    "DC_lamelles": ((0.62, 0.30, 0.02), 0.0, 0.85, 0.0, 0.35),
    "DC_metal": ((0.21, 0.23, 0.225), 0.6, 0.55, 0.3, 0.0),
    "DC_mycelium": ((0.33, 0.31, 0.21), 0.0, 0.85, 0.0, 0.0),
    "DC_noir": ((0.02, 0.02, 0.02), 0.0, 0.85, 0.0, 0.0),
    "DC_odyssee_bleu": ((0.03, 0.10, 0.26), 0.4, 0.7, 0.0, 0.0),
    "DC_oeil": ((0.95, 0.55, 0.02), 0.0, 0.85, 0.0, 1.8),
    "DC_pied": ((0.36, 0.31, 0.22), 0.0, 0.85, 0.0, 0.0),
    "DC_pustule": ((0.42, 0.30, 0.045), 0.0, 0.4, 0.0, 0.12),
    "DC_rouille": ((0.24, 0.085, 0.03), 0.0, 0.85, 0.0, 0.0),
    "DC_spore": ((0.80, 0.42, 0.008), 0.0, 0.85, 0.0, 0.6),
    "DC_visiere": ((0.022, 0.035, 0.028), 0.0, 0.2, 0.0, 0.0),
}



class BODY(Body):
    TOE_M, HEEL_M = 0.62, -0.22


CLAWS = [f"griffe_{n}" for n in range(4)]
NEUTRAL = still(["bassin", "torse", "tete", "cuve", "bras_R", "avantbras_R", "main_R", "lance", "bras_L", "avantbras_L", "main_L", *CLAWS]) | {
    "corps.x": 0, "corps.y": 0, "corps.z": -0.06, "cuve.taille": 1.0, **{f"pied_{side}.{axis}": 0 for side in "RL" for axis in ("x", "y", "z", "pitch", "yaw")}}


def pose(**groups):
    return {**NEUTRAL, **part(**groups)}


def claws(pitch):
    return {f"{claw}.pitch": pitch for claw in CLAWS}


ASLEEP = pose(corps=dict(z=-0.16), torse=dict(pitch=26), tete=dict(pitch=26), bras_R=dict(pitch=-8), avantbras_R=dict(pitch=22), lance=dict(pitch=14), bras_L=dict(pitch=-22), avantbras_L=dict(pitch=10), pied_L=dict(x=0.2), pied_R=dict(x=-0.15))
STAND = {**pose(torse=dict(pitch=7), tete=dict(pitch=2), avantbras_R=dict(pitch=6), pied_L=dict(x=0.18), pied_R=dict(x=-0.18)), **claws(0)}
AIM = pose(corps=dict(z=-0.20, x=-0.05), torse=dict(pitch=6), tete=dict(pitch=2), bras_R=dict(pitch=-24), avantbras_R=dict(pitch=6), bras_L=dict(pitch=-30, yaw=-16), avantbras_L=dict(pitch=-26), pied_R=dict(x=-0.45, yaw=-14), pied_L=dict(x=0.4))
KNEEL = pose(corps=dict(z=-0.88, x=0.05), bassin=dict(pitch=8), torse=dict(pitch=30), tete=dict(pitch=18), bras_R=dict(pitch=-24), avantbras_R=dict(pitch=14), lance=dict(pitch=2), bras_L=dict(pitch=-44), avantbras_L=dict(pitch=6),
             pied_R=dict(x=-0.80, pitch=52), pied_L=dict(x=0.35))


def twitch(amount, period):
    return lambda t: {f"{claw}.pitch": amount * sin(2 * pi * (t / period - n / 5)) for n, claw in enumerate(CLAWS)}


def breath(period, depth=1.0):
    """Il souffle lourdement sous sa cuve."""
    return [sway("corps.z", 0.025 * depth, period / 2), sway("corps.y", 0.04 * depth, period), sway("torse.pitch", 3.0 * depth, period / 2, 0.1), sway("torse.roll", 1.5 * depth, period),
            sway("tete.pitch", -2.5 * depth, period / 2, 0.2), sway("tete.yaw", 9.0 * depth, period, 0.2), sway("tete.roll", 4.0 * depth, period, 0.45),
            sway("bras_R.pitch", 2.0 * depth, period / 2, 0.2), sway("avantbras_R.pitch", 2.5 * depth, period / 2, 0.3), sway("bras_L.pitch", -3.0 * depth, period, 0.1), sway("avantbras_L.pitch", -4.0 * depth, period, 0.25)]


def stride(period, reach, lift, contact, limp=1.0):
    """Une foulée sur place ; `limp` : la jambe gauche se lève moins, elle traîne."""
    def foot(phase, height):
        if phase < contact:
            return reach * (0.5 - phase / contact), 0.0, 0.0
        k = (phase - contact) / (1 - contact)
        return reach * (k * k * (3 - 2 * k) - 0.5), height * sin(pi * k), 16 * sin(pi * k) * (1 - k)

    def move(t):
        values = {}
        for side, late, height in (("R", 0.0, lift), ("L", 0.5, lift * limp)):
            x, z, pitch = foot((t / period + late) % 1.0, height)
            values |= {f"pied_{side}.x": x, f"pied_{side}.z": z, f"pied_{side}.pitch": pitch}
        return values
    return move


def _calm():
    asleep = Clip("endormi", 6.0, [(0, "doux", ASLEEP)], loop=True, moves=[*breath(6.0, 0.6), twitch(5, 3.0)])
    jolt = {**ASLEEP, **part(torse=dict(pitch=16, roll=8), tete=dict(pitch=4, yaw=20))}
    roars = {**pose(corps=dict(z=-0.10, x=-0.05), torse=dict(pitch=-12), tete=dict(pitch=-20), bras_R=dict(pitch=-6, yaw=-30, roll=-16), avantbras_R=dict(pitch=-6), bras_L=dict(pitch=-40, yaw=30, roll=14), avantbras_L=dict(pitch=-30), pied_L=dict(x=0.25), pied_R=dict(x=-0.25)), **claws(-20)}
    wake = Clip("reveil", 3.4, [(0, "doux", ASLEEP), (0.4, "freine", jolt), (0.9, "doux", ASLEEP), (1.7, "doux", STAND), (2.1, "freine", roars), (2.7, "doux", roars), (3.4, "doux", STAND)],
                moves=[shake("torse.roll", 2.5, 9, 0.3, 1.0), shake("tete.yaw", 6, 8, 2.0, 2.9)], events={"souffle": 0.3, "rugit": 2.0})
    idle = Clip("repos", 6.0, [(0, "doux", STAND)], loop=True, moves=[*breath(6.0), twitch(7, 2.0)], events={"souffle": [0.6, 3.6]})
    period, reach, contact = 1.6, 1.44, 0.60
    lean = {k: v for k, v in STAND.items() if not k.startswith("pied")}
    walk = Clip("marche", period, [(0, "doux", {**lean, "corps.z": -0.14, "torse.pitch": 11})], loop=True, speed=round(reach / (contact * period), 3), events={"pas": [0.0, 0.8]},
                moves=[stride(period, reach, 0.26, contact, 0.5), sway("corps.z", 0.05, period / 2, 0.1), sway("corps.y", -0.09, period, 0.06), sway("torse.roll", 5, period, 0.1), sway("torse.yaw", -6, period, 0.25), sway("tete.roll", -5, period, 0.15),
                       sway("bras_L.pitch", -14, period, 0.25), sway("avantbras_L.pitch", -8, period, 0.32), sway("bras_R.pitch", 6, period, 0.25), sway("lance.pitch", 3, period / 2), twitch(6, 0.8)])
    return [asleep, wake, idle, walk]


def _opened():
    """Une quinte le plie en deux : il tombe à genoux, la cuve en l'air."""
    coughs = pose(corps=dict(z=-0.30), torse=dict(pitch=34), tete=dict(pitch=20), bras_L=dict(pitch=-30, yaw=-30), avantbras_L=dict(pitch=-60), bras_R=dict(pitch=10), pied_L=dict(x=0.3), pied_R=dict(x=-0.3))
    start = Clip("ouvre_debut", 1.2, [(0, "doux", STAND), (0.35, "freine", coughs), (0.85, "frappe", KNEEL), (1.2, "doux", KNEEL)], moves=[shake("torse.pitch", 4, 6, 0.1, 0.9)], events={"tousse": 0.1, "genou": 0.85})
    loop = Clip("ouvert", 2.0, [(0, "doux", KNEEL)], loop=True, moves=[sway("torse.pitch", 5, 1.0), sway("tete.pitch", 5, 1.0, 0.2), sway("bras_L.pitch", 2, 1.0, 0.1), sway("cuve.taille", 0.03, 0.5)], events={"tousse": [0.1, 1.1]})
    end = Clip("ouvre_fin", 1.2, [(0, "doux", KNEEL), (0.7, "doux", {**STAND, "torse.pitch": 20, "corps.z": -0.3}), (1.2, "doux", STAND)], events={"souffle": 0.3})
    return [start, loop, end]


def _hurt():
    back = pose(corps=dict(x=-0.12), torse=dict(pitch=-10, yaw=16), tete=dict(pitch=-14, yaw=-16), bras_R=dict(pitch=14), bras_L=dict(pitch=10, yaw=16), pied_R=dict(x=-0.4), pied_L=dict(x=0.1))
    flinch = Clip("touche", 0.8, [(0, "doux", STAND), (0.12, "freine", back), (0.8, "doux", STAND)], events={"grogne": 0.04})
    # Il tombe en avant : la cuve l'écrase, et fuit.
    reels = {**back, **part(torse=dict(pitch=-16, roll=10), corps=dict(x=-0.2, z=-0.15))}
    down = pose(corps=dict(z=-1.45, x=0.55), bassin=dict(pitch=52), torse=dict(pitch=30), tete=dict(pitch=-10, yaw=34), bras_R=dict(pitch=-62, yaw=-30), avantbras_R=dict(pitch=-24), lance=dict(pitch=20), bras_L=dict(pitch=-96, yaw=24), avantbras_L=dict(pitch=-10),
                pied_R=dict(x=-1.25, pitch=66, y=-0.1), pied_L=dict(x=-1.05, pitch=66, y=0.1))
    death = Clip("mort", 5.0, [(0, "doux", STAND), (0.3, "freine", reels), (1.1, "doux", reels), (1.7, "frappe", KNEEL), (2.4, "doux", KNEEL), (3.0, "frappe", down), (3.15, "freine", {**down, "torse.pitch": 26}), (3.4, "doux", down), (5.0, "doux", down)],
                 moves=[shake("torse.yaw", 5, 7, 0.2, 1.6), shake("tete.yaw", 6, 6, 1.8, 2.6)], events={"grogne": 0.1, "genou": 1.7, "s_effondre": 3.0, "fuit": 3.2})
    return [flinch, death]


def _spray():
    """La lance balaie de sa droite à sa gauche ; les pieds ne bougent pas."""
    right = {**AIM, **part(torse=dict(yaw=-32), bras_R=dict(yaw=-10), tete=dict(yaw=-6))}
    left = {**AIM, **part(torse=dict(yaw=32), bras_R=dict(yaw=10), tete=dict(yaw=6))}
    return Clip("jet", 4.6, [(0, "doux", STAND), (0.8, "doux", right), (1.2, "doux", right), (3.4, "droit", left), (3.7, "doux", {**left, "torse.pitch": 12}), (4.6, "doux", STAND)],
                moves=[shake("avantbras_R.pitch", 2.0, 11, 1.2, 3.4), shake("lance.pitch", 1.6, 14, 1.2, 3.4), shake("corps.x", 0.02, 9, 1.2, 3.4)], events={"pompe": 0.3, "jet_debut": 1.2, "jet_fin": 3.4})


def _claw():
    """Deux coups de griffes : de haut en bas, puis un revers."""
    high = {**pose(corps=dict(x=-0.1, z=-0.12), torse=dict(pitch=-4, yaw=34), tete=dict(yaw=-26), bras_L=dict(pitch=-120, yaw=10), avantbras_L=dict(pitch=-34), bras_R=dict(pitch=12), pied_R=dict(x=0.1), pied_L=dict(x=-0.25)), **claws(-26)}
    hit = {**pose(corps=dict(x=0.35, z=-0.30), torse=dict(pitch=22, yaw=-26), tete=dict(yaw=20, pitch=-8), bras_L=dict(pitch=-52, yaw=-20), avantbras_L=dict(pitch=-6), bras_R=dict(pitch=20), pied_R=dict(x=-0.4), pied_L=dict(x=0.55)), **claws(24)}
    back = {**hit, **part(torse=dict(pitch=12, yaw=36), tete=dict(yaw=-24, pitch=-4), bras_L=dict(pitch=-66, yaw=34)), **claws(-8)}
    return Clip("griffes", 2.4, [(0, "doux", STAND), (0.6, "doux", high), (0.8, "frappe", hit), (1.1, "doux", {**hit, "torse.yaw": -34}), (1.35, "frappe", back), (1.7, "doux", back), (2.4, "doux", STAND)], events={"leve": 0.2, "griffe": [0.74, 1.28]})


def _rush():
    """Il se ramasse, fonce tête baissée, et finit à quatre pattes s'il ne trouve rien."""
    low = pose(corps=dict(x=-0.25, z=-0.50), torse=dict(pitch=30), tete=dict(pitch=-26), bras_L=dict(pitch=26, yaw=20), avantbras_L=dict(pitch=-20), bras_R=dict(pitch=26), pied_R=dict(x=-0.6, pitch=20), pied_L=dict(x=0.35))
    run_pose = {**pose(corps=dict(x=0.15, z=-0.24), torse=dict(pitch=32), tete=dict(pitch=-24), bras_L=dict(pitch=-70), avantbras_L=dict(pitch=-24), bras_R=dict(pitch=30, yaw=-16)), **claws(-18)}
    windup = Clip("ruee_elan", 1.1, [(0, "doux", STAND), (0.5, "doux", low), (0.9, "doux", {**low, "corps.x": -0.32}), (1.1, "frappe", {**run_pose, **part(pied_R=dict(x=-0.5), pied_L=dict(x=0.5))})], moves=[shake("torse.roll", 2, 10, 0.3, 1.0)], events={"grogne": 0.15})
    period, reach, contact = 0.8, 2.08, 0.40
    lean = {k: v for k, v in run_pose.items() if not k.startswith("pied")}
    run = Clip("ruee", period, [(0, "doux", lean)], loop=True, speed=round(reach / (contact * period), 3), events={"pas": [0.0, 0.4]},
               moves=[stride(period, reach, 0.45, contact), sway("corps.z", 0.08, period / 2, 0.5), sway("torse.roll", 7, period, 0.1), sway("torse.yaw", -8, period, 0.25), sway("bras_R.pitch", 18, period, 0.25), sway("bras_L.pitch", 10, period, 0.3)])
    fall = {**KNEEL, **part(torse=dict(pitch=40), bras_L=dict(pitch=-58), corps=dict(x=0.4))}
    stop = Clip("ruee_chute", 1.5, [(0, "doux", {**run_pose, **part(pied_R=dict(x=-0.5), pied_L=dict(x=0.5))}), (0.18, "freine", fall), (0.8, "doux", fall), (1.5, "doux", STAND)], moves=[shake("torse.pitch", 3, 9, 0.1, 0.6)], events={"choc": 0.1})
    return [windup, run, stop]


def _cloud():
    """Il frappe la valve de sa cuve : le produit s'échappe tout autour de lui."""
    reach = {**pose(corps=dict(z=-0.16), torse=dict(pitch=10, yaw=-24), tete=dict(yaw=20, pitch=10), bras_L=dict(pitch=60, yaw=-20, roll=14), avantbras_L=dict(pitch=-50), bras_R=dict(pitch=-14, yaw=-10)), "cuve.taille": 1.05}
    burst = {**pose(corps=dict(z=-0.38), torse=dict(pitch=26), tete=dict(pitch=-24), bras_L=dict(pitch=-20, yaw=40, roll=14), avantbras_L=dict(pitch=-10), bras_R=dict(pitch=-8, yaw=-40, roll=-14), pied_R=dict(x=-0.3, y=-0.12), pied_L=dict(x=0.3, y=0.12)), "cuve.taille": 1.0}
    return Clip("nuage", 3.6, [(0, "doux", STAND), (0.8, "doux", reach), (1.3, "doux", {**reach, "cuve.taille": 1.14}), (1.42, "freine", burst), (2.6, "doux", burst), (3.6, "doux", STAND)],
                moves=[shake("torse.roll", 2.0, 12, 0.7, 1.4), shake("tete.yaw", 4, 9, 1.4, 2.4)], events={"valve": 0.8, "nuage": 1.4})


CLIPS = [*_calm(), *_opened(), *_hurt(), _spray(), _claw(), *_rush(), _cloud()]
