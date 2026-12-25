"""Maison de village effondrée : la même maison (ruines/maison) sans toit, ses murs écroulés en
escalier côté +y, les pierres et les tuiles en tas dedans, un jeune arbre qui pousse au milieu.

Emprise 8 × 6 m, comme la maison entière (même boîte de collision dans elements.json).
"""
import importlib.util
import random
from pathlib import Path

import bpy

from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shapes import blob, box

GONE = ("pan_", "chevron_", "faitage", "mousse_toit", "tuiles_", "triangle_", "cheminee")


def _house():
    path = Path(__file__).with_name("maison.py")
    spec = importlib.util.spec_from_file_location("maison_entiere", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build():
    house = _house()
    parts = []
    for obj in house.build():
        if obj.name.startswith((*GONE, "lierre_7", "lierre_8")):  # le lierre du haut n'a plus de mur
            bpy.data.objects.remove(obj)
        else:
            parts.append(obj)
    parts = _crumble(parts, house)
    return parts + _rubble(house) + _sapling()


def _crumble(parts, house):
    """Les murs s'abaissent vers le coin (+x, +y) : plus on s'en approche, plus ils sont bas.
    Les linteaux de ce côté sont tombés avec eux. Renvoie les morceaux restants."""
    rng = random.Random(4)
    kept = []
    for obj in parts:
        if not obj.name.startswith(("mur_", "pignon_")):
            kept.append(obj)
            continue
        x, y, z = obj.location
        reach = (x / (house.LENGTH / 2) + y / (house.DEPTH / 2)) / 2  # -1 … 1
        if reach >= -0.1 and "linteau" in obj.name:
            bpy.data.objects.remove(obj)
            continue
        keep = 1.0 if reach < -0.1 else max(0.2, 0.85 - reach * 0.7 + rng.uniform(-0.15, 0.1))
        height = obj.dimensions.z
        obj.scale.z *= keep
        obj.location.z = z - height / 2 + height * keep / 2
        kept.append(obj)
    return kept


def _rubble(house):
    """Tas de pierres et de tuiles au pied des murs tombés et au milieu."""
    stone = flat_material("soubassement", (0.50, 0.48, 0.44))
    tiles = flat_material("tuiles", (0.58, 0.27, 0.18))
    plaster = flat_material("crepi", (0.74, 0.67, 0.55))
    rng = random.Random(9)
    pieces = []
    for i in range(22):
        material = (stone, tiles, plaster)[i % 3]
        piece = rock(f"gravat_{i}", (rng.uniform(0.4, 0.9), rng.uniform(0.3, 0.7), rng.uniform(0.2, 0.45)),
                     material, count=9, base=0.85, seed=i)
        piece.location = (rng.uniform(-0.5, house.LENGTH / 2 + 0.8), rng.uniform(-0.5, house.DEPTH / 2 + 1.0), 0.0)
        pieces.append(piece)
    pieces.append(box("poutre", (5.0, 0.2, 0.2), flat_material("bois_sombre"), location=(0.5, 0.8, 0.5),
                      rotation_deg=(0, 12, 25)))
    return pieces


def _sapling():
    trunk = flat_material("tronc", (0.36, 0.27, 0.20))
    leaves = flat_material("feuillage_jeune", (0.34, 0.52, 0.22))
    return [box("jeune_tronc", (0.14, 0.14, 2.4), trunk, location=(-1.5, -0.6, 1.2), rotation_deg=(4, 3, 0)),
            blob("jeune_feuillage", 1.0, leaves, subdivisions=1, scale=(1, 1, 1.2), location=(-1.45, -0.55, 2.9)),
            blob("jeune_feuillage_2", 0.7, leaves, subdivisions=1, location=(-1.0, -0.2, 2.3))]
