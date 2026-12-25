"""Lys de Gaïa : longues feuilles violettes ourlées de vert, trois boutons qui luisent. Hauteur ~0,8 m.

Référence : art/concepts/decors/flore-gaia-industriel-neige.jpg.
"""
from mathutils import Vector

from lowpoly.marsh_flora import polar, rosette, stem
from lowpoly.materials import flat_material
from lowpoly.shapes import blob

OUTLINE = False


def build():
    violet, green = flat_material("feuille_violette", (0.47, 0.28, 0.58)), flat_material("feuille_ourlet", (0.40, 0.72, 0.36), emission=0.08)
    glow = flat_material("bouton_lumineux", (0.45, 1.0, 0.66), emission=1.2)
    parts = [rosette("ourlet", 8, 0.60, 0.32, 0.115, green), rosette("feuilles", 8, 0.57, 0.345, 0.080, violet)]
    for i, (reach, height) in enumerate(((0.05, 0.78), (0.17, 0.66), (0.20, 0.54))):
        top = polar(i * 1.1 + 2.0, reach, height)
        parts += [stem(f"tige_{i}", Vector((0, 0, 0)), top, 0.016, green, lean=0.04), blob(f"bouton_{i}", 0.05, glow, scale=(0.8, 0.8, 1.5), location=top)]
    return parts
