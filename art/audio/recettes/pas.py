"""Pas, selon le sol. Chaque nom a plusieurs variantes, tirées au hasard en jeu."""
from atelier.dsp import band, cut, level, mix, pitch, source
from atelier.synth import thump

FEET = ("L1", "L2", "L3", "R1", "R2", "R3")
RUSTLES = ("02", "05", "09", "10", "15", "16")
SNOW = ("04", "05", "09", "10", "12", "14")
WOOD = ("wood_slam_01", "wood_slam_04", "wood_hit_04", "wood_hit_05", "wood_close_01", "wood_close_02")
SPLASHES = ("06", "14", "13", "02", "12", "03")


def _sand(foot):
    return source(f"pas/Fantozzi-Sand{foot}")


def _grass(k):
    leaves = cut(band(source(f"feuilles/rustle{RUSTLES[k]}"), 700, 5200), 0.24, 0.14)
    return mix((level(band(_sand(FEET[k]), 90, 2300), -20), 1.0, 0), (level(leaves, -27), 1.0, 0.015))


def _dirt(k):
    return mix((level(band(_sand(FEET[k]), 70, 1700), -19), 1.0, 0), (thump(78, 0.12, 40), 0.05, 0))


def _stone(k):
    return band(source(f"pas/Fantozzi-Stone{FEET[k]}"), 90, 4200)


def _snow(k):
    return cut(band(source(f"neige/Corsica_S-Walking_on_snow_covered_gravel_{SNOW[k]}"), 120, 5000), 0.5, 0.15)


def _wood(k):
    board = cut(pitch(band(source(f"bois/{WOOD[k]}"), 60, 1500), 0.9), 0.26, 0.12)
    return mix((level(board, -19), 1.0, 0), (level(band(source(f"pas/Fantozzi-Stone{FEET[k]}"), 300, 2600), -28), 1.0, 0))


def _water(k):
    return cut(band(source(f"eau/splash_{SPLASHES[k]}"), 120, 4200), 0.5, 0.25)


def _landing(k):
    return mix((level(band(_sand(FEET[k]), 60, 2200), -15), 1.0, 0), (thump(62, 0.22, 22), 0.22, 0),
               (level(band(_sand(FEET[k + 3]), 200, 2600), -22), 1.0, 0.05))


SOUNDS = {
    "pas_herbe": (_grass, 6, -20), "pas_terre": (_dirt, 6, -20), "pas_pierre": (_stone, 6, -21),
    "pas_neige": (_snow, 6, -20), "pas_bois": (_wood, 6, -20), "pas_eau": (_water, 6, -19),
    "atterrit": (_landing, 3, -14),
}
