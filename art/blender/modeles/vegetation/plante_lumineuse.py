"""Plante lumineuse de Gaïa : une rosette vert vif et un bulbe jaune-vert qui éclaire le marais. Hauteur ~1,1 m.

Référence : art/concepts/ambiances/zone-3-terres-noyees.jpg (« E - Récolter »).
"""
from mathutils import Vector

from lowpoly.marsh_flora import polar, rosette, stem
from lowpoly.materials import flat_material
from lowpoly.shapes import blob, cone

OUTLINE = False


def build():
    glow = flat_material("bulbe_lumineux", (0.80, 1.0, 0.42), emission=1.5)
    leaf = flat_material("feuille_vive", (0.42, 0.72, 0.20), emission=0.10)
    shade = flat_material("feuille_vive_sombre", (0.24, 0.48, 0.16))
    parts = [rosette("feuilles", 6, 0.62, 0.34, 0.11, leaf), rosette("feuilles_basses", 5, 0.50, 0.16, 0.10, shade, turn=0.5)]
    for i, (reach, height, size) in enumerate(((0.0, 0.92, 0.105), (0.16, 0.60, 0.055), (0.19, 0.50, 0.045))):
        top = polar(i * 2.3, reach, height)
        parts += [stem(f"tige_{i}", Vector((0, 0, 0)), top, 0.022, shade, lean=0.05),
                  blob(f"bulbe_{i}", size, glow, subdivisions=1, scale=(0.85, 0.85, 1.25), location=top),
                  cone(f"pointe_{i}", size * 0.6, size * 1.5, glow, vertices=5, location=top + Vector((0, 0, size * 1.6)))]
    return parts
