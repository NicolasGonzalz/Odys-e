"""Le Foreur, mini-boss du Site des Portes : couleurs et repos. Ses attaques restent à dessiner (docs/BOSS.md).

Une machine de forage laissée seule dans sa mine : la foreuse tourne à vide, la pince cherche au-dessus d'elle,
les trois optiques balaient la salle.
"""
from math import pi, sin

from clip import Clip
from pose import RootedBody

SOURCE, RIG = "foreur", "FO_squelette"
EXTRA_BONES = {}
BODY = RootedBody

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

REST_SECONDS = 6.0
STILL = {f"{bone}.{turn}": 0 for bone in ("tete", "foreuse_bras", "queue_1", "queue_2", "queue_3", "pince_R", "pince_L") for turn in ("pitch", "yaw")} | {"foreuse.tour": 0}


def _wave(t, turns=1, late=0.0):
    """Une onde qui boucle avec le mouvement : `turns` allers-retours, en retard de `late` tour."""
    return sin(2 * pi * (turns * t / REST_SECONDS - late))


def _search(t):
    claw = 9.0 + 9.0 * _wave(t, 3)
    return {
        "tete.yaw": 22.0 * _wave(t), "tete.pitch": 3.0 * _wave(t, 2), "foreuse_bras.pitch": 3.0 * _wave(t, 1, 0.2), "foreuse_bras.yaw": 5.0 * _wave(t, 1, 0.1),
        "queue_1.yaw": 7.0 * _wave(t, 1, 0.3), "queue_2.pitch": 5.0 * _wave(t, 2, 0.1), "queue_3.yaw": 12.0 * _wave(t, 1, 0.45),
        "pince_R.yaw": -claw, "pince_L.yaw": claw,
    }


def _spin(t):
    return {"foreuse.tour": 360.0 * 2 * t / REST_SECONDS}


CLIPS = [Clip("repos", REST_SECONDS, [(0.0, "doux", STILL)], loop=True, moves=[_search, _spin])]
