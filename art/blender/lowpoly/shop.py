"""Boutiques de la ville : petit immeuble dont on visite le rez-de-chaussée, reconnaissable à son
enseigne. Les meubles à fouiller sont posés par le serveur (« loot » dans tools/worldgen/elements.json) ;
ici, seulement ce qui ne se fouille pas : comptoir, gravats, papiers.

Emprise 11 × 14 m, porte au premier tiers de la façade (+x). Mêmes volumes de collision pour toutes.
"""
import random
from dataclasses import dataclass

from .building import GROUND_M, SHOP_FLOOR_M, BuildingShape, building
from .materials import flat_material
from .rock import rock
from .shapes import box
from .sign import shop_sign

WIDTH, LENGTH, FLOOR_Z = 11, 14, SHOP_FLOOR_M
DOOR_Y = -1.75
STEPS, STEP_RISE_M, STEP_DEPTH_M = 4, 0.22, 0.32  # le perron rattrape un trottoir plus bas ou plus haut


@dataclass
class Shop:
    text: str
    icon: str
    board: tuple          # couleur du panneau
    ink: tuple            # couleur du texte et de l'icône
    wall: tuple
    counter: tuple = (0.42, 0.30, 0.20)
    seed: int = 0


def shop(spec):
    shape = BuildingShape(width=WIDTH, length=LENGTH, floors=3, wall=spec.wall, ruin=1.0, ivy=0.42, interior=True,
                          seed=spec.seed)
    return [*building(shape), *shop_sign(spec.text, spec.icon, spec.board, spec.ink, WIDTH / 2 + 0.34, GROUND_M + 0.30,
                                         width=8.4, y=1.2), *_counter(spec), *_litter(spec), *_steps()]


def _steps():
    stone = flat_material("perron", (0.60, 0.58, 0.52))
    parts = []
    for i in range(STEPS):
        top, reach = FLOOR_Z - i * STEP_RISE_M, (i + 1) * STEP_DEPTH_M
        parts.append(box(f"marche_{i}", (reach, 2.4, 0.5), stone, location=(WIDTH / 2 + reach / 2, DOOR_Y, top - 0.25)))
    return parts


def _counter(spec):
    wood, top = flat_material("comptoir", spec.counter), flat_material("plateau", (0.62, 0.58, 0.50))
    return [box("comptoir", (0.8, 3.4, 0.95), wood, location=(-0.6, 3.0, FLOOR_Z + 0.475)),
            box("plateau", (1.0, 3.6, 0.07), top, location=(-0.6, 3.0, FLOOR_Z + 0.98)),
            box("caisse", (0.42, 0.5, 0.30), flat_material("caisse_noire", (0.16, 0.16, 0.17)),
                location=(-0.55, 2.2, FLOOR_Z + 1.16), rotation_deg=(0, 0, 12))]


def _litter(spec):
    """Gravats et papiers au sol."""
    rng = random.Random(spec.seed)
    rubble, paper = flat_material("gravats", (0.55, 0.52, 0.46)), flat_material("papier", (0.80, 0.78, 0.68))
    parts = []
    for i in range(9):
        size = rng.uniform(0.10, 0.28)
        piece = rock(f"gravat_{i}", (size, size * 0.8, size * 0.6), rubble, count=9, base=0.8, seed=i)
        piece.location = (rng.uniform(-3.5, 4.6), rng.uniform(-6, 6), FLOOR_Z)
        parts.append(piece)
    for i in range(12):
        parts.append(box(f"papier_{i}", (0.30, 0.21, 0.012), paper, rotation_deg=(0, 0, rng.uniform(0, 180)),
                         location=(rng.uniform(-3.5, 4.8), rng.uniform(-6, 6), FLOOR_Z + 0.008)))
    return parts
