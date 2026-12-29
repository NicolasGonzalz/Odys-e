"""Ce que Gaïa a fait du bunker : racines, mousse pendante, champignons lumineux en étages, œufs qui luisent (Flore & Gaïa)."""
import math

from mathutils import Vector

from ..foliage import leaf_cards, shade_at, shades
from ..organic import tube
from ..shapes import blob, cylinder


def root(name, points, thick, material, rng):
    """Une racine noueuse qui ondule d'un point à l'autre et s'amincit vers son bout."""
    path = [Vector(p) for p in points]
    path = [path[0], *path, path[-1]]
    fine = []
    for a, b, c, d in zip(path, path[1:], path[2:], path[3:]):                  # courbe de Catmull-Rom
        for k in range(5):
            t = k / 5
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    fine = [p + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 0.6))) * thick * 0.3 for p in fine] + [path[-1]]
    radii = [thick * (1 - 0.7 * k / (len(fine) - 1)) * rng.uniform(0.85, 1.2) for k in range(len(fine))]
    return tube(name, [tuple(p) for p in fine], radii, material, sides=7)


def shelf_fungus(name, at, outward, tall, colors, rng):
    """Des chapeaux plats en étages contre une paroi, turquoise ou violets."""
    glow, parts = colors[rng.choice(("gaia", "azure", "violet"))], []
    away = Vector(outward).normalized()
    for k in range(rng.randrange(3, 6)):
        wide = rng.uniform(0.22, 0.5) * (1 - 0.1 * k)
        center = Vector(at) + away * wide * 0.45 + Vector((0, 0, k * tall / 4)) + away.cross(Vector((0, 0, 1))) * rng.uniform(-0.25, 0.25)
        parts.append(cylinder(f"{name}_{k}", wide, 0.1, glow, vertices=9, location=tuple(center), radius_top=wide * 0.45))
    return parts


def toadstool(name, x, y, z, tall, colors, rng):
    glow = colors[rng.choice(("gaia", "gaia", "violet"))]
    lean = rng.uniform(-0.12, 0.12)
    return [tube(f"{name}_pied", [(x, y, z - 0.05), (x + lean, y, z + tall)], [tall * 0.13, tall * 0.08], colors["paper"], sides=5),
            cylinder(f"{name}_chapeau", tall * 0.42, tall * 0.42, glow, vertices=8, location=(x + lean, y, z + tall * 1.1), radius_top=tall * 0.08)]


def egg(name, x, y, z, high, colors, rng):
    """Un œuf de Gaïa, pris dans un filet de racines."""
    parts = [blob(name, high / 2, colors["gaia"], subdivisions=2, scale=(0.72, 0.72, 1.0), location=(x, y, z + high * 0.46))]
    for k in range(6):
        turn = math.tau * k / 6 + rng.uniform(-0.2, 0.2)
        points = [(x + math.cos(turn + 0.5 * t) * high * 0.38 * math.sin(math.pi * (0.12 + 0.8 * t)), y + math.sin(turn + 0.5 * t) * high * 0.38 * math.sin(math.pi * (0.12 + 0.8 * t)), z + high * 0.98 * t) for t in (0, 0.25, 0.5, 0.75, 1)]
        parts.append(tube(f"{name}_filet_{k}", points, [high * 0.035] * 5, colors["bark"], sides=4))
    return parts


def ivy(name, clumps, rng):
    """Des touffes de lierre pendantes : [(point d'accroche, direction du mur, demi-largeur, chute, feuilles)], en un seul objet."""
    greens, cards = shades("lierre_froid", (0.13, 0.27, 0.10), (0.40, 0.58, 0.20)), []
    for at, normal, spread, fall_m, count in clumps:
        away = Vector(normal)
        along = away.cross(Vector((0, 0, 1)))
        for _ in range(count):
            fall = rng.random() ** 1.6
            base = Vector(at) + along * max(-1.7, min(1.7, rng.gauss(0, 1))) * spread * (1 - 0.75 * fall) + away * rng.uniform(0.02, 0.25) - Vector((0, 0, fall * fall_m))
            size = rng.uniform(0.24, 0.45)
            tip = base + (away * 0.25 + along * rng.uniform(-0.5, 0.5) - Vector((0, 0, 1))).normalized() * size
            cards.append({"base": base, "tip": tip, "width": size * 0.45, "normal": (away + Vector((0, 0, 0.3))).normalized(), "widest": 0.3, "shade": shade_at(rng.uniform(0.2, 0.95) * (1 - 0.3 * fall), len(greens))})
    return leaf_cards(name, cards, greens)
