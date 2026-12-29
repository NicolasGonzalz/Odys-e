"""La trame principale (docs/ZONES.md) : disjoncteur, levier, Grande Porte, wagon, chute de la muraille."""
import numpy as np

from atelier.dsp import RATE, fade, level, mix, pitch, source
from atelier.synth import bump, clock, drift, noise, thump


def _breaker(_k):
    """La manette claque, puis le courant monte et ronfle."""
    hum = (np.sin(2 * np.pi * 50 * clock(2.4)) + 0.5 * np.sin(2 * np.pi * 150 * clock(2.4))).astype(np.float32) * bump(2.4, 0.3, 0.7)
    return mix((level(pitch(source("metal/slam_02"), 1.25), -9), 1.0, 0), (level(source("metal/lock_open_01"), -15), 1.0, 0.03), (level(hum, -19), 1.0, 0.12), (level(noise(0.35, 501, 3000, 9000) * bump(0.35, 0.1, 1.0), -22), 1.0, 0.1))


def _lever(_k):
    """Un grand levier grippé : il grince, puis tombe dans son cran."""
    return mix((level(pitch(source("metal/metal_open_01"), 0.6), -13), 1.0, 0), (level(pitch(source("metal/metal_slam_01"), 0.65), -8), 1.0, 0.65), (thump(44, 0.8, 7), 0.9, 0.66))


def _gate(_k):
    """Le disque de 200 tonnes : les verrous lâchent, il tourne, puis descend et touche le fond."""
    bolts = [(level(pitch(source("metal/metal_12"), 0.5 + 0.02 * n), -13), 1.0, 0.5 + 0.09 * n) for n in range(8)]
    turning = level(noise(4.2, 502, 60, 700) * drift(4.2, 503, 0.25, 0.5, 1.0) * bump(4.2, 0.5, 0.6), -16)
    sinking = level(noise(6.4, 504, 25, 260) * bump(6.4, 0.6, 0.6), -9)
    groans = [(level(pitch(source("metal/metal_open_01"), 0.32 + 0.05 * n), -17), 1.0, 1.2 + 1.9 * n) for n in range(4)]
    return fade(mix(*bolts, (turning, 1.0, 1.0), (sinking, 1.0, 5.0), *groans, (thump(30, 1.6, 3), 1.0, 11.0), (level(pitch(source("metal/slam_02"), 0.4), -10), 1.0, 11.0)), 0.01, 0.8)


def _wagon(_k):
    """Le wagon : les portes, le départ, les joints des rails de plus en plus serrés, puis les freins."""
    length, beats, at = 9.6, [], 1.6
    while at < 8.8:
        beats += [(level(pitch(source("metal/hammer_02"), 0.45), -20), 1.0, at), (thump(58, 0.16, 20), 0.35, at + 0.11)]
        at += max(0.36, 1.0 - 0.32 * (at - 1.6)) if at < 7.0 else 0.6
    roll = level(noise(length, 505, 40, 420) * bump(length, 0.5, 0.5), -13)
    brakes = np.sin(2 * np.pi * np.cumsum(2300 - 500 * clock(1.6)) / RATE).astype(np.float32) * bump(1.6, 0.4, 0.8)
    return fade(mix((level(pitch(source("metal/metal_slam_01"), 0.8), -12), 1.0, 0.1), (roll, 1.0, 0.3), *beats, (level(brakes, -30), 1.0, 7.9), (level(pitch(source("metal/lock_open_01"), 0.7), -14), 1.0, 9.8)), 0.01, 0.5)


def _wall(_k):
    """Trois kilomètres de racines rentrent sous terre : un grondement de séisme, le bois qui rompt au loin."""
    length = 13.0
    quake = level(noise(length, 506, 18, 160) * drift(length, 507, 0.5, 0.6, 1.0) * bump(length, 0.35, 0.5), -8)
    rng = np.random.default_rng(508)
    snaps = [(level(pitch(source("bois/" + ("wood_breaking_01", "wood_breaking_02", "wood_falling_03", "wood_cracking_02")[n % 4]), rng.uniform(0.3, 0.55)), rng.uniform(-22, -15)), 1.0, 0.5 + 0.5 * n) for n in range(20)]
    blows = [(thump(rng.uniform(26, 40), 1.2, 4), rng.uniform(0.4, 0.8), 0.3 + 1.1 * n) for n in range(9)]
    return fade(mix((quake, 1.0, 0), *snaps, *blows), 0.05, 2.0)


SOUNDS = {"disjoncteur": (_breaker, 1, -10), "levier": (_lever, 1, -9), "porte_disque": (_gate, 1, -7), "wagon_roule": (_wagon, 1, -11), "muraille_tombe": (_wall, 1, -7)}
