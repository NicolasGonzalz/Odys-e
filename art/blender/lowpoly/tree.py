"""Feuillus low-poly : tronc courbe évasé au pied, racines, branches maîtresses, et une couronne
faite de nombreuses touffes à facettes (pas quelques grosses boules), plus sombres dessous et vers
l'intérieur, plus claires au soleil. Chaque arbre (chêne, pommier…) donne ses proportions dans un
`TreeShape` ; la graine fait varier tout le reste.

Budget : ~500 à 800 triangles par arbre (des milliers sur la carte).
"""
import math
import random
from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Vector

from .materials import flat_material
from .organic import tube
from .shading import cover_top, two_tone
from .shapes import blob, roughen


@dataclass
class TreeShape:
    height: float            # sommet de la couronne (m)
    trunk_radius: float      # au-dessus de l'évasement
    crown_base: float        # hauteur où partent les branches (m)
    crown_radius: float      # demi-largeur de la couronne (m)
    crown_depth: float       # demi-hauteur de la couronne (m)
    branches: int = 5
    clumps: int = 14
    clump_radius: tuple = (0.7, 1.3)
    lean: float = 0.25       # inclinaison du tronc au sommet (m)
    bark: tuple = (0.36, 0.25, 0.17)
    leaves_light: tuple = (0.42, 0.60, 0.22)
    leaves_dark: tuple = (0.17, 0.35, 0.15)


def leafy_tree(shape, seed=0):
    """Toutes les pièces de l'arbre, et les centres des touffes (pour y accrocher des fruits)."""
    rng = random.Random(seed)
    bark = flat_material("ecorce", shape.bark)
    top, trunk = _trunk(shape, bark, rng)
    ends = _branch_ends(shape, top, rng)
    branches = [_branch(f"branche_{i}", top, end, shape.trunk_radius, bark, rng)
                for i, end in enumerate(ends)]
    centers = _clump_centers(shape, top, ends, rng)
    crown = [_clump(f"touffe_{i}", center, shape, top, rng, i) for i, center in enumerate(centers)]
    return [*trunk, *_roots(shape, bark, rng), *branches, _core(shape, top), *crown], centers


def _core(shape, top):
    """Masse sombre au cœur de la couronne : on ne voit pas le ciel entre les touffes."""
    core = blob("coeur", 1.0, flat_material("feuillage_coeur", shape.leaves_dark), subdivisions=1,
                scale=(shape.crown_radius * 0.75, shape.crown_radius * 0.75, shape.crown_depth * 0.75),
                location=tuple(top + Vector((0, 0, shape.crown_depth * 0.9))))
    return roughen(core, 0.15, seed=1)


def _trunk(shape, bark, rng):
    """Tronc légèrement courbe, évasé au pied ; renvoie aussi le point de départ des branches."""
    angle = rng.uniform(0, 2 * math.pi)
    lean = Vector((math.cos(angle), math.sin(angle), 0)) * shape.lean
    r, h = shape.trunk_radius, shape.crown_base
    points = [Vector((0, 0, -0.3)), Vector((0, 0, 0.35)), lean * 0.2 + Vector((0, 0, h * 0.4)),
              lean * 0.6 + Vector((0, 0, h * 0.8)), lean + Vector((0, 0, h + 0.4))]
    radii = [r * 1.7, r * 1.2, r, r * 0.85, r * 0.6]
    return points[-2], [tube("tronc", points, radii, bark, sides=7)]


def _roots(shape, bark, rng):
    """Trois ou quatre racines qui plongent dans le sol autour du pied."""
    r = shape.trunk_radius
    count = rng.choice((3, 4))
    roots = []
    for i in range(count):
        a = 2 * math.pi * i / count + rng.uniform(-0.4, 0.4)
        out = Vector((math.cos(a), math.sin(a), 0))
        roots.append(tube(f"racine_{i}", [out * r * 0.4 + Vector((0, 0, 0.6)),
                                          out * r * 1.7 + Vector((0, 0, 0.12)),
                                          out * r * 2.8 + Vector((0, 0, -0.3))],
                          [r * 0.75, r * 0.45, r * 0.2], bark, sides=5))
    return roots


def _branch_ends(shape, top, rng):
    """Bout de chaque branche maîtresse : réparties en couronne, vers le haut et l'extérieur."""
    ends = []
    for i in range(shape.branches):
        a = 2 * math.pi * i / shape.branches + rng.uniform(-0.35, 0.35)
        reach = shape.crown_radius * rng.uniform(0.5, 0.75)
        rise = shape.crown_depth * rng.uniform(0.2, 0.8)
        ends.append(top + Vector((math.cos(a) * reach, math.sin(a) * reach, rise)))
    return ends


def _branch(name, start, end, trunk_radius, bark, rng):
    """Branche coudée : elle monte d'abord, puis s'écarte."""
    middle = start.lerp(end, 0.5) + Vector((0, 0, rng.uniform(0.2, 0.6)))
    return tube(name, [start, middle, end], [trunk_radius * 0.55, trunk_radius * 0.35,
                                             trunk_radius * 0.15], bark, sides=5)


def _clump_centers(shape, top, ends, rng):
    """Une touffe au bout de chaque branche, le reste réparti sur la coque de la couronne."""
    center = top + Vector((0, 0, shape.crown_depth * 0.9))
    centers = [end + Vector((0, 0, 0.3)) for end in ends] + [center + Vector((0, 0, shape.crown_depth * 0.4))]
    while len(centers) < shape.clumps:
        a = rng.uniform(0, 2 * math.pi)
        up = rng.uniform(-0.55, 0.9)
        flat = math.sqrt(1 - up * up)
        centers.append(center + Vector((math.cos(a) * flat * shape.crown_radius * 0.7,
                                        math.sin(a) * flat * shape.crown_radius * 0.7,
                                        up * shape.crown_depth * 0.75)))
    return centers


def _clump(name, center, shape, top, rng, seed):
    """Touffe à facettes, un peu aplatie, plus sombre dessous ; plus claire si haute dans la couronne."""
    radius = rng.uniform(*shape.clump_radius)
    clump = blob(name, radius, flat_material("feuillage"), subdivisions=2,
                 scale=(1.0, 1.0, 0.8), location=tuple(center),
                 rotation_deg=(rng.uniform(0, 40), rng.uniform(0, 40), rng.uniform(0, 360)))
    roughen(clump, radius * 0.2, seed=seed)
    height = (center.z - top.z) / (2 * shape.crown_depth)  # 0 en bas de la couronne, ~1 en haut
    level = round(2 * min(1.0, max(0.0, height))) / 2  # trois niveaux : peu de matériaux
    light = _mix(shape.leaves_dark, shape.leaves_light, 0.6 + 0.4 * level)
    return two_tone(clump, light, shape.leaves_dark, "feuillage", dark_side=(0.3, -0.2, -1.0),
                    threshold=0.05, spread=0.08, seed=seed)


def _mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


# --- Conifères -------------------------------------------------------------------------------

@dataclass
class ConiferShape:
    tiers: list              # (rayon, hauteur, altitude de la base) de chaque étage, du bas vers le haut
    trunk_radius: float = 0.2
    tips: int = 9            # pointes de branches par étage
    needles_light: tuple = (0.24, 0.47, 0.22)
    needles_dark: tuple = (0.10, 0.24, 0.15)
    bark: tuple = (0.28, 0.19, 0.13)


def conifer(shape, seed=0, snow=None):
    """Sapin : tronc, puis des étages en jupe dentelée (pointes de branches qui retombent).
    `snow` : matériau posé sur le dessus des étages (sapin de montagne)."""
    rng = random.Random(seed)
    top = shape.tiers[-1][2] + shape.tiers[-1][1]
    parts = [tube("tronc", [(0, 0, -0.3), (0, 0, 0.3), (0, 0, top * 0.7)],
                  [shape.trunk_radius * 1.5, shape.trunk_radius, shape.trunk_radius * 0.5],
                  flat_material("ecorce_sapin", shape.bark), sides=6)]
    for i, (radius, height, base) in enumerate(shape.tiers):
        tier = _skirt(f"etage_{i}", radius, height, base, shape.tips, rng)
        two_tone(tier, shape.needles_light, shape.needles_dark, "aiguilles",
                 dark_side=(0.3, -0.2, -1.0), threshold=-0.1, spread=0.1, seed=seed + i)
        if snow is not None:
            cover_top(tier, snow, threshold=0.35, seed=i, patchy=0.25)
        parts.append(tier)
    return parts


def _skirt(name, radius, height, base, tips, rng):
    """Cône dont le bord alterne pointes (larges, tombantes) et creux (rentrés, relevés)."""
    turn = rng.uniform(0, 2 * math.pi)
    ring = []
    for k in range(tips * 2):
        a = turn + math.pi * k / tips + rng.uniform(-0.08, 0.08)
        tip = k % 2 == 0
        r = radius * (rng.uniform(0.95, 1.1) if tip else 0.62)
        z = base - (rng.uniform(0.15, 0.3) if tip else -0.15) * height * 0.5
        ring.append((math.cos(a) * r, math.sin(a) * r, z))
    apex = (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), base + height)
    under = (0.0, 0.0, base + height * 0.18)
    count = len(ring)
    faces = [(count, k, (k + 1) % count) for k in range(count)]
    faces += [(count + 1, (k + 1) % count, k) for k in range(count)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(ring + [apex, under], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])  # vers l'extérieur, pour two_tone
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
