"""Filon de minerai : bloc de roche sombre à facettes, fendu par deux veines rouille qui le
traversent, avec des pépites et des grappes de cristaux orangés qui accrochent la lampe. Contre les
parois des grottes (ore_vein).

Emprise ~1,5 × 1,2 m, hauteur ~1,1 m.
"""
import math
import random

import bmesh

from lowpoly.materials import flat_material
from lowpoly.rock import on_surface, rock
from lowpoly.shading import shade_variants, two_tone
from lowpoly.shapes import blob, cylinder

ORE = (0.62, 0.33, 0.15)


def build():
    stone = rock("roche", (0.7, 0.55, 0.55), flat_material("pierre"), count=34, jitter=0.25, seed=12)
    _split(stone)
    two_tone(stone, (0.46, 0.45, 0.44), (0.29, 0.28, 0.29), "roche_filon", threshold=0.1, seed=12, spread=0.1)
    _veins(stone)
    return [stone, *_nuggets(stone), *_crystals(stone), *_side_rocks()]


def _split(stone):
    """Facettes assez petites pour qu'une veine soit une bande et non un triangle entier."""
    mesh = bmesh.new()
    mesh.from_mesh(stone.data)
    bmesh.ops.subdivide_edges(mesh, edges=mesh.edges[:], cuts=3, use_grid_fill=True)
    bmesh.ops.triangulate(mesh, faces=mesh.faces[:])
    mesh.to_mesh(stone.data)
    mesh.free()


def _veins(stone):
    """Deux bandes obliques et ondulées qui font le tour de la roche."""
    first = len(stone.data.materials)
    for material in shade_variants("minerai", ORE, 0.25, 3):
        stone.data.materials.append(material)
    rng = random.Random(3)
    for face in stone.data.polygons:
        x, y, z = face.center
        wave = 0.05 * math.sin(7 * y + 3 * x)
        bands = (abs(x * 0.8 + z * 0.6 - 0.18 + wave), abs(x * 0.7 - z * 0.7 + 0.42 - wave))
        if bands[0] < 0.075 or bands[1] < 0.055:
            face.material_index = first + rng.randrange(3)


def _nuggets(stone):
    """Pépites claires serties au bord des veines."""
    rng, ore = random.Random(7), flat_material("pepite", (0.78, 0.50, 0.24))
    parts = []
    for i in range(6):
        x, y = rng.uniform(-0.35, 0.4), rng.uniform(-0.3, 0.3)
        parts.append(blob(f"pepite_{i}", rng.uniform(0.04, 0.07), ore, location=on_surface(stone, x, y)))
    return parts


def _crystals(stone):
    """Deux grappes de prismes taillés en pointe, qui s'ouvrent en éventail."""
    rng = random.Random(5)
    crystal = flat_material("cristal", (0.92, 0.58, 0.25), emission=0.6)
    parts = []
    for cluster, (cx, cy) in enumerate([(0.22, 0.08), (-0.32, -0.12)]):
        for i in range(5):
            angle, spread = i * 1.3, 0 if i == 0 else 0.09
            x, y = cx + math.cos(angle) * spread, cy + math.sin(angle) * spread
            height, radius = (0.34 if i == 0 else rng.uniform(0.16, 0.26)), rng.uniform(0.035, 0.05)
            _, _, z = on_surface(stone, x, y)
            lean = 0 if i == 0 else 24
            tilt = (-lean * math.sin(angle), lean * math.cos(angle), 0)
            top = math.radians(lean)
            axis = (math.cos(angle) * math.sin(top), math.sin(angle) * math.sin(top), math.cos(top))
            for name, length, tip, at in (("prisme", height, radius, height * 0.4), ("pointe", radius * 2, 0.0, height * 0.9 + radius)):
                parts.append(cylinder(f"{name}_{cluster}_{i}", radius, length, crystal, vertices=6, radius_top=tip,
                                      location=(x + axis[0] * at, y + axis[1] * at, z + axis[2] * at), rotation_deg=tilt))
    return parts


def _side_rocks():
    """Éclats de roche tombés au pied."""
    stone, parts = flat_material("eclat_roche", (0.38, 0.37, 0.37)), []
    for i, (x, y, size) in enumerate(((0.62, 0.36, 0.16), (-0.6, 0.38, 0.13), (0.5, -0.48, 0.12))):
        piece = rock(f"eclat_{i}", (size, size * 0.8, size * 0.7), stone, count=10, seed=i)
        piece.location = (x, y, -0.27)
        parts.append(piece)
    return parts
