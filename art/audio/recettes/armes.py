"""Recharger et tirer : barillet, cartouches, pompe, corde de l'arbalète et de l'arc."""
import numpy as np

from atelier.dsp import band, cut, fade, level, mix, pitch, source
from atelier.synth import bump, chime, noise, sweep, thump


def _click(name, factor=1.0, low=500, high=8000, length=0.14):
    """Un petit choc de métal, court et sec."""
    return band(cut(pitch(source(f"metal/{name}"), factor), length, 0.08), low, high)


def _drum_open(_k):
    return mix((level(_click("lock_open_01", 1.25), -18), 1.0, 0), (level(_click("metal_hit_04", 1.6), -27), 1.0, 0.07))


def _drum_shut(_k):
    return mix((level(_click("lock_open_01", 1.05), -15), 1.0, 0), (level(_click("hammer_02", 1.5), -21), 1.0, 0.02),
               (thump(150, 0.08, 45), 0.12, 0.02))


def _casings(k):
    """Les douilles tintent en tombant, chacune sa note, deux rebonds."""
    rng = np.random.default_rng(300 + k)
    layers = []
    for _ in range(6):
        note, at = rng.uniform(2700, 4300), rng.uniform(0.0, 0.16)
        for hop, gain in ((0.0, 1.0), (rng.uniform(0.09, 0.14), 0.45), (rng.uniform(0.2, 0.26), 0.2)):
            layers.append((level(chime(note, 0.16, 26.0), -27), gain, at + hop))
    return mix(*layers)


def _rounds(k):
    """Des balles qu'on glisse dans leurs chambres : trois petits frottements suivis d'un choc."""
    layers = []
    for i in range(3):
        at = i * (0.085, 0.095)[k]
        layers.append((level(noise(0.05, 310 + k * 5 + i, 1800, 7000) * bump(0.05, 0.6), -33), 1.0, at))
        layers.append((level(_click("metal_hit_05", 1.7 + 0.08 * i, 900, 9000, 0.09), -25), 1.0, at + 0.045))
    return mix(*layers)


def _shell(k):
    """Une cartouche poussée dans le magasin : plastique, ressort, cran."""
    return mix((level(noise(0.09, 330 + k, 700, 4000) * bump(0.09, 0.7), -29), 1.0, 0),
               (level(_click(("tools_05", "tools_08", "tools_12")[k], 1.2, 300, 6000, 0.12), -20), 1.0, 0.075))


def _pump(k):
    """Clac-clac : la pompe recule, puis revient."""
    back = mix((level(_click("lock_open_01", 0.85, 200, 6000, 0.16), -14), 1.0, 0), (thump(120, 0.08, 40), 0.15, 0))
    home = mix((level(_click("lock_open_01", 0.72, 200, 6500, 0.16), -12), 1.0, 0), (level(_click("hammer_03", 1.2), -21), 1.0, 0))
    slide = noise(0.2, 340 + k, 600, 3500) * bump(0.2, 0.5)
    return mix((back, 1.0, 0), (level(slide, -33), 1.0, 0.04), (home, 1.0, (0.21, 0.23)[k]))


def _string_pull(k):
    """La corde se tend : le bois et la lame de ressort grincent, de plus en plus aigus."""
    squeak = pitch(source(f"bois/wood_squeak_0{k + 1}"), 0.8)
    strain = noise(0.6, 350 + k, 200, 1400) * np.linspace(0.2, 1.0, len(noise(0.6, 350 + k))) ** 1.5
    return fade(mix((level(band(cut(squeak, 0.6, 0.1), 150, 3500), -22), 1.0, 0), (level(strain.astype(np.float32), -33), 1.0, 0)), 0.03, 0.06)


def _latch(_k):
    """La noix retient la corde."""
    return mix((level(_click("lock_open_01", 0.9, 300, 6000), -14), 1.0, 0), (level(source("bois/wood_hit_05"), -26), 1.0, 0.004))


def _arrow_set(k):
    """Une flèche posée : bois sur bois, léger."""
    return mix((level(noise(0.08, 360 + k, 900, 4500) * bump(0.08, 0.6), -34), 1.0, 0),
               (level(band(cut(pitch(source(f"bois/wood_hit_0{k + 4}"), 1.5), 0.12, 0.08), 300, 5000), -24), 1.0, 0.06))


def _string_loose(k):
    """La corde claque et vibre, la flèche siffle."""
    twang = sweep(210 - 25 * k, 120, 0.28, 0.5) * np.exp(-np.linspace(0, 9, len(sweep(210, 120, 0.28)))).astype(np.float32)
    return mix((level(band(cut(source("bois/wood_hit_07"), 0.12, 0.08), 200, 5000), -15), 1.0, 0), (level(twang, -19), 1.0, 0.002),
               (level(noise(0.3, 370 + k, 1200, 6500) * bump(0.3, 0.15), -27), 1.0, 0.02))


SOUNDS = {
    "barillet_ouvre": (_drum_open, 1, -20), "barillet_ferme": (_drum_shut, 1, -17), "douilles": (_casings, 2, -23),
    "balles_glissent": (_rounds, 2, -22), "cartouche_poussee": (_shell, 3, -20), "pompe": (_pump, 2, -15),
    "corde_tendue": (_string_pull, 2, -20), "corde_cran": (_latch, 1, -16), "fleche_posee": (_arrow_set, 2, -22),
    "corde_lachee": (_string_loose, 2, -13),
}
