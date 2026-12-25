"""Le tiers de la Grande Clé que gardait la Sentinelle : acier froid, cristaux de glace, une pastille bleue."""
import random

from lowpoly.gate_key import HALF, at, disc, gem, glow, metals
from lowpoly.materials import flat_material
from lowpoly.quads import Quads
from lowpoly.shapes import cone

ICON = True
VIEW = (1.0, 0.45, 0.35)


def build():
    c, quads, rng = metals(), Quads(), random.Random(3)
    disc(quads, 30, 150, c["cold"], flat_material("cle_givre", (0.80, 0.90, 0.97)), c["dark"], c["break"], rng, second=c["steel"])
    gem(quads, 90, glow("bleu", (0.45, 0.85, 1.0)), 0.022)
    ice = flat_material("cle_glace", (0.72, 0.89, 0.98))
    snow = flat_material("cle_neige", (0.92, 0.96, 1.0))
    parts = [quads.build_solid("fragment")]
    for k, (degrees, radius, tall) in enumerate(((34, 0.125, 0.095), (40, 0.140, 0.075), (47, 0.148, 0.095), (54, 0.150, 0.06), (126, 0.150, 0.065), (133, 0.145, 0.10), (140, 0.13, 0.08), (146, 0.115, 0.095))):
        way = 1 if k % 2 else -1
        parts.append(cone(f"cristal_{k}", 0.021, tall, ice if k % 3 else snow, vertices=5, location=tuple(at(degrees, radius + tall * 0.25, way * HALF * 0.5)), rotation_deg=(degrees - 90, way * 22, 0)))
    return parts
