"""Les boss des zones 2 à 4 (docs/BOSS.md) : la Mère des marais (bois, chair, spores), le Décontamineur (souffle dans un masque,
pompe), le fourgon U-12 (moteur, sirène, canon à eau) et le Foreur (foreuse, vérins, glace)."""
import numpy as np

from atelier.dsp import RATE, band, cut, fade, level, loop, mix, pitch, seconds, source
from atelier.synth import bump, clock, drift, noise, sweep, thump
from recettes.betes import _far, _line, _mouth, _throat


# --- La Mère des marais ------------------------------------------------------------------------------
def _voice(length, points, seed, rough, formants):
    """Une gorge de douze mètres : deux voix désaccordées, et l'air qui racle."""
    freq = _line(length, *points)
    throat = _throat(freq, seed, rough, 30) + 0.7 * _throat(freq * 1.52, seed + 1, rough * 1.4, 18)
    shape = bump(length, 0.22, 0.8) * drift(length, seed + 2, 0.14, 0.7, 1.0)
    return mix((level(_mouth(throat, *formants) * shape, -13), 1.0, 0), (level(noise(length, seed + 3, 300, 3200) * shape, -27), 1.0, 0),
               (level(band(np.sin(2 * np.pi * np.cumsum(freq * 0.5) / RATE).astype(np.float32) * shape, 20, 120), -17), 1.0, 0))


def _mother_roar(_k):
    return fade(_far(_voice(3.0, ((0, 48), (0.2, 92), (0.6, 84), (1, 40)), 300, 0.12, ((210, 1.0), (540, 0.8), (1250, 0.35))), 2.0, 305), 0.02, 0.5)


def _mother_scream(_k):
    """Le cri qui fait onduler la terre : plus haut, déchiré."""
    return fade(_far(_voice(2.6, ((0, 120), (0.12, 260), (0.5, 300), (0.8, 220), (1, 90)), 310, 0.2, ((620, 1.0), (1400, 0.8), (2700, 0.5))), 2.2, 315), 0.01, 0.5)


def _mother_groan(k):
    return _voice((1.0, 1.2)[k], ((0, 70), (0.3, 105), (1, 52)), 320 + 5 * k, 0.1, ((260, 1.0), (700, 0.6), (1600, 0.2)))


def _creak(k):
    """Le bois vivant qui se tord."""
    squeak = pitch(source("bois/wood_squeak_" + ("01", "02")[k]), 0.5)
    return mix((level(band(squeak, 60, 3000), -16), 1.0, 0), (level(pitch(source("bois/wood_cracking_0" + str(k + 1)), 0.6), -19), 1.0, 0.15))


def _swoosh(_k):
    """Un tronc qui fend l'air."""
    return mix((level(noise(0.8, 330, 90, 900) * bump(0.8, 0.55, 2.2), -14), 1.0, 0), (level(noise(0.7, 331, 700, 4500) * bump(0.7, 0.6, 3.0), -25), 1.0, 0.05))


def _mother_slam(_k):
    trunk = pitch(source("bois/wood_falling_03"), 0.6)
    return mix((thump(38, 1.0, 5), 1.0, 0), (level(band(trunk, 40, 3000), -12), 1.0, 0), (level(pitch(source("pierre/stones_02"), 0.6), -18), 1.0, 0.05),
               (level(noise(1.2, 332, 40, 500) * np.exp(-clock(1.2) * 3), -14), 1.0, 0))


def _roots_run(_k):
    """Trois racines filent sous la terre : elle se fend de proche en proche."""
    layers = [(level(pitch(source("bois/wood_breaking_0" + str(1 + n % 2)), 0.65 + 0.05 * (n % 3)), -18 - n * 0.7), 1.0, 0.12 * n) for n in range(9)]
    return mix(*layers, (level(noise(1.5, 333, 35, 260) * bump(1.5, 0.3, 1.0), -14), 1.0, 0))


def _swell(_k):
    """Les poches se tendent : du cuir mouillé qu'on étire."""
    stretch = band(np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(14, 46, seconds(1.8))) / RATE)).astype(np.float32), 120, 1500) * np.linspace(0.2, 1, seconds(1.8))
    return mix((level(stretch, -22), 1.0, 0), (level(sweep(60, 190, 1.8) * np.linspace(0, 1, seconds(1.8)), -20), 1.0, 0))


def _pods_burst(_k):
    wet = [(level(pitch(source("eau/splash_" + name), rate), -15), 1.0, at) for name, rate, at in (("02", 0.7, 0.0), ("06", 0.85, 0.05), ("13", 0.75, 0.12), ("14", 1.0, 0.2))]
    return mix((thump(70, 0.5, 9), 0.9, 0), *wet, (level(noise(2.2, 334, 500, 6000) * bump(2.2, 0.05, 1.0) ** 1.5, -20), 1.0, 0.02))


def _spore_breath(_k):
    """Son souffle, en boucle : un râle chargé de grains."""
    total = 3.5
    gritty = noise(total, 335, 250, 2600) * drift(total, 336, 0.12, 0.5, 1.0)
    return loop(mix((level(gritty, -18), 1.0, 0), (level(_throat(np.full(seconds(total), 58, np.float32), 337, 0.15) * 0.5, -24), 1.0, 0)), 0.5)


def _heart(_k):
    beat = lambda f: thump(f, 0.32, 13)
    return mix((beat(52), 1.0, 0), (beat(44), 0.8, 0.27), (level(noise(0.3, 338, 80, 400) * bump(0.3, 0.2, 2), -26), 1.0, 0))


def _ribs(_k):
    """La cage s'écarte : des os qui craquent un à un."""
    return mix(*[(level(pitch(source("bois/wood_breaking_0" + str(1 + n % 2)), 0.9 + 0.07 * n), -17), 1.0, 0.07 * n) for n in range(6)], (level(pitch(source("bois/wood_squeak_01"), 0.4), -20), 1.0, 0))


def _mother_falls(_k):
    return mix((thump(33, 1.6, 3), 1.0, 0), (level(pitch(source("bois/wood_falling_03"), 0.45), -9), 1.0, 0), (level(pitch(source("bois/wood_breaking_01"), 0.5), -13), 1.0, 0.1), (level(source("eau/splash_12"), -19), 1.0, 0.3))


# --- Le Décontamineur --------------------------------------------------------------------------------
def _mask(sound):
    """À travers les cartouches d'un masque : étroit, nasillard."""
    return band(sound, 320, 1900)


def _mask_breath(k):
    length = 2.2
    inhale = noise(length, 340 + k, 400, 3000) * np.interp(np.linspace(0, 1, seconds(length)), (0, 0.18, 0.4, 0.5, 0.7, 1), (0, 0.8, 0, 0, 1, 0)).astype(np.float32)
    rattle = 1 + 0.5 * np.sin(2 * np.pi * 26 * clock(length))
    return mix((level(_mask(inhale * rattle), -20), 1.0, 0), (level(source("interface/click_002"), -30), 1.0, 0.95))


def _cough(k):
    one = lambda seed, at: (level(_mask(_throat(_line(0.32, (0, 150), (0.2, 190), (1, 90)), seed, 0.3) + noise(0.32, seed, 400, 3500)) * bump(0.32, 0.12, 2.0), -14), 1.0, at)
    return mix(one(350 + k, 0), one(353 + k, 0.38), one(356 + k, 0.72))


def _grunt(k):
    length = (0.6, 1.5)[k]
    return level(_mask(_voice(length, ((0, 90), (0.3, 130), (1, 66)), 360 + 5 * k, 0.16, ((420, 1.0), (900, 0.8), (1700, 0.4)))), -12)


def _wet_step(k):
    return mix((thump((58, 52, 62)[k], 0.4, 11), 0.8, 0), (level(pitch(source("eau/splash_" + ("03", "13", "14")[k]), 0.8), -22), 1.0, 0.02), (level(pitch(source("pas/Fantozzi-StoneL" + str(k + 1)), 0.65), -17), 1.0, 0))


def _pump(_k):
    """La pompe s'amorce : trois coups de piston, la pression monte."""
    return mix(*[(level(pitch(source("metal/metal_open_01"), 1.1 + 0.1 * n), -20), 1.0, 0.24 * n) for n in range(3)], (level(sweep(180, 540, 0.9) * np.linspace(0.1, 1, seconds(0.9)), -26), 1.0, 0))


def _spray(_k):
    total = 3.0
    return loop(mix((level(noise(total, 370, 900, 8000) * drift(total, 371, 0.09, 0.75, 1.0), -17), 1.0, 0), (level(noise(total, 372, 120, 500), -25), 1.0, 0)), 0.5)


def _slash(k):
    return mix((level(noise(0.35, 375 + k, 700, 6000) * bump(0.35, 0.4, 2.5), -17), 1.0, 0), (level(pitch(source("metal/metal_hit_0" + ("4", "5")[k]), 1.2), -27), 1.0, 0.12))


def _gas_burst(_k):
    return mix((level(pitch(source("metal/metal_slam_01"), 0.8), -14), 1.0, 0), (level(noise(2.4, 378, 300, 5000) * bump(2.4, 0.06, 1.2), -15), 1.0, 0.03), (thump(60, 0.5, 9), 0.7, 0))


def _body_falls(_k):
    return mix((thump(46, 0.8, 7), 1.0, 0), (level(pitch(source("metal/gong_02"), 0.8), -20), 1.0, 0.03), (level(pitch(source("metal/metal_falling_01"), 0.8), -19), 1.0, 0.1))


# --- Le fourgon U-12 ---------------------------------------------------------------------------------
def _pistons(freq, seed):
    """Un diesel : des explosions régulières dans un gros bloc, à `freq` tours (Hz) à chaque instant."""
    phase = np.cumsum(freq) / RATE
    knock = np.exp(-(phase * 4 % 1.0) * 7) * (1 + 0.35 * np.sin(2 * np.pi * phase))
    body = band(knock.astype(np.float32) - knock.mean(), 28, 700)
    return mix((level(body, -14), 1.0, 0), (level(noise(len(freq) / RATE, seed, 300, 2600)[:len(freq)] * knock[:len(freq)], -27), 1.0, 0))


def _engine(_k):
    """Le ralenti, en boucle : un nombre entier de tours, pour se raccorder."""
    return _pistons(np.full(seconds(3.0), 11.0), 380)[:seconds(3.0)]


def _rev(_k):
    freq = np.interp(np.linspace(0, 1, seconds(1.7)), (0, 0.2, 0.35, 0.55, 0.7, 1), (11, 30, 18, 38, 26, 46))
    return _pistons(freq, 381)


def _race(_k):
    """Lancé : le moteur hurle. En boucle."""
    return _pistons(np.full(seconds(2.0), 42.0), 382)[:seconds(2.0)]


def _skid(_k):
    t = clock(1.3)
    tyre = sum(g * np.sin(2 * np.pi * np.cumsum(f * (1 + 0.05 * np.sin(2 * np.pi * 5 * t + f))) / RATE) for f, g in ((610, 1.0), (838, 0.7), (1190, 0.35)))
    return mix((level((tyre * bump(1.3, 0.3, 0.8)).astype(np.float32), -17), 1.0, 0), (level(noise(1.3, 383, 300, 3000) * bump(1.3, 0.3, 0.9), -18), 1.0, 0))


def _siren(_k):
    """Deux hurlements de mégaphone, faussés : chacun repousse."""
    def wail(seed):
        length = 0.95
        freq = _line(length, (0, 380), (0.4, 980), (1, 520)) * (1 + 0.012 * np.sin(2 * np.pi * 31 * clock(length)))
        return level(band(np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(freq) / RATE)).astype(np.float32), 350, 3400) * bump(length, 0.2, 0.7), -10)
    return mix((wail(1), 1.0, 0), (wail(2), 1.0, 1.0), (level(noise(1.95, 384, 400, 3000), -34), 1.0, 0))


def _horn(_k):
    t = clock(1.4)
    reeds = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (220, 277, 331.5))
    return level(band((reeds * bump(1.4, 0.08, 0.35)).astype(np.float32), 180, 2400), -12)


def _water_cannon(_k):
    total = 3.0
    return loop(mix((level(noise(total, 386, 200, 5200) * drift(total, 387, 0.1, 0.8, 1.0), -14), 1.0, 0), (level(noise(total, 388, 50, 240), -18), 1.0, 0)), 0.5)


def _whip(_k):
    return mix((level(_swoosh(0), -18), 1.0, 0), (level(pitch(source("bois/wood_breaking_02"), 0.8), -14), 1.0, 0.3))


# --- Le Foreur ---------------------------------------------------------------------------------------
def _drill(_k):
    """La foreuse à vide, en boucle : engrenages et air comprimé."""
    t = clock(2.0)
    gears = sum(g * np.sign(np.sin(2 * np.pi * f * t)) for f, g in ((36, 1.0), (72, 0.5), (145, 0.35), (290, 0.2)))
    return mix((level(band(gears.astype(np.float32), 40, 1700), -18), 1.0, 0), (level(noise(2.0, 390, 700, 4000) * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t)), -30), 1.0, 0))


def _drill_up(_k):
    length = 1.2
    freq = np.interp(np.linspace(0, 1, seconds(length)), (0, 0.8, 1), (36, 120, 125))
    whirr = np.sign(np.sin(2 * np.pi * np.cumsum(freq) / RATE)) + 0.5 * np.sin(2 * np.pi * np.cumsum(freq * 6.02) / RATE)
    return mix((level(band(whirr.astype(np.float32), 60, 2600) * np.linspace(0.3, 1, seconds(length)), -15), 1.0, 0), (level(noise(length, 391, 800, 5000) * np.linspace(0, 1, seconds(length)), -26), 1.0, 0))


def _pick_step(k):
    """Une pointe d'acier qui mord la glace."""
    return mix((thump((70, 64, 75)[k], 0.25, 18), 0.6, 0), (level(pitch(source("metal/hammer_0" + str(k + 1)), 0.75), -18), 1.0, 0), (level(pitch(source("pierre/item_stone_0" + ("3", "4", "3")[k]), 1.3), -21), 1.0, 0.02))


def _bore(_k):
    """La foreuse mord : la roche éclate."""
    grind = band(noise(1.0, 393, 150, 3000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 47 * clock(1.0)))), 120, 3200) * np.exp(-clock(1.0) * 2.2)
    return mix((thump(44, 0.7, 7), 1.0, 0), (level(grind, -12), 1.0, 0), (level(pitch(source("pierre/stones_03"), 0.7), -14), 1.0, 0.05))


def _ice_break(k):
    """Une stalactite qui se brise au sol."""
    rng = np.random.default_rng(395 + k)
    shards = [(level(cut(np.sin(2 * np.pi * rng.uniform(1900, 5200) * clock(0.22)).astype(np.float32) * np.exp(-clock(0.22) * rng.uniform(18, 40)), 0.2), -27 - rng.uniform(0, 8)), 1.0, rng.uniform(0, 0.45)) for _ in range(16)]
    return mix((thump(84, 0.3, 14), 0.7, 0), (level(pitch(source("pierre/stones_0" + str(1 + k)), 1.35), -16), 1.0, 0), *shards)


def _knock(_k):
    return mix((level(pitch(source("metal/metal_12"), 0.7), -13), 1.0, 0), (thump(58, 0.6, 9), 0.8, 0), (level(pitch(source("pierre/stones_04"), 0.8), -20), 1.0, 0.1))


LOOPS = {"mere_souffle", "deconta_jet", "fourgon_ralenti", "fourgon_course", "fourgon_eau", "foreur_foreuse"}
SOUNDS = {
    "mere_rugit": (_mother_roar, 1, -7), "mere_cri": (_mother_scream, 1, -7), "mere_gemit": (_mother_groan, 2, -11), "mere_craque": (_creak, 2, -15), "mere_fauche": (_swoosh, 1, -11),
    "mere_ecrase": (_mother_slam, 1, -7), "mere_racines": (_roots_run, 1, -9), "mere_enfle": (_swell, 1, -15), "mere_poches": (_pods_burst, 1, -9), "mere_souffle": (_spore_breath, 1, -13),
    "mere_coeur": (_heart, 1, -11), "mere_cage": (_ribs, 1, -12), "mere_tombe": (_mother_falls, 1, -7),
    "deconta_souffle": (_mask_breath, 2, -18), "deconta_tousse": (_cough, 2, -13), "deconta_grogne": (_grunt, 2, -12), "deconta_pas": (_wet_step, 3, -15), "deconta_pompe": (_pump, 1, -16),
    "deconta_jet": (_spray, 1, -14), "deconta_griffe": (_slash, 2, -13), "deconta_nuage": (_gas_burst, 1, -10), "deconta_tombe": (_body_falls, 1, -10),
    "fourgon_ralenti": (_engine, 1, -17), "fourgon_accelere": (_rev, 1, -11), "fourgon_course": (_race, 1, -11), "fourgon_derape": (_skid, 1, -12), "fourgon_sirene": (_siren, 1, -9),
    "fourgon_klaxon": (_horn, 1, -10), "fourgon_eau": (_water_cannon, 1, -12), "fourgon_racines": (_whip, 1, -11),
    "foreur_foreuse": (_drill, 1, -20), "foreur_elan": (_drill_up, 1, -13), "foreur_pas": (_pick_step, 3, -17), "foreur_mord": (_bore, 1, -8), "foreur_glace": (_ice_break, 2, -11), "foreur_cogne": (_knock, 1, -10),
}
