"""Le bracelet de stase, les messages, les moments d'histoire."""
import numpy as np

from atelier.dsp import band, cut, fade, level, mix, seconds, source
from atelier.synth import bump, chime, clock, noise, sweep, thump


def _click(k):
    tick = band(source(f"interface/{('click_002', 'click_003')[k]}"), 200, 5000)
    return mix((level(tick, -22), 1.0, 0), (chime((1245, 1175)[k], 0.07, 60), 0.12, 0))


def _tab(k):
    return mix((chime((880, 988)[k], 0.16, 26), 0.5, 0), (level(noise(0.1, 40 + k, 1500, 6000) * bump(0.1, 0.3), -34), 1.0, 0))


def _hologram(up):
    """L'hologramme s'allume (ou s'éteint) : un souffle qui glisse, et deux notes."""
    air = noise(0.42, 50, 700, 4500) * bump(0.42, 0.35 if up else 0.2, 1.6)
    slide = sweep(*((260, 780) if up else (700, 230)), 0.3, 0.7) * bump(0.3, 0.4)
    notes = (587, 880) if up else (740, 494)
    return mix((level(air, -27), 1.0, 0), (level(slide, -26), 1.0, 0), (chime(notes[0], 0.5, 10), 0.10, 0.05), (chime(notes[1], 0.6, 9), 0.10, 0.13))


def _refused(_k):
    return mix((chime(262, 0.25, 16), 0.5, 0), (chime(233, 0.35, 13), 0.5, 0.11))


def _notice(_k):
    return mix((chime(784, 0.6, 9), 0.4, 0), (chime(1047, 0.7, 8), 0.3, 0.09))


def _crafted(_k):
    return mix((level(cut(source("metal/tools_08"), 0.3), -24), 1.0, 0), (chime(587, 0.8, 7), 0.22, 0.06),
               (chime(784, 0.8, 7), 0.22, 0.15), (chime(1175, 1.0, 6), 0.18, 0.24))


def _clue(_k):
    """Une page qu'on déplie, et un accord qui interroge."""
    notes = [(chime(f, 2.4, 2.4), g, at) for f, g, at in ((294, 0.16, 0.25), (440, 0.13, 0.33), (659, 0.12, 0.45), (831, 0.07, 0.62))]
    return mix((level(source("objets/book_01"), -20), 1.0, 0), *notes)


def _awakening(_k):
    """La capsule s'ouvre : verrous, air qui s'échappe, bourdonnement qui s'éteint, et la première note."""
    t = clock(5.0)
    hum = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 110.4 * t)) * np.exp(-t * 0.7)
    hiss = noise(3.2, 61, 900, 7000) * bump(3.2, 0.06, 1.4) ** 1.5
    notes = [(chime(f, 3.2, 1.5), 0.10, at) for f, at in ((220, 1.5), (330, 1.8), (494, 2.2), (659, 2.7))]
    return mix((level(source("metal/metal_slam_01"), -14), 1.0, 0), (level(source("metal/lock_open_01"), -20), 1.0, 0.18),
               (level(hum.astype(np.float32), -20), 1.0, 0), (level(hiss, -19), 1.0, 0.35), *notes)


def _death(_k):
    fall = (sweep(196, 49, 2.6, 0.6) + 0.5 * sweep(392, 98, 2.6, 0.6)) * np.exp(-clock(2.6) * 1.3)
    air = noise(2.6, 62, 80, 500) * np.exp(-clock(2.6) * 1.6)
    return fade(mix((thump(48, 0.9, 5), 0.5, 0), (level(fall, -19), 1.0, 0), (level(air, -22), 1.0, 0)), 0.002, 0.6)


def _hurt(k):
    """Un coup reçu : mat, sans cri."""
    return mix((thump((84, 74)[k], 0.25, 20), 0.5, 0), (level(band(source(f"objets/hit_0{k + 3}"), 80, 1600), -16), 1.0, 0))


def _heartbeat(_k):
    """Deux battements : la vie est basse."""
    return mix((thump(52, 0.25, 18), 0.6, 0), (thump(46, 0.3, 16), 0.42, 0.24), (np.zeros(seconds(0.55), np.float32), 0, 0))


def _breath(k):
    """Le souffle court après l'effort : on inspire, on expire."""
    formant = lambda length, seed, a, b, g: noise(length, seed, a, b) * g
    inhale = (formant(0.42, 70 + k, 900, 1900, 1.0) + formant(0.42, 80 + k, 2600, 4200, 0.35)) * bump(0.42, 0.6, 1.6)
    exhale = (formant(0.55, 90 + k, 450, 1100, 1.0) + formant(0.55, 95 + k, 1500, 2600, 0.4)) * bump(0.55, 0.25, 1.6)
    return mix((level(inhale, -29), 1.0, 0), (level(exhale, -26), 1.0, 0.5))


SOUNDS = {
    "clic": (_click, 2, -24), "onglet": (_tab, 2, -23), "bracelet_ouvre": (lambda _k: _hologram(True), 1, -20),
    "bracelet_ferme": (lambda _k: _hologram(False), 1, -22), "refus": (_refused, 1, -20), "message": (_notice, 1, -22),
    "fabrique_fini": (_crafted, 1, -18), "indice": (_clue, 1, -17), "reveil": (_awakening, 1, -13),
    "mort": (_death, 1, -12), "blesse": (_hurt, 2, -14), "coeur": (_heartbeat, 1, -16), "souffle": (_breath, 3, -25),
}
