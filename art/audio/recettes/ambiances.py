"""Ambiances en boucle : elles tournent sans fin, fondues l'une dans l'autre selon le lieu."""
import numpy as np

from atelier.dsp import band, even, loop, level, mix, seconds, source
from atelier.synth import clock, drift, noise

LENGTH = 28.0
OVERLAP = 1.5


def _wind(_k):
    """Vent léger dans la plaine : un souffle grave qui respire, un filet plus aigu dans les rafales."""
    total = LENGTH + OVERLAP
    gusts = drift(total, 11, 3.2, 0.25, 1.0)
    return loop(noise(total, 1, 70, 380) * gusts + 0.35 * noise(total, 2, 500, 1400) * gusts ** 2.2, OVERLAP)


def _cold_wind(_k):
    """Vent d'altitude : il siffle."""
    total = LENGTH + OVERLAP
    gusts = drift(total, 12, 2.4, 0.2, 1.0)
    whistle = noise(total, 4, 620, 760) * drift(total, 13, 2.0) ** 2 + noise(total, 5, 980, 1130) * drift(total, 14, 1.7) ** 3
    return loop(noise(total, 3, 90, 700) * gusts + 0.8 * whistle * gusts, OVERLAP)


def _birds(_k):
    return loop(band(source("nature/birds-isaiah658"), 1200, 9000), 1.0)


def _forest(_k):
    return loop(even(band(source("nature/Forest_Ambience"), 180, 7000)), 2.0)


def _river(_k):
    flow = band(source("nature/VistulaShort")[seconds(4):seconds(4 + LENGTH + OVERLAP)], 120, 5000)
    ripple = np.tile(loop(source("eau/loop_water_02"), 0.6), 6)[:len(flow)]
    return loop(even(mix((level(flow, -22), 1.0, 0), (level(band(ripple, 300, 6000), -26), 1.0, 0))), OVERLAP)


def _cave(_k):
    drops = loop(band(source("nature/atmo"), 150, 6000), 1.0)
    air = noise(len(drops) / 44100 + 0.01, 6, 50, 170)[:len(drops)]
    return mix((level(drops, -20), 1.0, 0), (level(loop(np.tile(air, 2)[:len(drops) + seconds(1)], 1.0), -32), 1.0, 0))


def _bunker(_k):
    """Un vieux transformateur et la ventilation : hauteurs entières, donc la boucle est exacte."""
    t = clock(12.0)
    hum = sum(g * np.sin(2 * np.pi * f * t) for f, g in ((50, 0.6), (100, 1.0), (150, 0.25), (200, 0.3), (300, 0.08)))
    hum = hum * (0.85 + 0.15 * np.sin(2 * np.pi * t / 6.0))
    vent = loop(noise(13.0, 8, 120, 520), 1.0)[:len(t)]
    return (level(hum.astype(np.float32), -26) + level(vent, -27)).astype(np.float32)


def _marsh(_k):
    return loop(band(source("nature/crickets-oneloop"), 700, 7000), 1.0)


SOUNDS = {
    "vent": (_wind, 1, -20), "vent_froid": (_cold_wind, 1, -19), "oiseaux": (_birds, 1, -22), "foret": (_forest, 1, -22),
    "riviere": (_river, 1, -20), "grotte": (_cave, 1, -24), "bunker": (_bunker, 1, -23), "marais": (_marsh, 1, -25),
}
