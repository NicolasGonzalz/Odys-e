"""La Mère des marais : couleurs et mouvements (docs/BOSS.md). Le serveur suit les mêmes durées et les mêmes instants
(server/src/boss/sheets/Mere.cpp) ; un test vérifie qu'ils s'accordent.

Enracinée au milieu de ses cocons : le tronc se balance, les poches à spores enflent l'une après l'autre. Sa cage s'ouvre
quand on crève ses poches : le cœur est dedans.
"""
from math import pi, sin

from clip import Clip
from gestes import part, shake, still, sway
from pose import RootedBody

SOURCE, RIG = "mere_des_marais", "ER_squelette"
# Os ajoutés : la cage s'ouvre en deux battants, le cœur bat. {os: (charnière, parent, pièces)}
EXTRA_BONES = {
    **{f"cotes_{side}": ((0.75, way * 1.05, 8.0), "poitrine", [f"ER_cote_{n}_{way}" for n in range(9)] + [f"ER_sternum_{way}"]) for side, way in (("R", -1), ("L", 1))},
    "coeur": ((1.35, 0.0, 8.0), "poitrine", ["ER_coeur"]),
}
BODY = RootedBody
TOP = ((0.10, 0.15, 0.04), 0.45)  # de la mousse sur ce qui regarde le ciel
MELTED = ("ER_ecorce", "ER_peau", "ER_peau_infectee", "ER_peau_infectee_claire", "ER_peau_noyee")  # une seule peau, aux teintes fondues

# Matière -> (couleur, usure 0 à 1, rugosité, métal, lumière).
COLORS = {
    "ER_abime": ((0.004, 0.003, 0.003), 0.0, 1.0, 0.0, 0.0),
    "ER_bois_mort": ((0.24, 0.215, 0.18), 0.5, 0.85, 0.0, 0.0),
    "ER_chair": ((0.17, 0.035, 0.045), 0.0, 0.35, 0.0, 0.0),
    "ER_chapeau": ((0.15, 0.065, 0.12), 0.0, 0.85, 0.0, 0.0),
    "ER_chapeau_brun": ((0.105, 0.05, 0.05), 0.0, 0.85, 0.0, 0.0),
    "ER_chapeau_chair": ((0.20, 0.095, 0.075), 0.0, 0.85, 0.0, 0.0),
    "ER_chapeau_noir": ((0.045, 0.027, 0.032), 0.0, 0.85, 0.0, 0.0),
    "ER_chapeau_sombre": ((0.065, 0.03, 0.055), 0.0, 0.85, 0.0, 0.0),
    "ER_cheveux": ((0.10, 0.12, 0.085), 0.0, 0.7, 0.0, 0.0),
    "ER_dents": ((0.62, 0.55, 0.38), 0.0, 0.4, 0.0, 0.0),
    "ER_ecorce": ((0.105, 0.078, 0.052), 0.5, 0.9, 0.0, 0.0),
    "ER_eventail": ((0.40, 0.23, 0.09), 0.0, 0.85, 0.0, 0.0),
    "ER_eventail_bord": ((0.62, 0.47, 0.24), 0.0, 0.85, 0.0, 0.0),
    "ER_fut_bleu": ((0.04, 0.11, 0.17), 0.8, 0.8, 0.0, 0.0),
    "ER_fut_jaune": ((0.50, 0.32, 0.03), 0.8, 0.8, 0.0, 0.0),
    "ER_lamelles": ((0.62, 0.30, 0.02), 0.0, 0.85, 0.0, 0.35),
    "ER_linceul": ((0.10, 0.105, 0.08), 0.4, 0.8, 0.0, 0.0),
    "ER_lueur": ((0.05, 0.85, 0.16), 0.0, 0.4, 0.0, 1.2),
    "ER_mousse": ((0.16, 0.20, 0.065), 0.0, 0.95, 0.0, 0.0),
    "ER_mousse_plate": ((0.07, 0.12, 0.02), 0.0, 1.0, 0.0, 0.0),
    "ER_mycelium": ((0.33, 0.31, 0.21), 0.0, 0.85, 0.0, 0.0),
    "ER_oeil": ((0.10, 1.0, 0.28), 0.0, 0.4, 0.0, 2.2),
    "ER_oeil_laiteux": ((0.45, 0.62, 0.42), 0.0, 0.2, 0.0, 0.3),
    "ER_os": ((0.55, 0.48, 0.35), 0.3, 0.6, 0.0, 0.0),
    "ER_peau": ((0.50, 0.47, 0.38), 0.3, 0.6, 0.0, 0.0),
    "ER_peau_infectee": ((0.105, 0.085, 0.055), 0.0, 0.85, 0.0, 0.0),
    "ER_peau_infectee_claire": ((0.20, 0.17, 0.07), 0.0, 0.85, 0.0, 0.0),
    "ER_peau_noyee": ((0.34, 0.34, 0.265), 0.35, 0.6, 0.0, 0.0),
    "ER_pied_champignon": ((0.36, 0.31, 0.22), 0.0, 0.85, 0.0, 0.0),
    "ER_poche": ((0.15, 0.075, 0.07), 0.0, 0.6, 0.0, 0.0),
    "ER_poche_claire": ((0.36, 0.19, 0.06), 0.0, 0.5, 0.0, 0.15),
    "ER_pustule": ((0.42, 0.30, 0.045), 0.0, 0.4, 0.0, 0.12),
    "ER_rouille": ((0.24, 0.085, 0.03), 0.0, 0.85, 0.0, 0.0),
    "ER_spore": ((0.80, 0.42, 0.008), 0.0, 0.85, 0.0, 0.6),
    "ER_tuyau": ((0.13, 0.15, 0.14), 0.6, 0.6, 0.3, 0.0),
    "ER_verrue": ((0.34, 0.25, 0.24), 0.0, 0.85, 0.0, 0.0),
}

PODS = [f"poche_{n}" for n in range(6)]
ROOTS = [f"racine_{n}" for n in range(14)]
BONES = ("tronc", "torse", "poitrine", "cou", "tete", "machoire", "bras_L", "bras_R", "avantbras_L", "avantbras_R", "main_L", "main_R", "cotes_L", "cotes_R", "griffe_R_0", "griffe_R_1", "griffe_R_2", "griffe_R_3")
NEUTRAL = still(BONES) | {f"{pod}.taille": 1.0 for pod in PODS} | {"coeur.taille": 1.0}


def pose(**groups):
    return {**NEUTRAL, **part(**groups)}


def pods(size):
    return {f"{pod}.taille": size for pod in PODS}


def claws(pitch):
    return {f"griffe_R_{n}.pitch": pitch for n in range(4)}


# Recroquevillée : les bras ramenés, la tête sur la poitrine.
ASLEEP = pose(torse=dict(pitch=14), poitrine=dict(pitch=16), cou=dict(pitch=14), tete=dict(pitch=20), bras_L=dict(pitch=12), avantbras_L=dict(pitch=14), bras_R=dict(pitch=10), avantbras_R=dict(pitch=12))
ROAR = pose(tronc=dict(pitch=-3), torse=dict(pitch=-8), poitrine=dict(pitch=-12), cou=dict(pitch=-12), tete=dict(pitch=-20), machoire=dict(pitch=34),
            bras_L=dict(pitch=-34, yaw=34, roll=-12), avantbras_L=dict(pitch=-20), main_L=dict(pitch=-24), bras_R=dict(pitch=-30, yaw=-38, roll=12), avantbras_R=dict(pitch=-24), main_R=dict(pitch=-18))
OPEN = {**pose(tronc=dict(pitch=-2), torse=dict(pitch=-9), poitrine=dict(pitch=-10), cou=dict(pitch=-8, yaw=10), tete=dict(pitch=10, roll=12), machoire=dict(pitch=22),
               bras_L=dict(pitch=10, yaw=36), avantbras_L=dict(pitch=6), bras_R=dict(pitch=8, yaw=-34), avantbras_R=dict(pitch=6), cotes_L=dict(yaw=58), cotes_R=dict(yaw=-58)), "coeur.taille": 1.15, **pods(0.45)}


# --- Mouvements réguliers ----------------------------------------------------------------------------
def breath(period, depth=1.0):
    """Elle respire et se balance."""
    return [sway("tronc.roll", 1.2 * depth, period), sway("torse.pitch", 1.5 * depth, period / 2), sway("poitrine.pitch", -1.8 * depth, period / 2, 0.1),
            sway("cou.yaw", 5.0 * depth, period, 0.15), sway("tete.yaw", 7.0 * depth, period, 0.22), sway("tete.roll", 4.0 * depth, period, 0.4),
            sway("bras_L.pitch", 2.5 * depth, period, 0.1), sway("avantbras_L.pitch", 3.0 * depth, period, 0.2), sway("main_L.pitch", 5.0 * depth, period, 0.3),
            sway("bras_R.pitch", 2.0 * depth, period, 0.5), sway("avantbras_R.pitch", 2.5 * depth, period, 0.6), sway("main_R.pitch", 3.0 * depth, period, 0.7)]


def swell(period):
    """Les poches à spores enflent l'une après l'autre."""
    return lambda t: {f"{pod}.taille": 0.09 * sin(2 * pi * (t / period - n / 6)) for n, pod in enumerate(PODS)}


def crawl(period, amount):
    """Les racines rampent l'une après l'autre : c'est ainsi qu'elle se tourne."""
    return lambda t: {f"{root}.roll": amount * sin(2 * pi * (t / period - n * 0.37)) for n, root in enumerate(ROOTS)}


def beat(period, amount=0.10):
    return sway("coeur.taille", amount, period)


# --- Les mouvements ----------------------------------------------------------------------------------
def _calm():
    asleep = Clip("endormie", 6.0, [(0, "doux", ASLEEP)], loop=True, moves=[*breath(6.0, 0.6), swell(3.0), beat(2.0, 0.05)])
    looks = {**ASLEEP, **part(tete=dict(pitch=-6, roll=14), cou=dict(pitch=0, yaw=-14))}
    wake = Clip("reveil", 5.0, [(0, "doux", ASLEEP), (0.9, "doux", ASLEEP), (1.5, "doux", looks), (2.0, "doux", looks), (2.9, "doux", ROAR), (4.0, "doux", ROAR), (5.0, "doux", NEUTRAL)],
                moves=[shake("tete.yaw", 5, 7, 2.8, 4.1), shake("machoire.pitch", 4, 11, 2.8, 4.1), shake("tronc.roll", 1.2, 6, 2.6, 4.0), swell(2.5)],
                events={"craque": 0.9, "rugit": 2.7})
    idle = Clip("repos", 8.0, [(0, "doux", {**NEUTRAL, "machoire.pitch": 5})], loop=True, moves=[*breath(8.0), sway("machoire.pitch", 4, 4.0, 0.2), swell(4.0), beat(2.0)])
    turn = Clip("tourne", 2.0, [(0, "doux", {**NEUTRAL, "machoire.pitch": 8, "torse.pitch": 4})], loop=True,
                moves=[crawl(1.0, 7), sway("tronc.roll", 2.4, 2.0), sway("torse.roll", -2.0, 2.0, 0.1), sway("bras_L.pitch", 5, 2.0, 0.2), sway("bras_R.pitch", 5, 2.0, 0.7), sway("tete.roll", 5, 2.0, 0.3), swell(2.0)],
                events={"rampe": [0.0, 1.0]})
    return [asleep, wake, idle, turn]


def _opened():
    """Elle se cabre, sa cage s'écarte : le cœur bat à découvert, puis tout se referme d'un coup."""
    reels = pose(torse=dict(pitch=10), poitrine=dict(pitch=14), tete=dict(pitch=18), bras_L=dict(pitch=6, yaw=-14), bras_R=dict(pitch=6, yaw=14))
    start = Clip("ouvre_debut", 1.6, [(0, "doux", NEUTRAL), (0.4, "freine", reels), (0.8, "doux", {**OPEN, "cotes_L.yaw": 0, "cotes_R.yaw": 0}), (1.1, "freine", {**OPEN, "cotes_L.yaw": 68, "cotes_R.yaw": -68}), (1.6, "doux", OPEN)],
                 moves=[shake("torse.roll", 2.0, 8, 0.1, 1.0)], events={"gemit": 0.1, "ouvre": 0.8})
    loop = Clip("ouverte", 2.0, [(0, "doux", OPEN)], loop=True, events={"bat": [0.0, 1.0]},
                moves=[beat(1.0, 0.2), sway("tete.roll", 6, 2.0, 0.2), sway("torse.pitch", 2.0, 2.0), sway("cotes_L.yaw", 4, 1.0, 0.1), sway("cotes_R.yaw", -4, 1.0, 0.1), sway("bras_L.pitch", 4, 2.0, 0.3), sway("bras_R.pitch", 4, 2.0, 0.6)])
    end = Clip("ouvre_fin", 1.4, [(0, "doux", OPEN), (0.35, "frappe", {**OPEN, "cotes_L.yaw": -3, "cotes_R.yaw": 3}), (0.8, "doux", {**reels, **pods(0.8)}), (1.4, "doux", NEUTRAL)], events={"ferme": 0.35})
    return [start, loop, end]


def _hurt():
    back = pose(torse=dict(pitch=-9, yaw=12), poitrine=dict(pitch=-8), tete=dict(pitch=-16, yaw=-18), machoire=dict(pitch=24), bras_L=dict(pitch=-12, yaw=12), bras_R=dict(pitch=-8, yaw=-10))
    flinch = Clip("touchee", 1.0, [(0, "doux", NEUTRAL), (0.16, "freine", back), (1.0, "doux", NEUTRAL)], events={"gemit": 0.05})
    howls = {**ROAR, **part(cotes_L=dict(yaw=60), cotes_R=dict(yaw=-60))}
    sags = {**pose(tronc=dict(pitch=6, roll=4), torse=dict(pitch=30, roll=6), poitrine=dict(pitch=26), cou=dict(pitch=22), tete=dict(pitch=30, roll=16), machoire=dict(pitch=26), cotes_L=dict(yaw=40), cotes_R=dict(yaw=-46),
                   bras_L=dict(pitch=-14, yaw=8), avantbras_L=dict(pitch=-30), bras_R=dict(pitch=-10, yaw=-6), avantbras_R=dict(pitch=-32)), "coeur.taille": 0.55, **pods(0.3)}
    death = Clip("mort", 8.0, [(0, "doux", NEUTRAL), (0.5, "freine", howls), (2.6, "doux", howls), (3.4, "doux", {**howls, **part(torse=dict(pitch=2, roll=-6), tete=dict(pitch=-6, roll=-14))}), (4.6, "frappe", sags),
                               (4.9, "freine", {**sags, "torse.pitch": 27}), (5.3, "doux", sags), (8.0, "doux", {**sags, "tete.pitch": 36, "machoire.pitch": 32})],
                 moves=[shake("tete.yaw", 9, 6, 0.4, 2.8), shake("torse.roll", 2.5, 7, 0.3, 3.0), shake("machoire.pitch", 5, 10, 0.5, 2.8), beat(0.5, 0.05)], events={"rugit": 0.3, "craque": [2.8, 3.8], "s_effondre": 4.6, "s_eteint": 5.4})
    return [flinch, death]


def _sweep():
    """Le bras griffu part loin derrière elle, à droite, rase le sol et finit à gauche."""
    away = {**pose(tronc=dict(pitch=4), torse=dict(pitch=14, yaw=-34), poitrine=dict(pitch=8, yaw=-26), tete=dict(yaw=34, pitch=-14), machoire=dict(pitch=14), bras_R=dict(pitch=-22, yaw=-26), avantbras_R=dict(pitch=-34), main_R=dict(pitch=-20), bras_L=dict(pitch=14)), **claws(-20)}
    start = {**away, **part(tronc=dict(pitch=8), torse=dict(pitch=26, yaw=-30), bras_R=dict(pitch=-30, yaw=-20))}
    past = {**start, **part(torse=dict(pitch=24, yaw=34), poitrine=dict(pitch=10, yaw=24), tete=dict(yaw=-10, pitch=-18), bras_R=dict(pitch=-28, yaw=24), bras_L=dict(pitch=18, yaw=26)), **claws(12)}
    return Clip("fauche", 3.4, [(0, "doux", NEUTRAL), (0.9, "doux", away), (1.25, "frappe", start), (1.75, "droit", past), (2.1, "freine", {**past, "torse.yaw": 42}), (2.6, "doux", past), (3.4, "doux", NEUTRAL)],
                moves=[crawl(0.8, 2.0)], events={"leve": 0.2, "fauche": 1.2, "racle": 1.4})


def _smash():
    """Les deux bras montent au-dessus de la tête et s'abattent ; trois racines filent sous la terre."""
    high = {**pose(tronc=dict(pitch=-3), torse=dict(pitch=-13), poitrine=dict(pitch=-12), tete=dict(pitch=8), machoire=dict(pitch=26), bras_L=dict(pitch=-104, yaw=-8), avantbras_L=dict(pitch=-26), main_L=dict(pitch=-20),
                   bras_R=dict(pitch=-104, yaw=10), avantbras_R=dict(pitch=-26), main_R=dict(pitch=-20)), **claws(-16)}
    down = {**pose(tronc=dict(pitch=8), torse=dict(pitch=27), poitrine=dict(pitch=18), tete=dict(pitch=-30), machoire=dict(pitch=30), bras_L=dict(pitch=-36, yaw=-10), avantbras_L=dict(pitch=-18), bras_R=dict(pitch=-32, yaw=12), avantbras_R=dict(pitch=-20)), **claws(18)}
    return Clip("ecrase", 4.0, [(0, "doux", NEUTRAL), (0.95, "doux", high), (1.25, "doux", {**high, "torse.pitch": -17}), (1.45, "frappe", down), (2.9, "doux", down), (4.0, "doux", NEUTRAL)],
                moves=[shake("bras_L.pitch", 1.5, 9, 1.45, 2.8), shake("bras_R.pitch", 1.5, 8, 1.45, 2.8), shake("torse.pitch", 1.2, 11, 1.45, 2.0)], events={"leve": 0.2, "impact": 1.45, "racines": 1.6})


def _breath_attack():
    """Elle gonfle, puis vide ses poumons en balayant de sa gauche à sa droite."""
    full = {**pose(torse=dict(pitch=-12, yaw=14), poitrine=dict(pitch=-14, yaw=14), cou=dict(pitch=-10), tete=dict(pitch=-14, yaw=10), machoire=dict(pitch=6), bras_L=dict(pitch=10, yaw=18), bras_R=dict(pitch=10, yaw=-18)), **pods(1.35)}
    blow = {**pose(tronc=dict(pitch=4), torse=dict(pitch=16, yaw=14), poitrine=dict(pitch=14, yaw=14), cou=dict(pitch=4), tete=dict(pitch=2, yaw=10), machoire=dict(pitch=40), bras_L=dict(pitch=24, yaw=22), bras_R=dict(pitch=22, yaw=-22)), **pods(1.2)}
    other = {**blow, **part(torse=dict(yaw=-14), poitrine=dict(yaw=-14), tete=dict(yaw=-10)), **pods(0.7)}
    return Clip("souffle", 5.4, [(0, "doux", NEUTRAL), (1.0, "doux", full), (1.4, "frappe", blow), (4.2, "droit", other), (4.5, "doux", {**other, "machoire.pitch": 14}), (5.4, "doux", NEUTRAL)],
                moves=[shake("tete.roll", 2.0, 9, 1.4, 4.2), shake("machoire.pitch", 3.0, 12, 1.4, 4.2)], events={"inspire": 0.15, "souffle_debut": 1.4, "souffle_fin": 4.2})


def _pods():
    """Elle se ramasse, ses poches enflent, enflent… et crèvent toutes ensemble."""
    curl = pose(torse=dict(pitch=22), poitrine=dict(pitch=24), cou=dict(pitch=10), tete=dict(pitch=16), bras_L=dict(pitch=4, yaw=-22), avantbras_L=dict(pitch=-24), bras_R=dict(pitch=4, yaw=22), avantbras_R=dict(pitch=-24))
    burst = {**pose(torse=dict(pitch=-8), poitrine=dict(pitch=-10), tete=dict(pitch=-24), machoire=dict(pitch=32), bras_L=dict(pitch=6, yaw=34), bras_R=dict(pitch=6, yaw=-34)), **pods(0.35)}
    return Clip("poches", 4.4, [(0, "doux", NEUTRAL), (0.8, "doux", {**curl, **pods(1.3)}), (2.1, "frappe", {**curl, **pods(2.1)}), (2.25, "freine", burst), (3.2, "doux", burst), (4.4, "doux", NEUTRAL)],
                moves=[shake("poitrine.roll", 2.4, 10, 0.7, 2.2), shake("torse.pitch", 1.6, 13, 1.2, 2.2)], events={"enfle": 0.3, "creve": 2.2})


def _scream():
    """Le cri : elle plante ses mains, hurle, et la terre ondule autour d'elle."""
    plant = {**pose(tronc=dict(pitch=5), torse=dict(pitch=20), poitrine=dict(pitch=12), tete=dict(pitch=10), bras_L=dict(pitch=-26, yaw=10), avantbras_L=dict(pitch=-14), bras_R=dict(pitch=-24, yaw=-10), avantbras_R=dict(pitch=-14)), **pods(1.2)}
    howl = {**plant, **part(torse=dict(pitch=10), poitrine=dict(pitch=-4), cou=dict(pitch=-20), tete=dict(pitch=-26), machoire=dict(pitch=42))}
    return Clip("cri", 5.0, [(0, "doux", NEUTRAL), (0.6, "doux", plant), (1.3, "doux", {**plant, "tete.pitch": 18}), (1.6, "frappe", howl), (3.4, "doux", howl), (5.0, "doux", NEUTRAL)],
                moves=[shake("tete.yaw", 6, 8, 1.5, 3.5), shake("machoire.pitch", 4, 13, 1.5, 3.5), shake("tronc.roll", 1.4, 7, 1.5, 3.4), crawl(0.7, 4.0)], events={"inspire": 0.5, "cri": 1.55})


CLIPS = [*_calm(), *_opened(), *_hurt(), _sweep(), _smash(), _breath_attack(), _pods(), _scream()]
