"""Sons fabriqués de toutes pièces : souffles, bourdonnements, notes de l'hologramme."""
import numpy as np

from .dsp import RATE, band, seconds


def clock(duration):
    return np.arange(seconds(duration), dtype=np.float32) / RATE


def noise(duration, seed, low=0.0, high=RATE / 2):
    sound = np.random.default_rng(seed).normal(0, 0.3, seconds(duration)).astype(np.float32)
    return band(sound, low, high)


def drift(duration, seed, period, low=0.0, high=1.0):
    """Une valeur qui se promène doucement entre `low` et `high`, et revient à son départ."""
    count = max(3, round(duration / period))
    points = np.random.default_rng(seed).uniform(low, high, count)
    points = np.append(points, points[0])
    at = clock(duration) / duration * count
    index = np.minimum(at.astype(int), count - 1)
    t = at - index
    t = t * t * (3 - 2 * t)
    return (points[index] * (1 - t) + points[index + 1] * t).astype(np.float32)


def sweep(start, end, duration, bend=1.0):
    """Une sinusoïde qui glisse de `start` à `end` Hz."""
    freq = start * (end / start) ** (np.linspace(0, 1, seconds(duration)) ** bend)
    return np.sin(2 * np.pi * np.cumsum(freq) / RATE).astype(np.float32)


def chime(freq, duration, decay=6.0, partials=((1, 1.0), (2, 0.28), (3.01, 0.12), (4.2, 0.05))):
    """Une note claire et ronde : l'hologramme du bracelet."""
    t = clock(duration)
    sound = sum(gain * np.sin(2 * np.pi * freq * ratio * t) * np.exp(-t * decay * ratio ** 0.6)
                for ratio, gain in partials)
    return (sound * np.minimum(1.0, t / 0.004)).astype(np.float32)


def bump(duration, peak=0.4, sharp=2.0):
    """Une enveloppe qui monte puis redescend, au plus haut à `peak` (0 à 1)."""
    x = np.linspace(0, 1, seconds(duration), dtype=np.float32)
    rise = np.clip(x / peak, 0, 1)
    fall = np.clip((1 - x) / (1 - peak), 0, 1)
    return np.sin(np.minimum(rise, fall) * np.pi / 2) ** sharp


def thump(freq, duration, decay=14.0):
    """Un choc sourd, dont la hauteur retombe : le poids sous un impact."""
    t = clock(duration)
    phase = 2 * np.pi * freq * (t + 0.03 * (1 - np.exp(-t * 30)))
    return (np.sin(phase) * np.exp(-t * decay) * np.minimum(1.0, t / 0.003)).astype(np.float32)
