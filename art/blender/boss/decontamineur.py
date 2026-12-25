"""Le Décontamineur, mini-boss des Terres noyées : couleurs et repos. Ses attaques restent à dessiner (docs/BOSS.md).

Un homme des serres que les champignons ont gardé debout dans sa combinaison : il souffle lourdement sous sa
cuve, la lance pend, la main griffue tressaille.
"""
from math import pi, sin

from clip import Clip

SOURCE, RIG = "decontamineur", "DC_squelette"
EXTRA_BONES = {}
TOP = ((0.12, 0.13, 0.05), 0.35)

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

REST_SECONDS = 6.0
CLAWS = [f"griffe_{n}" for n in range(4)]
STILL = {f"{bone}.{turn}": 0 for bone in ("bassin", "torse", "tete", "bras_R", "avantbras_R", "bras_L", "avantbras_L", "main_L", *CLAWS)
         for turn in ("pitch", "yaw", "roll")}
STILL |= {"corps.x": 0, "corps.y": 0, "corps.z": -0.06}


def _wave(t, turns=1, late=0.0):
    """Une onde qui boucle avec le mouvement : `turns` allers-retours, en retard de `late` tour."""
    return sin(2 * pi * (turns * t / REST_SECONDS - late))


def _breathe(t):
    return {
        "corps.z": 0.025 * _wave(t, 2), "corps.y": 0.04 * _wave(t), "torse.pitch": 5.0 + 3.0 * _wave(t, 2, 0.1), "torse.roll": 1.5 * _wave(t),
        "tete.pitch": 4.0 - 2.5 * _wave(t, 2, 0.2), "tete.yaw": 9.0 * _wave(t, 1, 0.2), "tete.roll": 4.0 * _wave(t, 1, 0.45),
        "bras_R.pitch": 2.0 * _wave(t, 2, 0.2), "avantbras_R.pitch": 6.0 + 2.5 * _wave(t, 2, 0.3),
        "bras_L.pitch": -3.0 * _wave(t, 1, 0.1), "avantbras_L.pitch": -4.0 * _wave(t, 1, 0.25),
    }


def _twitch(t):
    return {f"{claw}.pitch": 7.0 * _wave(t, 3, n / 5) for n, claw in enumerate(CLAWS)}


CLIPS = [Clip("repos", REST_SECONDS, [(0.0, "doux", STILL)], loop=True, moves=[_breathe, _twitch])]
