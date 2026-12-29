"""Panneau triangulaire de danger, tordu et rouillé, entouré de gravats. Hauteur ~2 m.

Référence : art/concepts/decors/flore-gaia-industriel-neige.jpg. Le panneau regarde vers +x.
"""
import math

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import blotches
from lowpoly.shapes import blob, box, cylinder

CENTERED = False
MIDDLE_Z = 1.55


def build():
    post, rust = flat_material("poteau_rouille", (0.42, 0.29, 0.24)), flat_material("rouille", (0.55, 0.30, 0.18))
    yellow, dark = flat_material("jaune_danger", (0.80, 0.62, 0.22)), flat_material("noir_danger", (0.15, 0.13, 0.13))
    stone = flat_material("gravat_beton", (0.56, 0.56, 0.58))
    parts = [tube("poteau", [(0, 0, -0.3), (0.03, 0.02, 0.8), (-0.05, 0.06, 2.0)], [0.05, 0.05, 0.045], post, sides=6)]
    for name, radius, x, tone in (("bord", 0.56, 0.02, dark), ("face", 0.47, 0.05, yellow)):
        plate = cylinder(name, radius, 0.035, tone, vertices=3, location=(x, 0.05, MIDDLE_Z), rotation_deg=(0, 90, 0))
        parts.append(blotches(plate, rust, count=2, radius=0.16, seed=4))
    parts += [box("barre", (0.03, 0.085, 0.30), dark, location=(0.085, 0.05, MIDDLE_Z + 0.06)), box("point", (0.03, 0.085, 0.08), dark, location=(0.085, 0.05, MIDDLE_Z - 0.18))]
    return parts + [blob(f"gravat_{i}", 0.13 + 0.03 * (i % 3), stone, location=(math.cos(i * 1.4) * 0.26, math.sin(i * 1.4) * 0.26, 0.05)) for i in range(5)]
