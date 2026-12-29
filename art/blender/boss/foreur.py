"""Le Foreur, mini-boss du Site des Portes : couleurs et mouvements (docs/BOSS.md). Le serveur suit les mêmes durées et les
mêmes instants (server/src/boss/sheets/Foreur.cpp) ; un test vérifie qu'ils s'accordent.

Une machine de forage laissée seule dans sa mine : la foreuse tourne à vide, la pince cherche au-dessus d'elle,
les trois optiques balaient la salle.
"""
from math import pi, sin

from clip import Clip
from gestes import part, ramp, shake, still, sway
from pose import CrawlerBody

SOURCE, RIG = "foreur", "FO_squelette"
EXTRA_BONES = {}
BODY = CrawlerBody

# Matière -> (couleur, usure 0 à 1, rugosité, métal, lumière).
COLORS = {
    "FO_acier": ((0.30, 0.33, 0.34), 0.6, 0.5, 0.35, 0.0),
    "FO_blanc": ((0.60, 0.62, 0.62), 0.6, 0.85, 0.0, 0.0),
    "FO_chaleur": ((1.0, 0.24, 0.03), 0.0, 0.85, 0.0, 1.8),
    "FO_chassis": ((0.085, 0.095, 0.10), 0.5, 0.65, 0.2, 0.0),
    "FO_cristal": ((0.16, 0.46, 0.72), 0.0, 0.25, 0.0, 0.4),
    "FO_glace": ((0.42, 0.62, 0.74), 0.0, 0.25, 0.0, 0.08),
    "FO_jaune": ((0.58, 0.38, 0.03), 0.6, 0.85, 0.0, 0.0),
    "FO_neige": ((0.74, 0.80, 0.86), 0.0, 0.95, 0.0, 0.0),
    "FO_noir": ((0.02, 0.022, 0.025), 0.0, 0.85, 0.0, 0.0),
    "FO_oeil": ((1.0, 0.13, 0.02), 0.0, 0.85, 0.0, 3.0),
    "FO_orange": ((0.52, 0.15, 0.02), 0.7, 0.75, 0.0, 0.0),
    "FO_orange_use": ((0.29, 0.10, 0.03), 0.7, 0.85, 0.0, 0.0),
    "FO_rouille": ((0.20, 0.075, 0.03), 0.0, 0.85, 0.0, 0.0),
}

LEGS = CrawlerBody.LEGS
NEUTRAL = still(["corps", "tete", "foreuse_bras", "queue_1", "queue_2", "queue_3", "pince_R", "pince_L"]) | {"corps.x": 0, "corps.y": 0, "corps.z": 0, "foreuse.tour": 0} | {
    f"pied_{leg}.{axis}": 0 for leg in LEGS for axis in "xyz"}


def pose(**groups):
    return {**NEUTRAL, **part(**groups)}


def claw(opening):
    return {"pince_R.yaw": -opening, "pince_L.yaw": opening}


ASLEEP = {**pose(corps=dict(z=-1.05, pitch=3), tete=dict(pitch=22), foreuse_bras=dict(pitch=14), queue_1=dict(pitch=-16), queue_2=dict(pitch=24), queue_3=dict(pitch=30)), **claw(4)}
STAND = {**pose(), **claw(9)}
SPENT = {**pose(corps=dict(z=-0.95, pitch=9), tete=dict(pitch=24, yaw=14), foreuse_bras=dict(pitch=12, yaw=-10), queue_1=dict(pitch=-34), queue_2=dict(pitch=-10), queue_3=dict(pitch=40)), **claw(26)}
FEET_WIDE = part(pied_av_R=dict(y=-0.35), pied_av_L=dict(y=0.35), pied_ar_R=dict(y=-0.35), pied_ar_L=dict(y=0.35))


def search(period, depth=1.0):
    """La pince cherche au-dessus d'elle, les trois optiques balaient la salle."""
    return [sway("tete.yaw", 22 * depth, period), sway("tete.pitch", 3 * depth, period / 2), sway("foreuse_bras.pitch", 3 * depth, period, 0.2), sway("foreuse_bras.yaw", 5 * depth, period, 0.1),
            sway("queue_1.yaw", 7 * depth, period, 0.3), sway("queue_2.pitch", 5 * depth, period / 2, 0.1), sway("queue_3.yaw", 12 * depth, period, 0.45),
            sway("pince_R.yaw", -9 * depth, period / 3), sway("pince_L.yaw", 9 * depth, period / 3), sway("corps.z", 0.04 * depth, period / 2)]


def drill(turns, start, end):
    """La foreuse : `turns` tours entiers entre ces deux instants."""
    return ramp("foreuse.tour", 360 * turns, start, end)


def trot(period, reach, lift):
    """Les pattes vont par deux, en diagonale."""
    def move(t):
        values = {}
        for leg, late in (("av_R", 0.0), ("ar_L", 0.0), ("av_L", 0.5), ("ar_R", 0.5)):
            phase = (t / period + late) % 1.0
            if phase < 0.5:
                x, z = reach * (0.5 - phase * 2), 0.0
            else:
                k = phase * 2 - 1
                x, z = reach * (k * k * (3 - 2 * k) - 0.5), lift * sin(pi * k)
            values |= {f"pied_{leg}.x": x, f"pied_{leg}.z": z}
        return values
    return move


def _calm():
    asleep = Clip("endormi", 6.0, [(0, "doux", ASLEEP)], loop=True, moves=[sway("queue_3.yaw", 3, 6.0), sway("corps.z", 0.02, 3.0)])
    looks = {**ASLEEP, **part(tete=dict(pitch=-4, yaw=-24))}
    rears = {**pose(corps=dict(z=0.25, pitch=-14, x=-0.3), tete=dict(pitch=-8), foreuse_bras=dict(pitch=-22), queue_1=dict(pitch=16), queue_2=dict(pitch=-20), queue_3=dict(pitch=-26)), **claw(34)}
    wake = Clip("reveil", 4.4, [(0, "doux", ASLEEP), (0.6, "doux", looks), (1.0, "doux", {**looks, "tete.yaw": 24}), (1.9, "doux", STAND), (2.6, "freine", rears), (3.5, "doux", rears), (4.4, "doux", STAND)],
                moves=[drill(1, 0.8, 1.9), lambda t: {"foreuse.tour": ramp("x", 360 * 9, 2.2, 3.9)(t)["x"]}, shake("corps.roll", 1.5, 11, 1.1, 1.8), shake("corps.pitch", 1.0, 9, 2.6, 3.6)], events={"allume": 0.4, "verins": 1.2, "rugit": 2.4})
    idle = Clip("repos", 6.0, [(0, "doux", STAND)], loop=True, moves=[*search(6.0), drill(4, 0, 6.0)])
    period, reach = 1.2, 1.44
    walk = Clip("marche", period, [(0, "doux", STAND)], loop=True, speed=round(reach / (0.5 * period), 3), events={"pas": [0.0, 0.6]},
                moves=[trot(period, reach, 0.5), drill(2, 0, period), sway("corps.z", 0.06, period / 2, 0.1), sway("corps.roll", 1.6, period, 0.1), sway("corps.yaw", 2.0, period, 0.3), sway("queue_1.yaw", 6, period, 0.4), sway("queue_3.yaw", 8, period, 0.6), sway("tete.yaw", -4, period, 0.3)])
    return [asleep, wake, idle, walk]


def _opened():
    """Sonnée : le châssis tombe sur ses vérins, le moteur crache."""
    start = Clip("ouvre_debut", 1.2, [(0, "doux", STAND), (0.3, "freine", pose(corps=dict(z=0.1, roll=8, pitch=-6), tete=dict(yaw=-30))), (0.8, "frappe", SPENT), (0.95, "freine", {**SPENT, "corps.z": -0.85}), (1.2, "doux", SPENT)], moves=[drill(2, 0, 0.9), shake("corps.roll", 3, 8, 0.1, 0.8)], events={"cale": 0.1, "s_affaisse": 0.8})
    loop = Clip("ouvert", 2.0, [(0, "doux", SPENT)], loop=True, moves=[sway("corps.z", 0.03, 1.0), sway("corps.roll", 0.8, 0.5), sway("tete.yaw", 10, 2.0), sway("queue_1.yaw", 6, 2.0, 0.2), sway("queue_3.pitch", 5, 1.0)], events={"vapeur": [0.0, 1.0]})
    end = Clip("ouvre_fin", 1.2, [(0, "doux", SPENT), (0.8, "doux", {**STAND, "corps.z": 0.1}), (1.2, "doux", STAND)], moves=[drill(3, 0.2, 1.2), shake("corps.roll", 1.5, 12, 0.1, 0.7)], events={"allume": 0.1, "verins": 0.3})
    return [start, loop, end]


def _hurt():
    back = pose(corps=dict(x=-0.35, z=-0.2, pitch=-7, roll=6), tete=dict(yaw=24, pitch=-8), foreuse_bras=dict(yaw=16), queue_1=dict(yaw=-16))
    flinch = Clip("touche", 0.8, [(0, "doux", STAND), (0.12, "freine", back), (0.8, "doux", STAND)], moves=[drill(1, 0, 0.8)], events={"choc": 0.06})
    reels = {**pose(corps=dict(z=0.2, roll=-9, pitch=-8), tete=dict(yaw=-34), foreuse_bras=dict(yaw=24, pitch=-14), queue_1=dict(pitch=14), queue_3=dict(yaw=30)), **claw(36)}
    dead = {**pose(corps=dict(z=-1.28, pitch=6, roll=7), tete=dict(pitch=34, yaw=20), foreuse_bras=dict(pitch=15, yaw=16), queue_1=dict(pitch=-58, yaw=20), queue_2=dict(pitch=-34), queue_3=dict(pitch=-28, yaw=14), pied_av_L=dict(x=0.4, y=0.5), pied_ar_R=dict(x=-0.4, y=-0.4)), **claw(30)}
    death = Clip("mort", 6.0, [(0, "doux", STAND), (0.4, "freine", reels), (1.4, "doux", {**reels, **part(corps=dict(roll=8, z=0.0), tete=dict(yaw=26))}), (2.2, "doux", {**reels, "corps.z": -0.3}), (2.9, "frappe", dead), (3.05, "freine", {**dead, "corps.z": -1.18}), (3.4, "doux", dead), (6.0, "doux", {**dead, "tete.pitch": 40})],
                 moves=[lambda t: {"foreuse.tour": 360 * 14 * (1 - (1 - min(1, t / 3.0)) ** 2)}, shake("corps.yaw", 4, 7, 0.3, 2.6), shake("queue_2.pitch", 8, 5, 0.3, 2.6)], events={"cale": 0.1, "explose": 1.4, "s_effondre": 2.9, "s_eteint": 3.6})
    return [flinch, death]


def _drill_strike():
    """Elle recule sur ses pattes, la foreuse s'emballe, puis tout le poids part en avant."""
    back = {**pose(corps=dict(x=-0.75, z=-0.25, pitch=-5), tete=dict(pitch=6), foreuse_bras=dict(pitch=-10), queue_1=dict(pitch=14)), **claw(20)}
    hit = {**pose(corps=dict(x=1.05, z=-0.32, pitch=5), tete=dict(pitch=-8), foreuse_bras=dict(pitch=-4), queue_1=dict(pitch=-14), queue_2=dict(pitch=-10)), **claw(4)}
    return Clip("foreuse", 3.0, [(0, "doux", STAND), (0.8, "doux", back), (1.1, "doux", {**back, "corps.x": -0.85}), (1.3, "frappe", hit), (1.9, "doux", hit), (3.0, "doux", STAND)],
                moves=[drill(16, 0.2, 2.4), shake("foreuse_bras.pitch", 1.2, 13, 0.5, 2.0), shake("corps.roll", 0.8, 12, 1.25, 2.0)], events={"elan": 0.2, "impact": 1.3})


def _tail():
    """La queue s'allonge derrière et fait le tour, de sa droite à sa gauche."""
    low = {**pose(corps=dict(z=-0.42, pitch=-3), tete=dict(pitch=6), queue_1=dict(pitch=-52), queue_2=dict(pitch=-62), queue_3=dict(pitch=-14)), **claw(30)}
    wound = {**low, **part(queue_1=dict(yaw=62), queue_2=dict(yaw=22), corps=dict(yaw=-12))}
    past = {**low, **part(queue_1=dict(yaw=-66), queue_2=dict(yaw=-26), corps=dict(yaw=14)), **claw(8)}
    return Clip("queue", 2.8, [(0, "doux", STAND), (0.75, "doux", wound), (1.1, "doux", wound), (1.7, "droit", past), (1.95, "doux", past), (2.8, "doux", STAND)], moves=[drill(2, 0, 2.8)], events={"leve": 0.2, "fauche": 1.05})


def _quake():
    """Elle se cabre et plante la foreuse dans la glace : le sol ondule."""
    high = {**pose(corps=dict(x=-0.5, z=0.35, pitch=-20), tete=dict(pitch=10), foreuse_bras=dict(pitch=-26), queue_1=dict(pitch=20), pied_av_R=dict(z=0.9, x=-0.3), pied_av_L=dict(z=0.9, x=-0.3)), **claw(28)}
    low = {**pose(corps=dict(x=0.4, z=-0.55, pitch=13), tete=dict(pitch=-14), foreuse_bras=dict(pitch=18), queue_1=dict(pitch=-20)), **claw(6)}
    return Clip("seisme", 4.0, [(0, "doux", STAND), (1.0, "doux", high), (1.4, "doux", {**high, "corps.pitch": -23}), (1.6, "frappe", low), (2.9, "doux", low), (4.0, "doux", STAND)],
                moves=[drill(18, 0.4, 3.0), shake("corps.roll", 1.6, 11, 1.6, 2.9), shake("corps.z", 0.05, 13, 1.6, 2.9)], events={"elan": 0.3, "impact": 1.6})


def _charge():
    back = {**pose(corps=dict(x=-0.6, z=-0.50, pitch=5), tete=dict(pitch=-10), foreuse_bras=dict(pitch=-6), queue_1=dict(pitch=-30), queue_2=dict(pitch=-24)), **claw(4)}
    run_pose = {k: v for k, v in {**back, **part(corps=dict(x=0.2, z=-0.30, pitch=4))}.items() if not k.startswith("pied")}
    scrape = part(pied_av_R=dict(x=-0.7, z=0.0))
    windup = Clip("charge_elan", 1.4, [(0, "doux", STAND), (0.5, "doux", back), (0.75, "doux", {**back, **part(pied_av_R=dict(x=0.5, z=0.3))}), (0.95, "frappe", scrape), (1.2, "doux", {**back, **part(corps=dict(x=-0.8))}), (1.4, "frappe", {**back, **part(corps=dict(x=0.2, z=-0.30, pitch=4))})],
                  moves=[drill(9, 0.1, 1.4), shake("corps.roll", 1.2, 12, 0.3, 1.3)], events={"alarme": 0.1, "racle": 0.85})
    period, reach = 0.8, 3.4
    run = Clip("charge", period, [(0, "doux", run_pose)], loop=True, speed=round(reach / (0.5 * period), 3), events={"pas": [0.0, 0.4]},
               moves=[trot(period, reach, 0.7), drill(8, 0, period), sway("corps.z", 0.10, period / 2, 0.1), sway("corps.pitch", 2.5, period / 2, 0.3), sway("corps.roll", 2, period), sway("queue_1.yaw", 7, period, 0.4)])
    hit = {**pose(corps=dict(x=0.9, z=-0.45, pitch=9), tete=dict(pitch=16), foreuse_bras=dict(pitch=-16), queue_1=dict(pitch=24), queue_2=dict(pitch=22)), **claw(30)}
    stop = Clip("charge_choc", 1.8, [(0, "doux", {**NEUTRAL, **run_pose}), (0.12, "freine", hit), (0.7, "doux", hit), (1.8, "doux", STAND)], moves=[drill(4, 0, 1.0), shake("corps.roll", 2.5, 9, 0.1, 0.8)], events={"choc": 0.1})
    return [windup, run, stop]


def _icefall():
    """La pince cogne la voûte, deux fois : les stalactites tombent."""
    up = {**pose(corps=dict(z=0.35, pitch=-6), tete=dict(pitch=-20), queue_1=dict(pitch=30), queue_2=dict(pitch=-34), queue_3=dict(pitch=-50)), **FEET_WIDE, **claw(4)}
    knock = {**up, **part(corps=dict(z=0.55), queue_1=dict(pitch=36), queue_2=dict(pitch=-44))}
    return Clip("eboulis", 4.8, [(0, "doux", STAND), (0.8, "doux", up), (1.0, "frappe", knock), (1.2, "doux", up), (1.45, "frappe", knock), (1.7, "doux", up), (3.6, "doux", {**up, "corps.z": 0.0}), (4.8, "doux", STAND)],
                moves=[drill(6, 0, 4.8), shake("corps.roll", 1.2, 10, 1.0, 2.2)], events={"leve": 0.2, "cogne": [1.0, 1.45]})


CLIPS = [*_calm(), *_opened(), *_hurt(), _drill_strike(), _tail(), _quake(), *_charge(), _icefall()]
