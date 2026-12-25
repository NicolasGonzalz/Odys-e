"""Maison de village abandonnée : murs crépis sur un soubassement de pierre, porte et fenêtres
ouvertes sur le noir, toit de tuiles à deux pans dont un s'est effondré (chevrons à nu, tuiles en
tas au pied du mur), cheminée, volet qui pend, lierre et mousse.

Emprise 8 × 6 m (la boîte de collision de elements.json), faîtage à ~5,3 m. La porte est sur la
face +x, celle qui regarde la place du village.
"""
import math
import random

import bpy

from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shapes import blob, box, roughen

LENGTH, DEPTH = 8.0, 6.0  # x, y
WALL_H, THICK = 3.2, 0.3
PLINTH_H = 0.6
PITCH = math.radians(35)
RIDGE_H = WALL_H + DEPTH / 2 * math.tan(PITCH)
OVERHANG = 0.45
# Ouvertures (position le long du mur depuis son centre, largeur, bas, haut).
DOOR = (0.0, 1.1, 0.0, 2.1)
WINDOWS = [(-2.0, 1.0, 1.1, 2.1), (2.0, 1.0, 1.1, 2.1)]
END_WINDOW = (0.0, 1.0, 1.1, 2.1)


def build():
    plaster = flat_material("crepi", (0.74, 0.67, 0.55))
    stone = flat_material("soubassement", (0.50, 0.48, 0.44))
    parts = _long_walls(plaster) + _end_walls(plaster) + _plinth(stone)
    parts += _roof() + _chimney(stone) + _details()
    return parts


def _wall(name, length, openings, place):
    """Un mur droit de `length` m percé d'`openings`, construit en morceaux autour des trous.
    `place(name, along, z, size_along, size_z)` pose chaque morceau (boîte) dans la maison."""
    pieces, cursor = [], -length / 2
    for center, width, bottom, top in sorted(openings):
        left, right = center - width / 2, center + width / 2
        pieces.append(place(f"{name}_pan", (cursor + left) / 2, WALL_H / 2, left - cursor, WALL_H))
        if bottom > 0:
            pieces.append(place(f"{name}_allege", center, bottom / 2, width, bottom))
        pieces.append(place(f"{name}_linteau", center, (top + WALL_H) / 2, width, WALL_H - top))
        cursor = right
    pieces.append(place(f"{name}_pan", (cursor + length / 2) / 2, WALL_H / 2, length / 2 - cursor, WALL_H))
    return pieces


def _long_walls(material):
    """Les deux grands murs (le long de x), deux fenêtres chacun."""
    walls = []
    for side in (-1, 1):
        y = side * (DEPTH / 2 - THICK / 2)
        place = lambda n, a, z, sa, sz, y=y: box(n, (sa, THICK, sz), material, location=(a, y, z))
        walls += _wall(f"mur_long_{side}", LENGTH, WINDOWS, place)
    return walls


def _end_walls(material):
    """Les pignons : la porte en +x, une fenêtre en -x, et le triangle sous le toit."""
    walls = []
    for side, openings in ((1, [DOOR]), (-1, [END_WINDOW])):
        x = side * (LENGTH / 2 - THICK / 2)
        place = lambda n, a, z, sa, sz, x=x: box(n, (THICK, sa, sz), material, location=(x, a, z))
        walls += _wall(f"pignon_{side}", DEPTH - 2 * THICK, openings, place)
        walls.append(_gable(f"triangle_{side}", x, material))
    return walls


def _gable(name, x, material):
    """Triangle de mur sous le toit : prisme de section triangulaire, épais de THICK."""
    corners = []
    for dx in (-THICK / 2, THICK / 2):
        corners += [(x + dx, -DEPTH / 2, WALL_H), (x + dx, DEPTH / 2, WALL_H), (x + dx, 0, RIDGE_H)]
    faces = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(corners, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def _plinth(material):
    """Soubassement de pierre un peu plus épais que le mur, irrégulier."""
    return [roughen(box("soubassement", (LENGTH + 0.12, DEPTH + 0.12, PLINTH_H), material,
                        location=(0, 0, PLINTH_H / 2 - 0.2)), 0.03, seed=2)]


def _slope_frame():
    """Longueur d'un pan (débord compris), décalage de son milieu depuis le faîtage, hauteur du milieu."""
    run = DEPTH / 2 + OVERHANG
    slope = run / math.cos(PITCH)
    middle = run / 2
    z = RIDGE_H - middle * math.tan(PITCH) + 0.12
    return slope, middle, z


def _roof():
    """Pan -y entier ; pan +y effondré aux deux tiers : chevrons à nu, tuiles en tas."""
    tiles = flat_material("tuiles", (0.58, 0.27, 0.18))
    rafters = flat_material("bois_sombre")
    slope, middle, z = _slope_frame()
    pitch = math.degrees(PITCH)
    parts = [box("pan_entier", (LENGTH + 0.6, slope, 0.18), tiles, location=(0, -middle, z),
                 rotation_deg=(pitch, 0, 0)),
             box("pan_reste", (LENGTH * 0.36, slope, 0.18), tiles,
                 location=(-LENGTH * 0.32 - 0.12, middle, z), rotation_deg=(-pitch, 0, 0))]
    for i, x in enumerate((-0.7, 0.5, 1.7, 2.9)):
        length, drop = slope * (0.95 - 0.12 * i), pitch + 8 * i  # pendus au faîtage, de plus en plus bas
        reach = length / 2 * math.cos(math.radians(drop))
        parts.append(box(f"chevron_{i}", (0.14, length, 0.14), rafters,
                         location=(x, reach, RIDGE_H - length / 2 * math.sin(math.radians(drop))),
                         rotation_deg=(-drop, 0, 0)))
    parts.append(box("faitage", (LENGTH + 0.6, 0.2, 0.2), rafters, location=(0, 0, RIDGE_H + 0.05)))
    return parts + _rubble(tiles)


def _rubble(tiles):
    """Tuiles tombées en tas au pied du pan effondré."""
    rng = random.Random(7)
    pieces = []
    for i in range(9):
        piece = rock(f"tuiles_{i}", (rng.uniform(0.3, 0.6), rng.uniform(0.25, 0.45), 0.18), tiles,
                     count=9, base=0.9, seed=i)
        piece.location = (rng.uniform(0.2, 3.4), DEPTH / 2 + rng.uniform(0.3, 1.4), 0.0)
        pieces.append(piece)
    return pieces


def _chimney(material):
    return [roughen(box("cheminee", (0.7, 0.6, 2.2), material,
                        location=(-LENGTH / 2 + 1.0, -0.9, RIDGE_H - 0.2)), 0.02, seed=5)]


def _details():
    """Noir de l'intérieur, volet qui pend, mousse sur le toit, lierre sur un angle."""
    dark = flat_material("interieur", (0.06, 0.05, 0.05))
    wood = flat_material("bois")
    moss = flat_material("mousse")
    _, middle, z = _slope_frame()
    return [box("sol_interieur", (LENGTH - 0.4, DEPTH - 0.4, 0.05), dark, location=(0, 0, 0.02)),
            box("volet", (0.55, 0.06, 1.0), wood, location=(-2.75, -DEPTH / 2 - 0.03, 1.4),
                rotation_deg=(0, 18, 0)),
            blob("mousse_toit", 0.5, moss, scale=(2.0, 1.2, 0.2), location=(-1.2, -middle, z + 0.12),
                 rotation_deg=(math.degrees(PITCH), 0, 0)),
            *_ivy(flat_material("lierre", (0.22, 0.40, 0.16)))]


def _ivy(material):
    """Lierre qui grimpe sur un angle : des touffes de plus en plus petites vers le haut."""
    rng = random.Random(11)
    tufts = []
    for i in range(9):
        tufts.append(blob(f"lierre_{i}", 0.55 - i * 0.04, material, scale=(1.0, 0.45, 0.8),
                          location=(LENGTH / 2 - 0.2 - rng.uniform(0, 0.9), -DEPTH / 2 - 0.12,
                                    0.3 + i * 0.38)))
    return tufts
