"""La Sentinelle des Portes : neuf mètres d'acier, des vérins, un canon rotatif, un réacteur."""
import numpy as np

from atelier.dsp import RATE, band, cut, fade, level, loop, mix, pitch, seconds, source
from atelier.synth import bump, clock, noise, sweep, thump


def _servo(k):
    """Un vérin : un moteur qui monte en régime, sifflement et engrenages."""
    length = (0.7, 0.9)[k]
    top = (210, 165)[k]
    turn = 2 * np.pi * np.cumsum(top * (0.55 + 0.45 * bump(length, 0.4, 1.0))) / RATE
    motor = np.sin(turn) + 0.6 * np.sin(2 * turn) + 0.35 * np.sin(5.02 * turn) + 0.2 * np.sign(np.sin(8 * turn))
    return mix((level(band(motor.astype(np.float32), 120, 1800) * bump(length, 0.3, 0.8), -20), 1.0, 0), (level(noise(length, 100 + k, 1500, 5000) * bump(length, 0.3), -33), 1.0, 0))


def _step(k):
    """Le sol encaisse vingt tonnes : choc sourd, tôle qui résonne, neige tassée."""
    plate = pitch(source("metal/" + ("metal_08", "metal_09", "slam_02")[k]), 0.62)
    return mix((thump((43, 40, 46)[k], 0.6, 8), 0.8, 0), (level(band(plate, 40, 1500), -14), 1.0, 0),
               (level(cut(band(source("neige/Corsica_S-Walking_on_snow_covered_gravel_" + ("04", "10", "12")[k]), 80, 2500), 0.5, 0.3), -23), 1.0, 0.03))


def _horn(_k):
    """Son rugissement : trois cornes d'alerte désaccordées, et la tôle qui vibre."""
    t = clock(2.2)
    swell = np.minimum(1, t / 0.12) * np.minimum(1, (2.2 - t) / 0.7)
    slide = 1 + 0.05 * np.minimum(1, t / 0.25) - 0.10 * np.maximum(0, t - 1.4)
    reeds = sum(np.sign(np.sin(2 * np.pi * np.cumsum(f * slide) / RATE)) * g for f, g in ((58.0, 1.0), (87.4, 0.7), (117.3, 0.5)))
    rattle = 1 + 0.3 * np.sin(2 * np.pi * 23 * t)
    return mix((level(band((reeds * rattle * swell).astype(np.float32), 45, 900), -12), 1.0, 0), (level(noise(2.2, 110, 300, 2200) * swell, -26), 1.0, 0))


def _alarm(_k):
    beep = lambda f: band(np.sign(np.sin(2 * np.pi * f * clock(0.16))).astype(np.float32), 300, 2600) * bump(0.16, 0.1, 0.4)
    return mix(*[(level(beep(f), -17), 1.0, 0.2 * i) for i, f in enumerate((740, 740, 988))])


def _spool(_k):
    """Les tubes prennent leur élan : on a une seconde pour se mettre à couvert."""
    whine = sweep(70, 620, 1.0, 0.8) + 0.5 * sweep(141, 1244, 1.0, 0.8)
    return mix((level(band(whine, 60, 2500) * np.linspace(0.2, 1, seconds(1.0)), -18), 1.0, 0), (level(noise(1.0, 111, 800, 4500) * np.linspace(0, 1, seconds(1.0)) ** 2, -27), 1.0, 0),
               (level(source("metal/lock_open_01"), -20), 1.0, 0))


def _shot(k):
    """Un coup du canon rotatif ; le jeu en enchaîne une dizaine par seconde."""
    crack = noise(0.13, 120 + k, 180, 5200) * np.exp(-clock(0.13) * 38)
    return fade(mix((level(crack, -9), 1.0, 0), (thump((92, 86, 98)[k], 0.16, 26), 0.7, 0), (level(cut(source("metal/metal_hit_01"), 0.09), -23), 1.0, 0.01)))


def _slam(_k):
    """Le bouclier de la porte P-07 s'abat : le coup, l'onde qui roule, la neige qui retombe."""
    door = pitch(source("metal/metal_12"), 0.55)
    ring = pitch(source("metal/gong_02"), 0.45)
    wave = noise(1.4, 113, 40, 420) * np.exp(-clock(1.4) * 3.2)
    snow = noise(1.2, 114, 900, 5000) * bump(1.2, 0.15, 1.5)
    return mix((thump(36, 1.0, 5), 1.0, 0), (level(band(door, 35, 2500), -9), 1.0, 0), (level(ring, -19), 1.0, 0.02), (level(wave, -12), 1.0, 0.02), (level(snow, -27), 1.0, 0.12))


def _ram(_k):
    return mix((thump(48, 0.6, 9), 0.8, 0), (level(pitch(source("metal/slam_02"), 0.6), -9), 1.0, 0), (level(pitch(source("metal/metal_falling_01"), 0.7), -20), 1.0, 0.08))


def _scrape(_k):
    drag = band(noise(0.55, 115, 250, 3000) * bump(0.55, 0.7, 1.2), 250, 3000) * (1 + 0.5 * np.sign(np.sin(2 * np.pi * 34 * clock(0.55))))
    return mix((level(drag.astype(np.float32), -18), 1.0, 0), (level(pitch(source("metal/metal_sheet_03"), 0.5), -22), 1.0, 0.1))


def _steam(_k):
    jet = noise(1.7, 116, 1100, 8000) * bump(1.7, 0.06, 1.0) ** 1.6
    return mix((level(jet, -17), 1.0, 0), (level(noise(1.7, 117, 120, 500) * bump(1.7, 0.1, 1.2), -24), 1.0, 0))


def _vents(k):
    """Les volets du réacteur claquent en s'ouvrant (1) ou en se fermant (2)."""
    return mix((level(pitch(source("metal/" + ("metal_open_01", "metal_slam_01")[k]), 0.7), -14), 1.0, 0), (level(_servo(1), -24), 1.0, 0))


def _beam(_k):
    """Le projecteur cherche : un bourdonnement qui met mal à l'aise. En boucle."""
    t = clock(4.0)
    hum = np.sin(2 * np.pi * 110 * t) + 0.6 * np.sin(2 * np.pi * 110.5 * t) + 0.25 * np.sin(2 * np.pi * 660 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.5 * t))
    return hum.astype(np.float32)


def _reactor(_k):
    """Le réacteur, qu'on entend en approchant. En boucle."""
    t = clock(4.0)
    core = sum(g * np.sin(2 * np.pi * f * t) for f, g in ((44, 1.0), (66, 0.5), (88.25, 0.5), (132.5, 0.25)))
    return mix((level((core * (0.8 + 0.2 * np.sin(2 * np.pi * t))).astype(np.float32), -18), 1.0, 0), (level(loop(noise(5.0, 118, 200, 900), 1.0)[:len(t)], -31), 1.0, 0))


def _blast(_k):
    return mix((thump(40, 1.1, 5), 0.9, 0), (level(pitch(source("metal/explosion"), 0.55), -9), 1.0, 0), (level(noise(1.6, 119, 60, 900) * np.exp(-clock(1.6) * 3), -14), 1.0, 0),
               (level(pitch(source("metal/metal_falling_01"), 0.75), -20), 1.0, 0.35))


def _powers_down(_k):
    """L'œil s'éteint : la machine retombe dans le silence."""
    fall = sweep(420, 28, 2.6, 0.7) + 0.5 * sweep(842, 57, 2.6, 0.7)
    return fade(level(band(fall, 25, 1500) * np.linspace(1, 0.1, seconds(2.6)), -18), 0.01, 0.5)


LOOPS = {"robot_faisceau", "robot_reacteur"}
SOUNDS = {
    "robot_verin": (_servo, 2, -20), "robot_pas": (_step, 3, -9), "robot_rugit": (_horn, 1, -9), "robot_alarme": (_alarm, 1, -16),
    "robot_elan": (_spool, 1, -17), "robot_tir": (_shot, 3, -10), "robot_bouclier": (_slam, 1, -7), "robot_choc": (_ram, 1, -9),
    "robot_racle": (_scrape, 1, -16), "robot_vapeur": (_steam, 1, -17), "robot_volets": (_vents, 2, -14), "robot_faisceau": (_beam, 1, -26),
    "robot_reacteur": (_reactor, 1, -20), "robot_explose": (_blast, 1, -7), "robot_eteint": (_powers_down, 1, -15),
}
