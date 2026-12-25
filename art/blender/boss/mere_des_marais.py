"""La Mère des marais : couleurs et repos. Ses attaques restent à dessiner (docs/BOSS.md).

Enracinée au milieu de ses cocons : le tronc se balance, la poitrine respire, les poches à spores enflent
l'une après l'autre, la mâchoire pend et la tête suit lentement.
"""
from math import pi, sin

from clip import Clip
from pose import RootedBody

SOURCE, RIG = "mere_des_marais", "ER_squelette"
EXTRA_BONES = {}
BODY = RootedBody
TOP = ((0.10, 0.15, 0.04), 0.45)  # de la mousse sur ce qui regarde le ciel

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

REST_SECONDS = 8.0
STILL = {f"{bone}.{turn}": 0 for bone in ("tronc", "torse", "poitrine", "cou", "tete", "machoire", "bras_L", "bras_R", "avantbras_L", "avantbras_R", "main_L", "main_R")
         for turn in ("pitch", "yaw", "roll")}


def _wave(t, turns=1, late=0.0):
    """Une onde qui boucle avec le mouvement : `turns` allers-retours, en retard de `late` tour."""
    return sin(2 * pi * (turns * t / REST_SECONDS - late))


def _breathe(t):
    return {
        "tronc.roll": 1.2 * _wave(t), "torse.pitch": 1.5 * _wave(t, 2), "poitrine.pitch": -1.8 * _wave(t, 2, 0.1),
        "cou.yaw": 5.0 * _wave(t, 1, 0.15), "tete.yaw": 7.0 * _wave(t, 1, 0.22), "tete.roll": 4.0 * _wave(t, 1, 0.4),
        "machoire.pitch": 5.0 + 4.0 * _wave(t, 2, 0.2),
        "bras_L.pitch": 2.5 * _wave(t, 1, 0.1), "avantbras_L.pitch": 3.0 * _wave(t, 1, 0.2), "main_L.pitch": 5.0 * _wave(t, 1, 0.3),
        "bras_R.pitch": 2.0 * _wave(t, 1, 0.5), "avantbras_R.pitch": 2.5 * _wave(t, 1, 0.6), "main_R.pitch": 3.0 * _wave(t, 1, 0.7),
    }


def _swell(t):
    """Les poches à spores enflent l'une après l'autre."""
    return {f"poche_{n}.taille": 1.0 + 0.09 * _wave(t, 2, n / 6) for n in range(6)}


CLIPS = [Clip("repos", REST_SECONDS, [(0.0, "doux", STILL)], loop=True, moves=[_breathe, _swell])]
