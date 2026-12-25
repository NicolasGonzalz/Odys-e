"""Station-service abandonnée au bord de la route : dalle de béton fendue, auvent sur quatre
poteaux dont un coin s'est effondré, deux îlots de pompes décolorées, la boutique aux vitrines
crevées et son enseigne, le totem des prix penché, des pneus en tas et des herbes dans les fentes.

Emprise ~26 × 18 m. La route est du côté +x (les pompes et l'auvent), la boutique au fond (-x).
"""
import math
import random

from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.rock import rock
from lowpoly.shading import two_tone
from lowpoly.shapes import blob, box, cylinder, roughen

SLAB = (26.0, 18.0, 0.12)
SHOP = (-7.5, 0.0)  # centre de la boutique
SHOP_SIZE = (8.0, 11.0, 3.6)  # x, y, hauteur
CANOPY = (4.0, 0.0, 4.8)  # centre du toit de l'auvent, hauteur du dessous
CANOPY_SIZE = (10.0, 12.0)
RED, WHITE = (0.62, 0.17, 0.13), (0.82, 0.80, 0.74)


def build():
    return [*_slab(), *_shop(), *_canopy(), *_pumps(), *_totem(), *_junk(), *_weeds()]


# --- Sol --------------------------------------------------------------------------------------

def _slab():
    """Dalle de béton, fentes sombres en travers, plaques soulevées."""
    concrete = flat_material("beton_station", (0.58, 0.57, 0.53))
    crack = flat_material("fente", (0.20, 0.19, 0.17))
    rng = random.Random(3)
    parts = [box("dalle", SLAB, concrete, location=(0, 0, SLAB[2] / 2))]
    for i in range(9):
        length = rng.uniform(2.0, 6.0)
        parts.append(box(f"fente_{i}", (length, 0.08, 0.02), crack,
                         location=(rng.uniform(-11, 11), rng.uniform(-8, 8), SLAB[2] + 0.005),
                         rotation_deg=(0, 0, rng.uniform(0, 180))))
    for i in range(3):
        parts.append(box(f"plaque_{i}", (rng.uniform(1.2, 2.0), rng.uniform(1.0, 1.6), 0.12), concrete,
                         location=(rng.uniform(-2, 10), rng.uniform(-8, 8), SLAB[2] + 0.1),
                         rotation_deg=(rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(0, 90))))
    return parts


# --- Boutique ---------------------------------------------------------------------------------

def _shop():
    """Murs crépis, vitrine crevée et porte sur la face +x, toit plat à acrotère, bandeau rouge."""
    plaster = flat_material("crepi_station", (0.78, 0.76, 0.70))
    dark = flat_material("interieur", (0.06, 0.05, 0.05))
    x0, y0 = SHOP
    lx, ly, h = SHOP_SIZE
    front = x0 + lx / 2
    parts = [_worn(box("mur_fond", (0.3, ly, h), plaster, location=(x0 - lx / 2 + 0.15, y0, h / 2)), 1),
             _worn(box("mur_gauche", (lx, 0.3, h), plaster, location=(x0, y0 - ly / 2 + 0.15, h / 2)), 2),
             _worn(box("mur_droit", (lx, 0.3, h), plaster, location=(x0, y0 + ly / 2 - 0.15, h / 2)), 3),
             box("noir", (lx - 0.6, ly - 0.6, 0.05), dark, location=(x0, y0, 0.15)),
             box("fond_noir", (0.05, ly - 0.6, h - 0.2), dark, location=(x0 - lx / 2 + 0.32, y0, h / 2))]
    # Face avant : allège sous la vitrine, montants, porte ouverte au milieu, linteau.
    parts.append(box("allege", (0.3, ly, 0.9), plaster, location=(front - 0.15, y0, 0.45 + 0.12)))
    for y in (-ly / 2 + 0.2, -1.6, -0.6, 0.6, 1.6, ly / 2 - 0.2):
        parts.append(box(f"montant_{y:+.1f}", (0.32, 0.18, h), flat_material("metal_sombre"),
                         location=(front - 0.15, y0 + y, h / 2)))
    parts.append(box("linteau", (0.32, ly, 0.8), plaster, location=(front - 0.15, y0, h - 0.4)))
    parts.append(box("porte_vide", (0.31, 1.15, 1.0), dark, location=(front - 0.15, y0, 0.6)))
    parts += _roof(plaster, front)
    parts += _vitrine_shards(front)
    return parts


def _roof(plaster, front):
    x0, y0 = SHOP
    lx, ly, h = SHOP_SIZE
    red = flat_material("rouge_station", RED)
    white = flat_material("blanc_station", WHITE)
    return [box("toit", (lx + 0.4, ly + 0.4, 0.3), plaster, location=(x0, y0, h + 0.15)),
            box("acrotere", (lx + 0.5, ly + 0.5, 0.35), white, location=(x0, y0, h + 0.47)),
            box("toit_creux", (lx - 0.2, ly - 0.2, 0.36), flat_material("toit_goudron", (0.22, 0.21, 0.20)),
                location=(x0, y0, h + 0.5)),
            box("bandeau", (0.08, ly + 0.5, 0.45), red, location=(front + 0.27, y0, h + 0.1)),
            box("enseigne", (0.3, 4.2, 1.1), white, location=(x0 + lx / 2 - 0.6, y0, h + 1.2)),
            box("enseigne_lettres", (0.05, 3.6, 0.5), red, location=(x0 + lx / 2 - 0.43, y0, h + 1.2)),
            box("enseigne_pied", (0.2, 3.0, 0.4), flat_material("metal_sombre"),
                location=(x0 + lx / 2 - 0.6, y0, h + 0.55))]


def _vitrine_shards(front):
    """Restes de vitrine au pied de la façade."""
    glass = flat_material("verre", (0.55, 0.66, 0.66))
    rng = random.Random(5)
    return [box(f"eclat_{i}", (rng.uniform(0.15, 0.4), rng.uniform(0.1, 0.3), 0.02), glass,
                location=(front + rng.uniform(0.2, 1.4), rng.uniform(-5, 5), SLAB[2] + 0.02),
                rotation_deg=(0, 0, rng.uniform(0, 180))) for i in range(10)]


# --- Auvent -----------------------------------------------------------------------------------

def _canopy():
    """Toit plat sur quatre poteaux ; le poteau du coin (+x, +y) a cédé, ce coin pend jusqu'au sol."""
    x, y, z = CANOPY
    lx, ly = CANOPY_SIZE
    white = flat_material("blanc_station", WHITE)
    red = flat_material("rouge_station", RED)
    steel = flat_material("metal")
    parts = []
    for sx, sy in ((-1, -1), (1, -1), (-1, 1)):
        parts.append(_worn(box(f"poteau_{sx}_{sy}", (0.45, 0.45, z), steel,
                               location=(x + sx * (lx / 2 - 1.2), y + sy * (ly / 2 - 1.5), z / 2)), 7))
    half = ly / 2
    parts += [box("auvent_tenu", (lx, half, 0.7), white, location=(x, y - half / 2, z + 0.35)),
              box("bandeau_tenu", (lx + 0.1, half + 0.05, 0.3), red, location=(x, y - half / 2 - 0.03, z + 0.35))]
    # La moitié +y a basculé autour de son bord intérieur (y = 0) : le bord extérieur touche le sol.
    drop = math.atan2(z, half)
    middle = (x + 0.3, y + half / 2 * math.cos(drop), z / 2 + 0.35)
    tilt = -math.degrees(drop)
    parts += [box("auvent_tombe", (lx * 0.95, half, 0.7), white, location=middle, rotation_deg=(tilt, 0, 2)),
              box("bandeau_tombe", (lx * 0.95 + 0.1, half + 0.05, 0.3), red, location=middle,
                  rotation_deg=(tilt, 0, 2)),
              box("poteau_casse", (0.45, 0.45, z * 0.8), steel,
                  location=(x + lx / 2 + 0.8, y + half - 0.5, 0.35), rotation_deg=(0, 88, 20)),
              box("souche_poteau", (0.45, 0.45, 0.6), steel,
                  location=(x + lx / 2 - 1.2, y + half - 1.5, 0.3))]
    return parts


def _pumps():
    """Deux îlots, deux pompes chacun : bordure, corps blanc et rouge, écran mort, pistolet."""
    curb = flat_material("bordure", (0.68, 0.66, 0.60))
    parts = []
    for row, y in enumerate((-3.0, 2.2)):
        x = CANOPY[0]
        parts.append(box(f"ilot_{row}", (5.0, 1.1, 0.25), curb, location=(x, y, SLAB[2] + 0.12)))
        for k, dx in enumerate((-1.4, 1.4)):
            parts += _pump(f"pompe_{row}_{k}", (x + dx, y, SLAB[2] + 0.25), fallen=(row == 1 and k == 1))
    return parts


def _pump(name, at, fallen=False):
    x, y, z = at
    white = flat_material("blanc_station", WHITE)
    red = flat_material("rouge_station", RED)
    dark = flat_material("metal_sombre")
    rotation = (0, 80, 30) if fallen else (0, 0, 0)
    base = (x + (1.1 if fallen else 0), y + (0.6 if fallen else 0), z + (0.25 if fallen else 0.85))
    body = box(f"{name}_corps", (0.55, 0.85, 1.7), white, location=base, rotation_deg=rotation)
    parts = [_worn(body, hash(name) % 50)]
    if fallen:
        return parts
    parts += [box(f"{name}_tete", (0.6, 0.9, 0.35), red, location=(x, y, z + 1.85)),
              box(f"{name}_ecran", (0.57, 0.45, 0.25), dark, location=(x, y, z + 1.3)),
              tube(f"{name}_tuyau", [(x + 0.3, y + 0.35, z + 1.2), (x + 0.65, y + 0.45, z + 0.4),
                                     (x + 0.45, y + 0.5, z + 0.05)], [0.03, 0.03, 0.03], dark, sides=4)]
    return parts


# --- Totem, débris ----------------------------------------------------------------------------

def _totem():
    """Totem des prix au coin de la route, penché, panneaux délavés."""
    steel = flat_material("metal")
    white = flat_material("blanc_station", WHITE)
    red = flat_material("rouge_station", RED)
    x, y = 11.5, -7.5
    lean = (6, -4, 0)
    return [box("totem_pied", (0.35, 0.35, 6.0), steel, location=(x, y, 3.0), rotation_deg=lean),
            box("totem_panneau", (0.3, 1.8, 2.2), white, location=(x + 0.02, y - 0.3, 6.2), rotation_deg=lean),
            box("totem_logo", (0.32, 1.5, 0.7), red, location=(x + 0.04, y - 0.36, 6.8), rotation_deg=lean),
            *[box(f"totem_prix_{i}", (0.32, 1.4, 0.22), flat_material("metal_sombre"),
                  location=(x + 0.05, y - 0.27, 5.9 - 0.35 * i), rotation_deg=lean) for i in range(3)]]


def _junk():
    """Pneus en tas contre la boutique, gravats, un chariot de pneus renversé."""
    rubber = flat_material("pneu", (0.10, 0.10, 0.10))
    rubble = flat_material("gravats", (0.55, 0.53, 0.49))
    x0, y0 = SHOP
    parts = []
    for i in range(5):
        parts.append(cylinder(f"pneu_{i}", 0.38, 0.24, rubber, vertices=10,
                              location=(x0 + 4.6, y0 - 4.2 + (0.25 if i > 2 else 0), SLAB[2] + 0.12 + 0.24 * (i % 3)),
                              rotation_deg=(0, 0, 0) if i < 3 else (70, 0, 30)))
    rng = random.Random(9)
    for i in range(7):
        piece = rock(f"gravat_{i}", (rng.uniform(0.3, 0.7), rng.uniform(0.3, 0.6), rng.uniform(0.15, 0.3)),
                     rubble, count=9, base=0.9, seed=i)
        piece.location = (rng.uniform(5, 10), rng.uniform(3, 7), SLAB[2])
        parts.append(piece)
    return parts


def _weeds():
    """Touffes d'herbe et un jeune arbuste qui sortent des fentes et du pied des murs."""
    grass = flat_material("herbe_fente", (0.36, 0.52, 0.22))
    rng = random.Random(13)
    parts = [blob(f"touffe_{i}", rng.uniform(0.2, 0.45), grass, scale=(1, 1, 0.7),
                  location=(rng.uniform(-12, 12), rng.uniform(-8.5, 8.5), SLAB[2] + 0.05)) for i in range(18)]
    parts.append(blob("arbuste", 0.9, flat_material("feuilles_arbuste", (0.30, 0.45, 0.20)), subdivisions=1,
                      scale=(1, 1, 1.3), location=(SHOP[0] + 4.6, SHOP[1] + 4.8, 1.0)))
    return parts


def _worn(piece, seed):
    """Peinture claire en haut, sale et sombre vers le bas."""
    color = piece.active_material.diffuse_color[:3]
    light = tuple(min(1.0, c ** (1 / 2.2)) for c in color)
    dark = tuple(c * 0.6 for c in light)
    return two_tone(piece, light, dark, f"usure_{seed}", dark_side=(0.0, 0.0, -1.0), threshold=0.3,
                    spread=0.2, seed=seed)
