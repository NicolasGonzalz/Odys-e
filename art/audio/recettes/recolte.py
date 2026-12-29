"""Récolte, fouille, fabrication : l'outil qui frappe, l'arbre qui tombe, le rocher qui casse."""
import numpy as np

from atelier.dsp import band, cut, fade, level, mix, pitch, seconds, source
from atelier.synth import bump, noise, thump


def _chop(k):
    """La hache mord le tronc : claquement du bois, copeaux, poids du coup."""
    bite = source("bois/" + ("wood_hit_03", "wood_hit_07", "wood_hammer_01", "wood_hammer_02", "wood_hit_08")[k])
    chips = source("bois/" + ("wood_cracking_04", "wood_cracking_02", "wood_cracking_03", "wood_cracking_01", "wood_hit_01")[k])
    return mix((level(band(bite, 60, 5200), -11), 1.0, 0), (level(chips, -22), 1.0, 0.012), (thump(88, 0.2, 24), 0.25, 0))


def _knock(k):
    """À la main ou au mauvais outil : un coup mat."""
    return mix((level(band(source(f"bois/wood_hit_0{k + 4}"), 60, 1500), -15), 1.0, 0), (thump(100, 0.12, 36), 0.12, 0))


def _pick(k):
    """La pioche sur la pierre : pointe de métal, éclat de roche, poids."""
    tip = source("metal/" + ("hammer_04", "hammer_02", "hammer_03", "hammer_01")[k])
    rock = source("pierre/" + ("stones_04", "item_stone_04", "item_stone_03", "stones_01")[k])
    return mix((level(band(tip, 400, 6000), -19), 1.0, 0), (level(band(rock, 80, 5000), -13), 1.0, 0.004),
               (thump(105, 0.16, 30), 0.3, 0), (level(_gravel(k), -26), 1.0, 0.07))


def _gravel(k):
    return band(source(f"pierre/stones_0{k % 3 + 1}"), 500, 5000)


def _ore(k):
    """Le filon sonne : la même pioche, et le métal qui résonne."""
    ring = cut(source("metal/" + ("metal_hit_04", "metal_hit_01", "metal_hit_05")[k]), 0.4, 0.3)
    return mix((_pick(k), 1.0, 0), (level(ring, -19), 1.0, 0.003))


def _leaves(k):
    return cut(band(source("feuilles/rustle" + ("03", "08", "13", "18", "07")[k]), 300, 7500), 0.75, 0.3)


def _crate(k):
    return mix((level(band(source(f"bois/wood_slam_0{k + 2}"), 60, 4000), -14), 1.0, 0),
               (level(source(f"bois/wood_squeak_0{k + 1}"), -26), 1.0, 0.09))


def _cabinet(k):
    """Porte de casier ou de frigo : loquet, tôle, contenu remué."""
    return mix((level(band(source(f"metal/{('metal_open_01', 'lock_open_01')[k]}"), 150, 5000), -16), 1.0, 0),
               (level(band(source(f"metal/metal_sheet_0{(3, 6)[k]}"), 100, 3000), -20), 1.0, 0.16))


def _shelf(k):
    return mix((level(source(f"objets/item_misc_0{k + 1}"), -18), 1.0, 0), (level(_leaves(k), -28), 1.0, 0.04))


def _creak():
    """Le tronc cède : craquements de plus en plus serrés, puis le souffle de la chute (1,9 s)."""
    rng = np.random.default_rng(7)
    layers, at = [], 0.0
    names = ["wood_cracking_01", "wood_cracking_02", "wood_cracking_03", "wood_cracking_04", "wood_breaking_01", "wood_breaking_02"]
    while at < 1.25:
        crack = pitch(source("bois/" + names[rng.integers(len(names))]), rng.uniform(0.55, 0.95))
        layers.append((level(crack, -24 + 7 * at), 1.0, at))
        at += rng.uniform(0.09, 0.3) * (1.4 - at * 0.6)
    groan = pitch(source("bois/wood_squeak_01"), 0.3)
    layers.append((level(band(groan, 90, 1600), -20), 1.0, 0.1))
    rush = noise(1.5, 3, 250, 3200) * bump(1.5, 0.93, 2.6)
    return mix(*layers, (level(rush, -19), 1.0, 0.45))


def _trunk_lands():
    leaves = [(level(_leaves(k), -20), 1.0, 0.02 + 0.13 * k) for k in range(3)]
    return mix((thump(46, 0.7, 7), 0.6, 0), (level(band(source("bois/wood_falling_03"), 50, 1800), -13), 1.0, 0),
               (level(pitch(source("bois/wood_breaking_01"), 0.7), -17), 1.0, 0.03),
               (level(noise(0.8, 5, 60, 500) * np.linspace(1, 0, seconds(0.8)) ** 3, -16), 1.0, 0), *leaves)


def _rock_breaks(k):
    slide = [(level(band(source(f"pierre/stones_0{(k + i) % 3 + 1}"), 80, 4200), -15 - 3 * i), 1.0, 0.03 + 0.17 * i) for i in range(3)]
    return mix((thump(64, 0.4, 13), 0.5, 0), (level(pitch(source("pierre/stones_04"), 0.6), -12), 1.0, 0), *slide)


def _pick_up(k):
    cloth = cut(band(source("feuilles/rustle" + ("09", "12", "17")[k]), 250, 3500), 0.2, 0.1)
    return mix((level(cloth, -23), 1.0, 0), (level(band(source(f"objets/item_misc_0{k + 4}"), 150, 4000), -21), 1.0, 0.05))


def _whoosh(k):
    """L'outil fend l'air."""
    length = (0.26, 0.23, 0.29)[k]
    return fade(noise(length, 20 + k, 350 + 60 * k, 1500 + 200 * k) * bump(length, 0.62, 2.4))


def _draw(k):
    return mix((level(cut(band(source("feuilles/rustle" + ("10", "20")[k]), 200, 2800), 0.28, 0.15), -24), 1.0, 0),
               (level(band(source(f"objets/item_misc_0{k + 2}"), 200, 3500), -27), 1.0, 0.07))


def _craft(k):
    """Un geste de fabrication ; le jeu les enchaîne pendant toute la durée de la recette."""
    names = ("bois/wood_hammer_01", "metal/tools_08", "bois/wood_hammer_02", "metal/tools_05", "bois/wood_hit_04", "metal/tools_12")
    return band(source(names[k]), 80, 4500)


SOUNDS = {
    "hache_bois": (_chop, 5, -12), "coup_mat": (_knock, 3, -16), "pioche_pierre": (_pick, 4, -13),
    "pioche_minerai": (_ore, 3, -13), "feuilles": (_leaves, 5, -20), "caisse": (_crate, 2, -16),
    "armoire": (_cabinet, 2, -17), "rayon": (_shelf, 2, -19), "arbre_craque": (lambda _k: _creak(), 1, -15),
    "arbre_tombe": (lambda _k: _trunk_lands(), 1, -9), "rocher_casse": (_rock_breaks, 2, -11),
    "ramasse": (_pick_up, 3, -20), "souffle_outil": (_whoosh, 3, -25), "sort_objet": (_draw, 2, -24),
    "fabrique": (_craft, 6, -20),
}
