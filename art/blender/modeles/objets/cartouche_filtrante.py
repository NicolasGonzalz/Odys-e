"""Cartouche filtrante : ce que le masque à gaz use dans les Terres noyées (docs/GAMEPLAY.md § 8).

La même que celle vissée sur masque_gaz.py, posée debout. 0,07 m de large, 0,06 m de haut."""
from modeles.objets.masque_gaz import cartridge

SOFT_DEG = 50
ICON = True
VIEW = (0.5, -1.0, 0.7)


def build():
    return cartridge((0, 0, 0), (0, 0, 0))
