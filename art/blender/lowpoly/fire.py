"""Flammes : langues de feu low-poly, communes au feu de camp, à la torche et à la lanterne.

Une goutte pleine qui ondule et finit en pointe, jaune au cœur (en bas) et de sa couleur au bout.
Elles émettent de la lumière ; dans Godot, des particules (GPUParticles3D) les remplaceront ou s'y
ajouteront.
"""
import math

from .finish import outward_normals, posed
from .materials import flat_material
from .organic import tube

ORANGE = (1.0, 0.45, 0.10)
AMBER = (1.0, 0.62, 0.16)
YELLOW = (1.0, 0.86, 0.42)
# La goutte : (hauteur, rayon, décalage), en fractions de la hauteur et de la demi-largeur.
TEARDROP = [(0.0, 0.45, 0.0), (0.14, 0.92, 0.05), (0.30, 1.0, 0.12), (0.50, 0.74, -0.08), (0.70, 0.42, -0.30),
            (0.87, 0.18, -0.10), (1.0, 0.02, 0.25)]


def flame(name, color, height, width, angle=0.0, offset=(0.0, 0.0, 0.0), tilt=0.0):
    """Une langue de flamme posée en `offset` (sa base), tournée de `angle` degrés autour de la
    verticale et penchée de `tilt` degrés."""
    half = width / 2
    points = [(drift * half, 0.0, z * height) for z, _, drift in TEARDROP]
    tongue = tube(name, points, [radius * half for _, radius, _ in TEARDROP], _shade(color, 1.0), sides=6)
    outward_normals(tongue)
    tongue.data.materials.clear()
    for warmth in (0.0, 0.5, 1.0):
        tongue.data.materials.append(_shade(color, warmth))
    for face in tongue.data.polygons:
        lick = 0.08 * math.sin(3 * math.atan2(face.center.y, face.center.x))  # limite ondulée entre les tons
        level = face.center.z / height + lick
        face.material_index = 0 if level < 0.27 else 1 if level < 0.5 else 2
    return posed([tongue], (tilt, 0, angle), offset)


def _shade(color, warmth):
    """Du jaune (0) à la couleur de la flamme (1)."""
    mixed = tuple(round(y + (c - y) * warmth, 3) for y, c in zip(YELLOW, color))
    return flat_material(f"flamme_{mixed}", mixed, emission=4.0)
