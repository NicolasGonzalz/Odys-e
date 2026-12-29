"""Ferme abandonnée, d'un seul tenant : le corps de logis (la maison du village, ruines/maison),
une grange de planches au toit de tôle à moitié arraché, un silo rouillé, des balles de foin
rondes, un enclos à la clôture cassée et un vieux tracteur.

Emprise ~40 × 30 m. La cour est au milieu ; l'entrée de la cour est du côté +x.
"""
import importlib.util
import math
import random
from pathlib import Path

from lowpoly.materials import flat_material
from lowpoly.shading import two_tone
from lowpoly.shapes import blob, box, cylinder, roughen

HOUSE = (-10.0, -8.0, 0.0)  # centre, cap (°) : la porte (+x) regarde la cour
BARN = (-6.0, 9.0)  # centre ; 14 × 9 m, la grande porte sur la face -y (vers la cour)
BARN_SIZE = (14.0, 9.0, 4.0)
SILO = (5.0, 12.0)
TRACTOR = (6.0, -2.0, 35.0)
PADDOCK = (12.0, -11.0, 14.0, 9.0)  # centre x, y, longueur, largeur
WOOD_LIGHT, WOOD_DARK = (0.50, 0.36, 0.22), (0.30, 0.21, 0.13)


def build():
    return [*_house(), *_barn(), *_silo(), *_bales(), *_paddock(), *_tractor()]


# --- Logis ------------------------------------------------------------------------------------

def _house():
    """La maison du village, déplacée dans la cour."""
    path = Path(__file__).with_name("maison.py")
    spec = importlib.util.spec_from_file_location("maison_ferme", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    x, y, yaw = HOUSE
    turn = math.radians(yaw)
    parts = module.build()
    for obj in parts:
        ox, oy, oz = obj.location
        obj.location = (x + ox * math.cos(turn) - oy * math.sin(turn), y + ox * math.sin(turn) + oy * math.cos(turn), oz)
        obj.rotation_euler.z += turn
    return parts


# --- Grange -----------------------------------------------------------------------------------

def _barn():
    """Murs de planches verticales sur trois côtés et deux pans de part et d'autre de la grande
    porte ; charpente ; toit de tôle dont le pan -y n'a plus que quelques plaques."""
    x0, y0 = BARN
    lx, ly, h = BARN_SIZE
    parts = []
    rng = random.Random(3)
    for i in range(int(lx / 0.5)):  # mur du fond (+y) et façade (-y) autour de la porte
        x = x0 - lx / 2 + 0.25 + i * 0.5
        parts.append(_plank(f"fond_{i}", (0.48, 0.12, h + rng.uniform(-0.2, 0.0)), (x, y0 + ly / 2, 0), i))
        if abs(x - x0) > 2.6:
            parts.append(_plank(f"facade_{i}", (0.48, 0.12, h), (x, y0 - ly / 2, 0), 50 + i))
    for side in (-1, 1):
        for i in range(int(ly / 0.5)):
            y = y0 - ly / 2 + 0.25 + i * 0.5
            if side == 1 and 3 <= i <= 5:
                continue  # planches tombées
            parts.append(_plank(f"pignon_{side}_{i}", (0.12, 0.48, h), (x0 + side * lx / 2, y, 0), 100 + i))
    parts += _barn_roof()
    return parts


def _plank(name, size, foot, seed):
    x, y, z = foot
    piece = roughen(box(name, size, flat_material("bois"), location=(x, y, z + size[2] / 2)), 0.01, seed=seed)
    return two_tone(piece, WOOD_LIGHT, WOOD_DARK, "grange", dark_side=(0.2, 0.4, -1.0), threshold=0.1,
                    spread=0.1, seed=seed)


def _barn_roof():
    x0, y0 = BARN
    lx, ly, h = BARN_SIZE
    pitch = 28
    run = ly / 2 + 0.4
    slope = run / math.cos(math.radians(pitch))
    z = h + run * math.tan(math.radians(pitch)) / 2
    metal = flat_material("tole", (0.46, 0.44, 0.40))
    rust = flat_material("tole_rouille", (0.52, 0.30, 0.17))
    beam = flat_material("bois_sombre")
    parts = [box("toit_plein", (lx + 0.6, slope, 0.06), metal, location=(x0, y0 + run / 2, z),
                 rotation_deg=(-pitch, 0, 0)),
             box("faitage", (lx + 0.6, 0.2, 0.2), beam, location=(x0, y0, h + run * math.tan(math.radians(pitch))))]
    for k in range(7):  # pan -y : quelques plaques restent, les chevrons sont à nu
        x = x0 - lx / 2 + 1.0 + k * (lx - 2.0) / 6
        parts.append(box(f"chevron_{k}", (0.15, slope, 0.15), beam, location=(x, y0 - run / 2, z - 0.1),
                         rotation_deg=(pitch, 0, 0)))
        if k in (0, 1, 5):
            parts.append(box(f"plaque_{k}", (2.0, slope * 0.8, 0.05), rust if k == 5 else metal,
                             location=(x + 0.9, y0 - run / 2 + 0.3, z + 0.05), rotation_deg=(pitch, 0, 0)))
    parts.append(box("plaque_tombee", (2.0, 3.0, 0.05), rust, location=(x0 + 2.5, y0 - ly / 2 - 2.0, 0.3),
                     rotation_deg=(8, 4, 30)))
    return parts


# --- Silo, foin, enclos, tracteur -------------------------------------------------------------

def _silo():
    x, y = SILO
    metal = flat_material("silo", (0.66, 0.66, 0.62))
    rust = flat_material("rouille")
    body = cylinder("silo", 1.6, 9.0, metal, vertices=12, location=(x, y, 4.5))
    parts = [two_tone(body, (0.68, 0.67, 0.62), (0.52, 0.32, 0.20), "silo_rouille", dark_side=(0, 0, -1),
                      threshold=0.0, spread=0.15, seed=4),
             cylinder("silo_toit", 1.7, 1.0, metal, vertices=12, location=(x, y, 9.5), radius_top=0.3)]
    for k in range(4):
        parts.append(cylinder(f"silo_cercle_{k}", 1.64, 0.08, rust, vertices=12, location=(x, y, 1.5 + 2.0 * k)))
    for k in range(12):  # échelle
        parts.append(box(f"barreau_{k}", (0.05, 0.4, 0.04), rust, location=(x - 1.65, y, 0.6 + 0.7 * k)))
    return parts


def _bales():
    """Balles de foin rondes, dans la cour et sous la grange, une défaite."""
    hay = flat_material("foin", (0.72, 0.60, 0.32))
    spots = [(-2.0, 7.0, 0), (-4.0, 7.5, 0), (-3.0, 7.2, 1.3), (2.0, 3.0, 0), (1.0, 4.5, 0)]
    parts = [cylinder(f"balle_{i}", 0.75, 1.2, hay, vertices=10, location=(x, y, z + 0.75),
                      rotation_deg=(90, 0, 15 * i)) for i, (x, y, z) in enumerate(spots)]
    parts.append(blob("foin_epars", 1.0, hay, scale=(1.8, 1.2, 0.3), location=(3.0, 2.0, 0.1)))
    return parts


def _paddock():
    """Enclos : piquets et deux lisses, une travée tombée, la barrière ouverte."""
    wood = flat_material("bois_sombre")
    cx, cy, lx, ly = PADDOCK
    parts = []
    corners = [(cx - lx / 2, cy - ly / 2), (cx + lx / 2, cy - ly / 2), (cx + lx / 2, cy + ly / 2), (cx - lx / 2, cy + ly / 2)]
    for side in range(4):
        (ax, ay), (bx, by) = corners[side], corners[(side + 1) % 4]
        length = math.hypot(bx - ax, by - ay)
        angle = math.degrees(math.atan2(by - ay, bx - ax))
        posts = int(length / 2.5)
        for k in range(posts + 1):
            t = k / posts
            parts.append(box(f"piquet_{side}_{k}", (0.14, 0.14, 1.3), wood, location=(ax + (bx - ax) * t, ay + (by - ay) * t, 0.55)))
        for rail, z in enumerate((0.55, 1.0)):
            if side == 2 and rail == 1:
                continue  # lisse tombée
            mx, my = (ax + bx) / 2, (ay + by) / 2
            parts.append(box(f"lisse_{side}_{rail}", (length, 0.08, 0.1), wood, location=(mx, my, z),
                             rotation_deg=(0, 0, angle)))
    parts.append(box("lisse_tombee", (lx * 0.8, 0.08, 0.1), wood, location=(cx, cy + ly / 2 + 0.4, 0.05),
                     rotation_deg=(0, 0, 4)))
    return parts


def _tractor():
    """Tracteur rouillé : capot, cabine ouverte, grosses roues arrière, une roue avant à plat."""
    x, y, yaw = TRACTOR
    red = flat_material("tracteur", (0.55, 0.20, 0.14))
    rubber = flat_material("pneu", (0.10, 0.10, 0.10))
    dark = flat_material("metal_sombre")
    turn = math.radians(yaw)

    def at(dx, dy, z):
        return (x + dx * math.cos(turn) - dy * math.sin(turn), y + dx * math.sin(turn) + dy * math.cos(turn), z)

    parts = [box("capot", (2.0, 0.9, 0.9), red, location=at(0.9, 0, 1.15), rotation_deg=(0, 0, yaw)),
             box("chassis", (3.2, 0.7, 0.4), dark, location=at(0.3, 0, 0.6), rotation_deg=(0, 0, yaw)),
             box("siege", (0.6, 0.6, 0.6), dark, location=at(-0.9, 0, 1.4), rotation_deg=(0, 0, yaw)),
             box("garde_boue", (1.4, 2.2, 0.1), red, location=at(-0.9, 0, 1.75), rotation_deg=(0, 0, yaw)),
             cylinder("echappement", 0.06, 1.4, dark, vertices=6, location=at(1.5, 0.3, 2.1))]
    for side in (-1, 1):
        parts.append(cylinder(f"roue_ar_{side}", 0.85, 0.5, rubber, vertices=12, location=at(-0.9, side * 0.95, 0.85),
                              rotation_deg=(90, 0, yaw)))
        flat = side == 1
        parts.append(cylinder(f"roue_av_{side}", 0.45, 0.3, rubber, vertices=10,
                              location=at(1.6, side * 0.7, 0.3 if flat else 0.45), rotation_deg=(90 + (10 if flat else 0), 0, yaw)))
    return [_rusty(p, i) for i, p in enumerate(parts)]


def _rusty(piece, seed):
    color = piece.active_material.diffuse_color[:3]
    light = tuple(min(1.0, c ** (1 / 2.2)) for c in color)
    return two_tone(piece, light, (0.42, 0.24, 0.13), f"tracteur_{seed}", dark_side=(0, 0, 1), threshold=0.5,
                    spread=0.15, seed=seed)
