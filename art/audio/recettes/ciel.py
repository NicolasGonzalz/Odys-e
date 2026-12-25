"""Le ciel et l'air : pluie, tonnerre, nuit, masque à gaz, froid, toux."""
import numpy as np

from atelier.dsp import band, cut, fade, level, loop, mix, seconds, source
from atelier.synth import bump, clock, drift, noise, sweep, thump

LENGTH = 16.0
OVERLAP = 1.5


def _drops(duration, seed, rate, low, high):
    """Des gouttes au hasard : de très petits chocs, chacun à sa force."""
    rng = np.random.default_rng(seed)
    count = seconds(duration)
    hits = (rng.random(count) < rate / 44100).astype(np.float32) * rng.uniform(0.2, 1.0, count).astype(np.float32)
    return band(np.convolve(hits, np.exp(-np.arange(260) / 45.0), "same").astype(np.float32), low, high)


def _rain(_k):
    """Dehors : un souffle large et des milliers de gouttes."""
    total = LENGTH + OVERLAP
    bed = noise(total, 201, 500, 7000) * drift(total, 202, 2.5, 0.75, 1.0)
    return loop(mix((level(bed, -26), 1.0, 0), (level(_drops(total, 203, 420, 900, 9000), -25), 1.0, 0)), OVERLAP)


def _rain_on_roof(_k):
    """Dedans : la pluie étouffée, et le toit qui tambourine."""
    total = LENGTH + OVERLAP
    return loop(mix((level(noise(total, 211, 90, 900), -28), 1.0, 0), (level(_drops(total, 212, 150, 180, 1700), -24), 1.0, 0)), OVERLAP)


def _thunder(k):
    """Un craquement, puis un grondement qui roule et s'éloigne."""
    length = (5.5, 6.5, 6.0)[k]
    t = clock(length)
    rolls = sum(np.exp(-((t - at) / wide) ** 2) * gain for at, wide, gain in (
        ((0.35, 0.3, 1.0), (1.3, 0.5, 0.65), (2.8, 0.8, 0.45)), ((0.5, 0.35, 0.9), (1.9, 0.6, 0.8), (3.6, 0.9, 0.35)),
        ((0.3, 0.25, 1.0), (0.95, 0.3, 0.8), (2.3, 0.9, 0.5)))[k])
    rumble = noise(length, 220 + k, 28, 170) * rolls
    crack = noise(0.5, 230 + k, 300, 3800) * np.exp(-clock(0.5) * 11)
    return fade(mix((level(rumble.astype(np.float32), -12), 1.0, 0.05), (level(crack, -20), 1.0, 0.0)), 0.004, 1.2)


def _night(_k):
    return loop(band(source("nature/crickets-oneloop"), 1500, 8000), 1.0)


def _mask_breath(k):
    """Une respiration dans le masque : on inspire à travers le filtre, la soupape claque, on expire."""
    inhale = noise(1.05, 240 + k, 450, 2300) * bump(1.05, 0.55, 1.4)
    hollow = noise(1.15, 250 + k, 160, 900) * bump(1.15, 0.25, 1.3)
    valve = noise(0.03, 260 + k, 900, 4000) * np.exp(-clock(0.03) * 160)
    return fade(mix((level(inhale, -27), 1.0, 0), (level(valve, -31), 1.0, 1.12), (level(hollow, -25), 1.0, 1.2)), 0.02, 0.1)


def _mask_on(_k):
    """Le caoutchouc couine, la sangle claque."""
    squeak = sweep(420, 760, 0.16, 0.6) * bump(0.16, 0.5) + 0.6 * noise(0.16, 271, 500, 2600) * bump(0.16, 0.4)
    snap = noise(0.06, 272, 700, 5000) * np.exp(-clock(0.06) * 80)
    return mix((level(noise(0.3, 273, 200, 1500) * bump(0.3, 0.5), -28), 1.0, 0), (level(squeak.astype(np.float32), -29), 1.0, 0.12),
               (level(snap, -20), 1.0, 0.36), (level(thump(150, 0.12, 30), -22), 1.0, 0.36))


def _cough(k):
    """Une toux : deux ou trois quintes courtes et sourdes."""
    def burst(at, seed, base):
        length = 0.19
        throat = sum(np.sin(2 * np.pi * base * n * clock(length)) / n for n in range(1, 7)) * np.exp(-clock(length) * 20)
        air = noise(length, seed, 350, 2600) * bump(length, 0.12, 1.4)
        return (level(throat.astype(np.float32), -23), 1.0, at), (level(air, -20), 1.0, at)
    beats = ((0.0, 0.30), (0.0, 0.26, 0.50))[k]
    return mix(*(layer for i, at in enumerate(beats) for layer in burst(at, 280 + 10 * k + i, 128 - 9 * i)))


def _shiver(k):
    """On claque des dents, le souffle tremble."""
    rng = np.random.default_rng(300 + k)
    ticks = [(level(noise(0.012, 310 + i, 1400, 5200) * np.exp(-clock(0.012) * 260), -29), float(rng.uniform(0.5, 1.0)), 0.10 + i * 0.075 + float(rng.uniform(0, 0.02)))
             for i in range(9 + 2 * k)]
    breath = noise(1.0, 320 + k, 500, 2200) * bump(1.0, 0.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * clock(1.0)))
    return fade(mix((level(breath.astype(np.float32), -30), 1.0, 0), *ticks), 0.02, 0.1)


def _gas_alarm(_k):
    """Le bracelet prévient : deux notes brèves qui descendent."""
    def beep(freq):
        return (np.sin(2 * np.pi * freq * clock(0.11)) * bump(0.11, 0.15, 0.6)).astype(np.float32)
    return mix((level(beep(880), -22), 1.0, 0), (level(beep(660), -22), 1.0, 0.15))


SOUNDS = {
    "pluie": (_rain, 1, -21), "pluie_toit": (_rain_on_roof, 1, -23), "nuit": (_night, 1, -27),
    "tonnerre": (_thunder, 3, -11), "respire_masque": (_mask_breath, 3, -25), "masque_met": (_mask_on, 1, -19),
    "toux": (_cough, 2, -18), "frisson": (_shiver, 2, -24), "alerte_gaz": (_gas_alarm, 1, -21),
}
LOOPS = {"pluie", "pluie_toit", "nuit"}
