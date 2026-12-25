"""Puits de la place du village : margelle de pierres, deux montants de bois, toit de tuiles à
deux pans (une tuile manque), treuil et seau qui pend, mousse sur les pierres.

Emprise ~2,2 m de diamètre, hauteur ~3 m.
"""
import math
import random

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.rock import rock
from lowpoly.shading import cover_top
from lowpoly.shapes import box, cylinder

RADIUS, RIM_H = 0.95, 0.85
POST_H = 2.3

PITCH_DEG = 38  # pente du toit


def build():
    return [*_rim(), *_frame(), *_roof(), *_winch()]


def _rim():
    """Margelle : un anneau de pierres irrégulières, l'eau noire au fond, de la mousse dessus."""
    stone = flat_material("pierre")
    moss = flat_material("mousse")
    rng = random.Random(2)
    parts = [cylinder("fond_noir", RADIUS - 0.2, 0.05, flat_material("eau_noire", (0.04, 0.05, 0.06)),
                      vertices=12, location=(0, 0, RIM_H - 0.3))]
    for ring in range(3):
        count = 11
        for k in range(count):
            angle = 2 * math.pi * (k + 0.5 * (ring % 2)) / count
            piece = rock(f"pierre_{ring}_{k}", (0.55, 0.32, 0.3), stone, count=10, base=0.85,
                         seed=ring * 20 + k)
            piece.location = (RADIUS * math.cos(angle), RADIUS * math.sin(angle), ring * RIM_H / 3)
            piece.rotation_euler = (0, 0, angle + math.pi / 2 + rng.uniform(-0.1, 0.1))
            if ring == 2:
                cover_top(piece, moss, threshold=0.6, seed=k, patchy=0.5)
            parts.append(piece)
    return parts


def _frame():
    wood = flat_material("bois_sombre")
    height = POST_H + (RADIUS + 0.4) * math.tan(math.radians(PITCH_DEG))  # jusqu'au faîtage
    return [box(f"montant_{side}", (0.16, 0.16, height), wood, location=(0, side * (RADIUS + 0.05), height / 2))
            for side in (-1, 1)]


def _roof():
    tiles = flat_material("tuiles", (0.58, 0.27, 0.18))
    wood = flat_material("bois_sombre")
    pitch = PITCH_DEG
    run = RADIUS + 0.4
    slope = run / math.cos(math.radians(pitch))
    z = POST_H + run * math.tan(math.radians(pitch)) / 2 - 0.05
    return [box("pan_a", (slope, 2 * RADIUS + 0.7, 0.1), tiles, location=(-run / 2, 0, z),
                rotation_deg=(0, -pitch, 0)),
            box("pan_b", (slope, RADIUS + 0.2, 0.1), tiles, location=(run / 2, -RADIUS / 2 - 0.05, z),
                rotation_deg=(0, pitch, 0)),
            box("pan_b_chevron", (slope, 0.08, 0.08), wood, location=(run / 2, RADIUS / 2, z - 0.05),
                rotation_deg=(0, pitch, 0)),
            box("faitage", (0.14, 2 * RADIUS + 0.7, 0.14), wood,
                location=(0, 0, POST_H + run * math.tan(math.radians(pitch)) - 0.02))]


def _winch():
    """Treuil en travers, corde, seau cabossé à mi-hauteur."""
    wood = flat_material("bois")
    rope = flat_material("corde", (0.70, 0.60, 0.42))
    metal = flat_material("rouille")
    z = POST_H - 0.45
    return [cylinder("treuil", 0.1, 2 * RADIUS + 0.3, wood, vertices=8, location=(0, 0, z),
                     rotation_deg=(90, 0, 0)),
            tube("manivelle", [(0, RADIUS + 0.2, z), (0.25, RADIUS + 0.25, z), (0.25, RADIUS + 0.35, z - 0.2)],
                 [0.025, 0.025, 0.025], metal, sides=4),
            tube("corde", [(0, 0, z - 0.08), (0.02, 0, z - 0.6), (0.03, 0.01, RIM_H + 0.45)],
                 [0.015, 0.015, 0.015], rope, sides=4),
            cylinder("seau", 0.16, 0.3, metal, vertices=8, location=(0.03, 0.01, RIM_H + 0.3),
                     rotation_deg=(6, 4, 0), radius_top=0.19)]
