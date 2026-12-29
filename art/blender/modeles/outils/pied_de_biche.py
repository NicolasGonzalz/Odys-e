"""Pied de biche : ouvrir les caisses et les portes coincées, et se défendre en ville.

Références : art/concepts/ambiances/zone-2-ville-engloutie.jpg et zone-4-site-des-portes-lieux.jpeg
(Les Hangars) : barre à six pans mangée de rouille, col de cygne en acier sombre au bout
fendu en griffe, longue poignée bandée de tissu clair.

Debout selon z, griffe en haut vers -x. Hauteur 0,76 m (un vrai pied de biche de démolition, tenu à deux mains si besoin).
"""
import math

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.shading import blotches, two_tone
from lowpoly.shapes import wedge
from lowpoly.tool_parts import grip, material

SOFT_DEG = 58  # objet rond : pans adoucis, arêtes vives gardées

ICON = True
VIEW = (0.2, -1.0, 0.2)
PREVIEW_ROTATION_DEG = (0, 22, 0)   # incliné comme en main sur le concept

PAINT = (0.50, 0.25, 0.16)
PAINT_DARK = (0.34, 0.17, 0.13)
STEEL = (0.30, 0.31, 0.35)
STEEL_DARK = (0.19, 0.20, 0.24)
RADIUS = 0.017
STEEL_FROM = 0.56   # la rouille s'arrête là, le col commence
SHAFT = 0.66        # longueur de la partie droite
HOOK = 0.066        # rayon du col de cygne
CURL = 200          # le col s'enroule un peu au-delà du demi-tour (degrés)


def _hook_point(degrees):
    angle = math.radians(degrees)
    return (-HOOK + HOOK * math.cos(angle), 0.0, SHAFT + HOOK * math.sin(angle))


def _path():
    """Ligne de la barre : pied biseauté, partie droite, col de cygne enroulé."""
    points = [(0.018, 0, -0.022), (0.006, 0, 0.0)]
    points += [(0, 0, z) for z in (0.06, 0.2, 0.34, 0.5, SHAFT)]
    return points + [_hook_point(CURL * step / 10) for step in range(1, 11)]


def _bar():
    """Barre à six pans, peinte, écaillée (métal) et rouillée."""
    points = [point for point in _path() if point[2] <= STEEL_FROM and point[0] >= 0] + [(0, 0, STEEL_FROM)]
    radii = [RADIUS * 0.45, RADIUS * 0.85] + [RADIUS] * (len(points) - 2)
    bar = tube("barre", points, radii, flat_material("pied_peinture", PAINT), sides=6)
    two_tone(bar, PAINT, PAINT_DARK, "pied_peinture", dark_side=(1.0, -0.3, 0.0), seed=2)
    blotches(bar, material("rouille"), count=5, radius=0.035, seed=4)
    return blotches(bar, flat_material("pied_acier", STEEL), count=4, radius=0.03, seed=3)


def _neck():
    """Le col de cygne : l'acier nu et sombre, avec des plaques de rouille."""
    points = [(0, 0, STEEL_FROM - 0.004)] + [point for point in _path() if point[2] > STEEL_FROM]
    neck = tube("col", points, [RADIUS * (1.08 - 0.12 * i / len(points)) for i in range(len(points))],
                flat_material("pied_acier", STEEL), sides=6)
    two_tone(neck, STEEL, STEEL_DARK, "pied_acier", dark_side=(1.0, -0.3, 0.0), seed=6)
    return blotches(neck, flat_material("pied_peinture", PAINT), count=5, radius=0.024, seed=9)


def _claw():
    """Griffe au bout du col : deux dents plates biseautées, séparées par une fente,
    dans le prolongement de la courbe. Métal mis à nu par l'usage."""
    angle = math.radians(CURL)
    tx, tz = -math.sin(angle), math.cos(angle)   # direction de la courbe à son bout
    tip = _hook_point(CURL)
    pitch = math.degrees(math.atan2(-tz, tx))
    worn = flat_material("pied_acier", STEEL)
    teeth = []
    for side in (-1, 1):
        tooth = wedge(f"griffe_{side}", 0.05, (0.01, 0.022), (0.008, 0.0035), worn,
                      location=(tip[0] - tx * 0.004, side * 0.0062, tip[2] - tz * 0.004),
                      rotation_deg=(0, pitch, 0))
        teeth.append(two_tone(tooth, (0.42, 0.42, 0.45), STEEL_DARK, "pied_griffe",
                              dark_side=(1, -0.3, 0), seed=side + 3))
    return teeth


def build():
    hand = grip("poignee", lambda z: 0.0, lambda z: RADIUS, 0.03, 0.32, seed=5, flatten=1.0)
    return [_bar(), _neck(), *_claw(), *hand]
