"""Les animaux (docs/FAUNE.md) : voix fabriquées comme une vraie, un souffle rauque passé dans une gorge."""
import numpy as np

from atelier.dsp import RATE, band, fade, level, mix, seconds
from atelier.synth import bump, clock, drift, noise, thump


def _line(duration, *points):
    """Une valeur qui passe par des points (instant de 0 à 1, valeur), sans angle."""
    at, value = zip(*points)
    raw = np.interp(np.linspace(0, 1, seconds(duration)), at, value)
    width = max(3, seconds(duration * 0.06))
    kernel = np.hanning(width) / np.hanning(width).sum()
    return np.convolve(np.pad(raw, (width // 2, width - 1 - width // 2), "edge"), kernel, "valid").astype(np.float32)


def _throat(freq, seed, rough=0.0, tone=24):
    """Les cordes vocales : une hauteur (Hz) à chaque instant, d'autant plus rauque qu'elle tremble."""
    shake = 1 + rough * band(np.random.default_rng(seed).normal(0, 1, len(freq)).astype(np.float32), 0, 70) * 9
    phase = 2 * np.pi * np.cumsum(freq * shake) / RATE
    return sum(np.sin(n * phase) / n for n in range(1, tone)).astype(np.float32)


def _mouth(voice, *formants):
    """La gueule : ce qui résonne, (fréquence, volume)."""
    return sum(gain * level(band(voice, freq * 0.82, freq * 1.22), -20) for freq, gain in formants)


def _growl(k, low=1.0):
    length = (1.5, 1.8)[k]
    freq = _line(length, (0, 62), (0.3, 78), (0.7, 70), (1, 56)) * low
    pulse = _throat(freq, 200 + k, 0.09)
    breath = noise(length, 210 + k, 250, 2600) * (0.4 + 0.6 * (np.sin(2 * np.pi * np.cumsum(freq) / RATE) > 0.2))
    shape = bump(length, 0.3, 0.9) * drift(length, 220 + k, 0.16, 0.65, 1.0)
    return mix((level(_mouth(pulse, (230 * low, 1.0), (620 * low, 0.7), (1500 * low, 0.22)) * shape, -16), 1.0, 0),
               (level(breath * shape, -26), 1.0, 0))


def _far(sound, duration=1.6, seed=230):
    """La vallée répond."""
    tail = noise(duration, seed, 200, 1800) * np.exp(-clock(duration) * 3.4)
    size = len(sound) + len(tail)
    wet = np.fft.irfft(np.fft.rfft(sound, size) * np.fft.rfft(tail, size), size).astype(np.float32)
    return mix((sound, 1.0, 0), (level(wet, -26), 1.0, 0))


def _howl(k, low=1.0):
    length = (3.6, 4.0, 3.2)[k]
    top = (480, 430, 540)[k] * low
    freq = _line(length, (0, top * 0.55), (0.14, top * 0.96), (0.3, top), (0.62, top * 0.97), (0.85, top * 0.84), (1, top * 0.6))
    freq = freq * (1 + 0.008 * np.sin(2 * np.pi * 5.2 * clock(length)) * np.linspace(0, 1, seconds(length)))
    voice = _throat(freq, 240 + k, 0.004, 7)
    shape = bump(length, 0.25, 0.8)
    sung = mix((level(band(voice, 120, 1100) * shape, -17), 1.0, 0), (level(noise(length, 250 + k, 500, 2400) * shape, -40), 1.0, 0))
    return fade(_far(sung), 0.02, 0.4)


def _bark(k, low=1.0):
    length = 0.24
    freq = _line(length, (0, 330), (0.25, 520), (1, 260)) * low * (1.0, 0.92, 1.08)[k]
    voice = _throat(freq, 260 + k, 0.03)
    shape = bump(length, 0.18, 1.0)
    return mix((level(_mouth(voice, (700 * low, 1.0), (1350 * low, 0.8), (2600 * low, 0.3)) * shape, -12), 1.0, 0),
               (level(noise(length, 270 + k, 600, 5000) * shape, -24), 1.0, 0))


def _bite(k):
    """Il jappe en se jetant, et ses mâchoires claquent."""
    snap = noise(0.05, 280 + k, 900, 5000) * np.exp(-clock(0.05) * 90)
    return mix((level(_bark(k, 0.72), -13), 1.0, 0), (level(snap, -17), 1.0, 0.2))


def _yelp(k):
    length = (0.34, 0.42)[k]
    freq = _line(length, (0, 620), (0.2, 1150), (0.6, 900), (1, 560))
    return level(_mouth(_throat(freq, 290 + k, 0.012, 8), (950, 1.0), (1900, 0.35)) * bump(length, 0.2, 0.9), -14)


def _grunt(seed, length, base):
    freq = _line(length, (0, base), (0.4, base * 1.35), (1, base * 0.8))
    shape = bump(length, 0.3, 0.8)
    return mix((level(_mouth(_throat(freq, seed, 0.12), (310, 1.0), (820, 0.5), (1700, 0.2)) * shape, -15), 1.0, 0),
               (level(noise(length, seed + 1, 300, 2200) * shape, -23), 1.0, 0))


def _boar(k):
    """Trois grognements courts, le groin au ras du sol."""
    return mix(*[(_grunt(300 + 10 * k + i, 0.2 + 0.05 * i, (72, 64)[k] - 4 * i), 1.0, at) for i, at in enumerate((0, 0.32, 0.72))])


def _squeal(k):
    length = 0.7
    freq = _line(length, (0, 420), (0.2, 900), (0.7, 820), (1, 430)) * (1.0, 0.9)[k]
    return level(_mouth(_throat(freq, 330 + k, 0.035, 14), (1100, 1.0), (2400, 0.6), (600, 0.4)) * bump(length, 0.15, 0.8), -13)


def _caw(k):
    one = lambda seed, length, top: level(_mouth(_throat(_line(length, (0, top), (0.3, top * 1.12), (1, top * 0.82)), seed, 0.06, 20),
                                                (1250, 1.0), (1900, 0.8), (3100, 0.25)) * bump(length, 0.2, 0.7), -15)
    calls = ((0, 0.36), (0, 0.45, 0.95), (0,))[k]
    return _far(mix(*[(one(340 + 10 * k + i, 0.3, (430, 400, 455)[k]), 1.0 - 0.15 * i, at) for i, at in enumerate(calls)]), 0.8, 350)


def _eagle(k):
    """Un sifflement perçant qui retombe."""
    length = (1.3, 1.0)[k]
    freq = _line(length, (0, 2300), (0.12, 3200), (0.5, 2900), (1, 2050))
    voice = np.sin(2 * np.pi * np.cumsum(freq * (1 + 0.012 * np.sin(2 * np.pi * 27 * clock(length)))) / RATE)
    return _far(level((voice * bump(length, 0.15, 0.8)).astype(np.float32), -17), 1.4, 351)


def _wing(k):
    length = (0.16, 0.19, 0.17)[k]
    return level(noise(length, 360 + k, 180, 1900) * bump(length, 0.35, 1.4), -18)


def _takes_off(k):
    """Il s'arrache du sol : une volée de battements serrés."""
    return mix(*[(_wing((k + i) % 3), 1.0 - 0.13 * i, 0.12 * i) for i in range(6)])


def _flesh(k):
    """Un coup porte : sourd, dans la fourrure."""
    fur = noise(0.12, 370 + k, 200, 1700) * np.exp(-clock(0.12) * 40)
    return mix((thump((118, 104, 128)[k], 0.2, 24), 0.7, 0), (level(fur, -15), 1.0, 0))


def _cuts(k):
    """Une entaille : la lame glisse deux fois dans la peau, qui se décolle."""
    slide = lambda i: noise(0.17, 390 + 5 * k + i, 1400, 6500) * bump(0.17, 0.55, 1.3)
    peel = noise(0.3, 392 + 5 * k, 250, 1500) * bump(0.3, 0.4, 1.0) * drift(0.3, 393 + 5 * k, 0.03, 0.2, 1.0)
    return mix((level(slide(0), -23), 1.0, 0), (level(slide(1), -21), 1.0, 0.24 + 0.02 * k), (level(peel, -21), 1.0, 0.36))


def _falls(k):
    grass = noise(0.4, 380 + k, 500, 4000) * bump(0.4, 0.1, 1.4)
    return mix((thump((66, 58)[k], 0.4, 12), 0.8, 0), (level(grass, -24), 1.0, 0.02))


SOUNDS = {
    "loup_grogne": (_growl, 2, -18), "loup_hurle": (_howl, 3, -14), "loup_mord": (_bite, 3, -13), "loup_gemit": (_yelp, 2, -16),
    "gaia_grogne": (lambda k: _growl(k, 0.7), 2, -15), "gaia_hurle": (lambda k: _howl(k, 0.66), 3, -12),
    "chien_aboie": (_bark, 3, -13),
    "sanglier_grogne": (_boar, 2, -16), "sanglier_crie": (_squeal, 2, -14),
    "corbeau_crie": (_caw, 3, -17), "aigle_crie": (_eagle, 2, -18),
    "aile_bat": (_wing, 3, -26), "oiseau_envol": (_takes_off, 2, -20),
    "bete_touchee": (_flesh, 3, -13), "bete_tombe": (_falls, 2, -17), "depece": (_cuts, 3, -20),
}
