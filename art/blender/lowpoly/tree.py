"""Arbres : tronc cannelé posé sur ses racines, branches qui fourchent et se voient sous la couronne,
feuillage en étages fait de touffes de feuilles (lowpoly/foliage.py), avec du ciel entre elles. Chaque
arbre (chêne, pommier…) donne ses proportions dans un `TreeShape` ; la graine fait varier le reste.

Budget : 4 000 à 6 000 triangles de près ; le jeu enlève des feuilles avec la distance.
"""
import math
import random
from dataclasses import dataclass

from mathutils import Vector

from .bark import bark_materials, bark_tube, curve_point
from .foliage import clump, leaf_cards, shade_at, shades


@dataclass
class TreeShape:
    height: float            # sommet de la couronne (m)
    trunk_radius: float      # au-dessus de l'évasement
    crown_base: float        # hauteur où partent les branches (m)
    crown_radius: float      # demi-largeur de la couronne (m)
    branches: int = 6
    clump_radius: tuple = (0.9, 1.4)
    clump_flat: float = 0.62  # aplatissement des touffes : des étages, pas des boules
    leaf: float = 0.42       # longueur d'une feuille (m)
    density: float = 6.0     # feuilles par m² de touffe
    lean: float = 0.25       # inclinaison du tronc au sommet (m)
    bark: tuple = (0.36, 0.25, 0.17)
    leaves_light: tuple = (0.52, 0.68, 0.24)
    leaves_dark: tuple = (0.10, 0.24, 0.11)


def leafy_tree(shape, seed=0):
    """Toutes les pièces de l'arbre, et les centres des touffes (pour y accrocher des fruits)."""
    rng = random.Random(seed)
    bark = bark_materials("ecorce", shape.bark)
    trunk_line = _trunk_line(shape, rng)
    limbs = _limbs(shape, trunk_line, rng)
    wood = [_trunk(shape, trunk_line, bark, seed), *_roots(shape, bark, rng)]
    for i, (points, radius) in enumerate(limbs):
        wood.append(bark_tube(f"branche_{i}", points, [radius, radius * 0.72, radius * 0.25], bark,
                              sides=6, rings=5, ridges=2, ridge=0.08, seed=i))

    greens = shades("feuillage", shape.leaves_dark, shape.leaves_light)
    centers = _clump_centers(shape, trunk_line, limbs, rng)
    crown = []
    for i, center in enumerate(centers):
        crown += _tree_clump(f"touffe_{i}", center, shape, greens, rng)
    return [*wood, *crown], centers


def _trunk_line(shape, rng):
    """Ligne du tronc : un S léger, du sol jusqu'au cœur de la couronne."""
    angle = rng.uniform(0, 2 * math.pi)
    lean = Vector((math.cos(angle), math.sin(angle), 0)) * shape.lean
    top = shape.crown_base + (shape.height - shape.crown_base) * 0.62
    heights = [-0.35, 0.25, shape.crown_base * 0.55, shape.crown_base, top]
    return [lean * k + Vector((0, 0, z)) for k, z in zip((0, 0, 0.7, 0.5, 1.2), heights)]


def _trunk(shape, line, bark, seed):
    r = shape.trunk_radius
    return bark_tube("tronc", line, [r * 1.75, r * 1.35, r, r * 0.88, r * 0.32], bark, sides=12, rings=13,
                     ridges=5, ridge=0.09, seed=seed, mossy=1.3)


def _roots(shape, bark, rng):
    """Racines en contrefort : elles sortent du tronc, courent au sol et y plongent."""
    r = shape.trunk_radius
    count = rng.choice((5, 6))
    roots = []
    for i in range(count):
        a = 2 * math.pi * i / count + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        bend = Vector((-out.y, out.x, 0)) * rng.uniform(-0.8, 0.8) * r
        reach = rng.uniform(3.0, 4.2) * r
        points = [out * r * 0.5 + Vector((0, 0, r * 2.4)), out * r * 1.5 + Vector((0, 0, r * 0.55)),
                  out * reach * 0.7 + bend + Vector((0, 0, r * 0.12)), out * reach + bend * 1.6 + Vector((0, 0, -0.35))]
        roots.append(bark_tube(f"racine_{i}", points, [r * 0.55, r * 0.50, r * 0.34, r * 0.12], bark, sides=6,
                               rings=6, ridges=2, ridge=0.08, seed=i, mossy=0.35))
    return roots


def _limbs(shape, trunk_line, rng):
    """Branches maîtresses, chacune avec une fourche : [(points, rayon à la base)…]."""
    limbs = []
    for i in range(shape.branches):
        t = 0.70 + 0.27 * (i / max(1, shape.branches - 1))  # les basses s'écartent, les hautes montent
        start = curve_point(trunk_line, t)
        a = i * 2.4 + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        low = 1 - (t - 0.70) / 0.27
        reach = shape.crown_radius * (0.42 + 0.36 * low) * rng.uniform(0.9, 1.1)
        rise = (shape.height - shape.crown_base) * (0.16 + 0.14 * (1 - low))
        end = start + out * reach + Vector((0, 0, rise))
        bend = start + out * reach * 0.5 + Vector((0, 0, rise * 0.30))
        radius = shape.trunk_radius * (0.36 + 0.14 * low)
        limbs.append(([start, bend, end], radius))
        turn = 0.75 * rng.choice((-1, 1))
        fork = Vector((math.cos(a + turn), math.sin(a + turn), 0)) * reach * 0.55 + Vector((0, 0, rise * 0.75))
        limbs.append(([bend, bend + fork * 0.5 + Vector((0, 0, 0.1)), bend + fork], radius * 0.6))
    return limbs


def _clump_centers(shape, trunk_line, limbs, rng):
    """Une touffe au bout de chaque branche, et le sommet."""
    centers = [points[-1] + Vector((0, 0, 0.15)) for points, _ in limbs]
    top = trunk_line[-1]
    room = shape.height - top.z - shape.clump_radius[1] * shape.clump_flat
    centers.append(top + Vector((0, 0, room)))
    for i in range(3):  # épaules sous le sommet
        a = 2.1 * i + rng.uniform(0, 1)
        centers.append(top + Vector((math.cos(a), math.sin(a), 0)) * shape.crown_radius * 0.34 + Vector((0, 0, room * 0.35)))
    return centers


def _tree_clump(name, center, shape, greens, rng):
    radius = rng.uniform(*shape.clump_radius)
    height = (center.z - shape.crown_base) / (shape.height - shape.crown_base)
    radii = (radius * rng.uniform(0.95, 1.15), radius * rng.uniform(0.95, 1.15), radius * shape.clump_flat)
    return clump(name, center, radii, greens, rng, leaf=shape.leaf, density=shape.density,
                 height_light=min(1.0, max(0.0, height)))


# --- Conifères -------------------------------------------------------------------------------

@dataclass
class ConiferShape:
    height: float
    radius: float            # demi-largeur de l'étage du bas (m)
    base: float = 1.0        # hauteur des premières branches (m)
    tiers: int = 9
    trunk_radius: float = 0.2
    needles_light: tuple = (0.27, 0.50, 0.24)
    needles_dark: tuple = (0.05, 0.15, 0.10)
    bark: tuple = (0.28, 0.19, 0.13)


def conifer(shape, seed=0, snow=None):
    """Sapin : des étages de branches qui retombent, chacune garnie d'aiguilles en éventail.
    `snow` : couleur de la neige posée sur les branches (sapin de montagne)."""
    rng = random.Random(seed)
    bark = bark_materials("ecorce_sapin", shape.bark)
    trunk = bark_tube("tronc", [Vector((0, 0, -0.35)), Vector((0, 0, 0.3)), Vector((0.05, 0, shape.height * 0.5)),
                                Vector((0, 0, shape.height * 0.92))],
                      [shape.trunk_radius * k for k in (1.7, 1.15, 0.7, 0.1)], bark, sides=9, rings=9, ridges=4,
                      seed=seed, mossy=0.8)
    greens = shades("aiguilles", shape.needles_dark, shape.needles_light)
    if snow is not None:
        greens = [*greens[:4], *shades("neige", tuple(c * 0.86 for c in snow), snow, 3)]
    cards = []
    for i in range(shape.tiers):
        cards += _tier(shape, i / (shape.tiers - 1), rng, len(greens), snow is not None)
    return [trunk, leaf_cards("aiguilles", cards, greens)]


def _tier(shape, up, rng, count, snowy):
    """Un étage : des branches en étoile, plus courtes et plus relevées vers le sommet."""
    z = shape.base + (shape.height * 0.93 - shape.base) * up ** 0.80
    reach = shape.radius * (1 - up) ** 0.85 + 0.30
    branches = max(5, round(11 - 5 * up))
    turn = rng.uniform(0, 6.28)
    cards = []
    for k in range(branches):
        a = turn + 2 * math.pi * k / branches + rng.uniform(-0.12, 0.12)
        cards += _bough(Vector((0, 0, z + rng.uniform(-0.10, 0.10))), a, reach * rng.uniform(0.85, 1.12), up, rng,
                        count, snowy)
    return cards


def _bough(start, angle, reach, up, rng, count, snowy):
    """Une branche : une arête centrale qui retombe, et des rameaux de chaque côté."""
    out = Vector((math.cos(angle), math.sin(angle), 0))
    side = Vector((-out.y, out.x, 0))
    droop = reach * (0.42 - 1.15 * up * up)
    line = [start + out * reach * t + Vector((0, 0, 0.10 * reach * math.sin(math.pi * t) - droop * t * t))
            for t in (0.04, 0.35, 0.68, 1.0)]
    normal = (out * 0.45 + Vector((0, 0, 1))).normalized()
    cards = []
    twigs = 4 if reach > 0.9 else 3
    for k in range(twigs):
        t = (k + 0.35) / twigs
        base = curve_point(line, t)
        length = reach * (0.52 - 0.22 * t) * rng.uniform(0.9, 1.15) + 0.10
        for s in (-1, 1):
            tip = base + (out * 0.85 + side * s * 0.80) * length + Vector((0, 0, -0.30 * length))
            light = 0.18 + 0.50 * t + 0.15 * up + rng.uniform(-0.10, 0.10)
            cards.append(_needles(base, tip, length * 0.30, (normal + side * s * 0.35).normalized(), light, count))
    light = (0.95 if snowy else 0.72) + rng.uniform(-0.12, 0.10)
    cards.append(_needles(line[0], line[2], reach * 0.17, normal, 0.9 if snowy else 0.40, count))
    cards.append(_needles(line[1], line[3] + (line[3] - line[2]) * 0.25, reach * 0.17, normal, light, count))
    return cards


def _needles(base, tip, width, normal, light, count):
    return {"base": base, "tip": tip, "width": width, "normal": normal, "shade": shade_at(light, count)}
