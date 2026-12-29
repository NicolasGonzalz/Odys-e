"""Boire, manger, remplir la gourde, cuire : les sons de la survie."""
import numpy as np

from atelier.dsp import band, cut, fade, level, mix, pitch, source
from atelier.synth import bump, noise, sweep


def _gulp(at, seed, base):
    """Une gorgée : une bulle grave qui remonte, et un peu d'eau autour."""
    bubble = sweep(base, base * 1.9, 0.11, 1.6) * bump(0.11, 0.35)
    wet = noise(0.09, seed, 500, 2200) * bump(0.09, 0.3)
    return (level(bubble, -18), 1.0, at), (level(wet, -30), 1.0, at + 0.02)


def _drink(k):
    pace = (0.27, 0.31)[k]
    return mix(*(layer for i in range(3) for layer in _gulp(0.05 + i * pace, 130 + 7 * k + i, 170 + 14 * i - 12 * k)))


def _bite(at, seed, high):
    """Une bouchée : quelques craquements serrés, puis plus mous."""
    grains = noise(0.13, seed, 300, high) * bump(0.13, 0.15, 1.5)
    ticks = (np.random.default_rng(seed).random(len(grains)) > 0.985).astype(np.float32)
    crackle = band(np.convolve(ticks, np.exp(-np.arange(200) / 35.0), "same").astype(np.float32), 400, high) * bump(0.13, 0.2)
    return (level(grains, -25), 1.0, at), (level(crackle, -23), 1.0, at)


def _eat(k):
    return mix(*(layer for i in range(3) for layer in _bite(0.02 + i * (0.24, 0.27)[k], 150 + 9 * k + i, 3200 - 600 * i)))


def _fill(_k):
    """La gourde plongée dans l'eau : une éclaboussure, puis des bulles de plus en plus aiguës à mesure qu'elle se remplit."""
    bubbles = [(level(sweep(f, f * 1.6, 0.08) * bump(0.08, 0.3), -23 - i * 0.6), 1.0, 0.22 + i * 0.085)
               for i, f in enumerate(np.linspace(210, 520, 11))]
    return mix((level(cut(source("eau/splash_03"), 0.6, 0.3), -19), 1.0, 0),
               (level(band(cut(source("eau/loop_water_02"), 1.2, 0.4), 250, 3500), -27), 1.0, 0.1), *bubbles)


def _sizzle(k):
    """La viande grésille : un souffle aigu piqué de petites explosions de graisse."""
    length = 1.25
    hiss = noise(length, 170 + k, 2200, 7500) * bump(length, 0.25, 1.2)
    pops = (np.random.default_rng(180 + k).random(len(hiss)) > 0.9992).astype(np.float32)
    pops = np.convolve(pops, np.exp(-np.arange(300) / 40.0), "same").astype(np.float32) * bump(length, 0.4, 1.0)
    return fade(mix((level(hiss, -31), 1.0, 0), (level(band(pops, 900, 6000), -25), 1.0, 0)), 0.05, 0.3)


def _boil(k):
    """L'eau frémit : des bulles rondes, au hasard."""
    rng = np.random.default_rng(190 + k)
    bubbles = [(level(sweep(f, f * 1.5, 0.07) * bump(0.07, 0.3), -26), 1.0, at)
               for f, at in zip(rng.uniform(240, 620, 12), np.sort(rng.uniform(0.0, 0.95, 12)))]
    water = pitch(band(cut(source("eau/loop_water_02"), 1.2, 0.4), 200, 2500), 0.95)
    return fade(mix((level(water, -31), 1.0, 0), *bubbles), 0.05, 0.25)


SOUNDS = {
    "boit": (_drink, 2, -17), "mange": (_eat, 2, -18), "remplit": (_fill, 1, -16),
    "gresille": (_sizzle, 3, -23), "bout": (_boil, 3, -23),
}
