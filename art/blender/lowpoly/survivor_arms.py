"""Les bras des quatre survivants, d'après leurs planches (art/concepts/personnages/)."""
from .forearm import SleeveLook
from .hand import HandLook

# Couleurs relevées sur les planches ; la manche de Teo est plus neutre, le ciel du jeu la bleuit.
LIGHT, PALE, DARK = (0.90, 0.61, 0.48), (0.83, 0.59, 0.47), (0.45, 0.25, 0.18)
WORK_GLOVE = (0.31, 0.29, 0.25)

HANDS = {
    "teo": HandLook(skin=LIGHT, glove=(0.27, 0.23, 0.21), back="hole", bare=True),
    "mara": HandLook(skin=LIGHT, glove=WORK_GLOVE, fingerless=False, back="patch", accent=(0.44, 0.42, 0.38)),
    "ilian": HandLook(skin=PALE, glove=(0.29, 0.26, 0.23), back="hole", bare=True),
    "nadia": HandLook(skin=DARK, glove=(0.23, 0.24, 0.23), back="plate", accent=(0.44, 0.44, 0.47), bare=True),
}
SLEEVES = {
    "teo": SleeveLook((0.33, 0.32, 0.33), "torn", skin=LIGHT),
    "mara": SleeveLook((0.25, 0.29, 0.45), "rolled", skin=LIGHT, glove=WORK_GLOVE),
    "ilian": SleeveLook((0.38, 0.36, 0.31), "strap", accent=(0.38, 0.26, 0.20), skin=PALE),
    "nadia": SleeveLook((0.25, 0.29, 0.43), "bands", accent=(0.22, 0.23, 0.22), skin=DARK),
}
