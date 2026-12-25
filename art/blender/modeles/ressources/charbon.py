"""Charbon de bois (ressource) : une bûche calcinée au feu de camp, qui sert à remplir les cartouches filtrantes.

Trois morceaux noirs à facettes, cassures grises. Environ 0,22 m.
"""
from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shading import blotches, two_tone

ICON = True
VIEW = (0.35, -1.0, 0.7)

COAL = (0.21, 0.20, 0.21)
COAL_DARK = (0.10, 0.10, 0.12)
ASH = (0.46, 0.44, 0.43)

# demi-tailles, place, graine
LUMPS = [((0.078, 0.045, 0.040), (0, 0, 0), 3), ((0.055, 0.046, 0.036), (0.074, 0.050, -0.004), 7), ((0.044, 0.036, 0.030), (-0.050, 0.060, -0.010), 11)]


def _lump(index, size, location, seed):
    lump = rock(f"charbon_{index}", size, flat_material("charbon", COAL), count=34, dents=2, base=0.6, facets=0.1, seed=seed)
    lump.location = location
    two_tone(lump, COAL, COAL_DARK, "charbon", dark_side=(0.5, 0.4, -0.7), threshold=0.0, spread=0.05, seed=seed)
    blotches(lump, flat_material("charbon_cendre", ASH), count=2, radius=0.016, seed=seed)
    return lump


def build():
    return [_lump(index, *spec) for index, spec in enumerate(LUMPS)]
