"""Les arènes des boss qui se ferment (docs/BOSS.md) : ronces, barrières, éboulement, grille, blizzard ; et leur réouverture."""
import numpy as np

from atelier.dsp import band, fade, level, mix, pitch, source
from atelier.synth import bump, clock, drift, noise, thump


def _brambles(_k):
    """Les ronces poussent : la terre se soulève, le bois craque en montant, les feuilles frottent."""
    cracks = [(level(pitch(source("bois/wood_cracking_0" + str(1 + n % 4)), 0.55 + 0.06 * (n % 4)), -17 - (n % 3)), 1.0, 0.24 * n) for n in range(10)]
    leaves = [(level(pitch(source("feuilles/rustle" + name), 0.7), -23), 1.0, 0.35 * n) for n, name in enumerate(("02", "07", "10", "13", "16", "18"))]
    return mix((level(noise(2.8, 400, 30, 240) * bump(2.8, 0.35, 0.8), -13), 1.0, 0), *cracks, *leaves)


def _barrier(k):
    """Un panneau d'acier s'abat sur le bitume et rebondit."""
    plate = pitch(source("metal/" + ("metal_12", "slam_02", "metal_slam_01")[k]), (0.75, 0.7, 0.62)[k])
    return mix((thump((50, 46, 54)[k], 0.5, 9), 0.9, 0), (level(plate, -10), 1.0, 0), (level(pitch(plate, 1.2), -19), 1.0, 0.28), (level(pitch(source("metal/metal_falling_01"), 0.9), -21), 1.0, 0.1))


def _rockfall(_k):
    """Le tunnel s'éboule : un grondement, des blocs, puis les cailloux qui finissent de rouler."""
    rng = np.random.default_rng(405)
    blocks = [(level(pitch(source("pierre/stones_0" + str(1 + n % 4)), rng.uniform(0.35, 0.75)), -13 - 0.6 * n), 1.0, 0.1 + 0.17 * n) for n in range(12)]
    falls = [(thump(rng.uniform(34, 56), 0.7, 7), 0.8 - 0.05 * n, 0.15 + 0.24 * n) for n in range(8)]
    return fade(mix((level(noise(3.2, 406, 25, 320) * bump(3.2, 0.25, 0.9), -10), 1.0, 0), *blocks, *falls), 0.01, 0.4)


def _shutter(_k):
    """La grille descend dans ses rails, cran après cran, et claque."""
    notches = [(level(pitch(source("metal/tools_0" + ("5", "8")[n % 2]), 0.8), -21), 1.0, 0.09 * n) for n in range(9)]
    return mix(*notches, (level(noise(0.85, 407, 300, 2500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 23 * clock(0.85)))), -24), 1.0, 0), (level(pitch(source("metal/metal_12"), 0.8), -9), 1.0, 0.85), (thump(54, 0.5, 9), 0.9, 0.85))


def _blizzard(_k):
    """Le vent se lève d'un coup et se referme."""
    length = 5.0
    gust = bump(length, 0.45, 0.9)
    howl = np.sin(2 * np.pi * np.cumsum(260 + 240 * drift(length, 408, 0.9) * gust) / 44100).astype(np.float32) * gust
    return fade(mix((level(noise(length, 409, 120, 1500) * gust * drift(length, 410, 0.4, 0.6, 1.0), -11), 1.0, 0), (level(howl, -23), 1.0, 0), (level(noise(length, 411, 2500, 8000) * gust, -25), 1.0, 0)), 0.1, 0.8)


def _reopens(_k):
    """Ce qui barrait la route cède : un craquement qui retombe, un souffle."""
    return fade(mix((level(noise(2.0, 412, 40, 400) * bump(2.0, 0.15, 0.8), -14), 1.0, 0), (level(pitch(source("bois/wood_breaking_02"), 0.6), -17), 1.0, 0.05), (level(pitch(source("pierre/stones_01"), 0.6), -18), 1.0, 0.25)), 0.01, 0.4)


SOUNDS = {
    "arene_ronces": (_brambles, 1, -8), "arene_barriere": (_barrier, 3, -10), "arene_eboulement": (_rockfall, 1, -7), "arene_grille": (_shutter, 1, -10),
    "arene_blizzard": (_blizzard, 1, -9), "arene_rouvre": (_reopens, 1, -12),
}
