"""Voiture abandonnée : berline des années d'avant, peinture passée et rouille qui monte du bas,
habitacle vitré à montants fins, passages de roue sombres, pneus à plat, pare-chocs piqués, un
phare cassé, plaques de mousse sourde sur la tôle, feuilles mortes, herbe contre les roues. Les routes bloquées de la zone 1, les
avenues de la ville.

Longueur ~4,4 m, largeur 1,8 m, hauteur ~1,45 m. L'avant est vers +x.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

from lowpoly.materials import flat_material
from lowpoly.shading import blotches, shade_variants, two_tone
from lowpoly.shapes import box, cone, cylinder

HALF_W = 0.88  # demi-largeur de la caisse
CABIN_HALF_W = 0.72
# Profil de côté de la caisse (x, z), de l'avant en bas, dans le sens des aiguilles d'une montre.
BODY = [(2.15, 0.32), (2.22, 0.55), (2.12, 0.84), (0.95, 0.96), (-1.35, 0.96), (-2.12, 0.9),
        (-2.2, 0.62), (-2.12, 0.32)]
# Habitacle : pare-brise, toit, lunette arrière.
CABIN = [(0.95, 0.95), (0.2, 1.42), (-0.85, 1.42), (-1.4, 0.95)]
WHEELS = [(1.35, 1), (1.35, -1), (-1.35, 1), (-1.35, -1)]
MOSS = (0.29, 0.35, 0.18)  # vert sourd, un peu brun : elle a séché sur la tôle
PAINT, PAINT_DARK = (0.42, 0.52, 0.52), (0.45, 0.27, 0.15)


def build(color=PAINT):
    """`color` : la peinture d'origine, passée (les variantes : voiture_rouge, voiture_beige…)."""
    paint = flat_material("peinture_passee", color)
    body = two_tone(_prism("caisse", BODY, HALF_W, paint), color, PAINT_DARK, "carrosserie",
                    dark_side=(0, 0, -1), threshold=0.3, spread=0.12, seed=1)
    _subdivide(body, cuts=6)
    blotches(body, flat_material("rouille"), count=7, radius=0.35, seed=3)
    _grow_moss(body, [(1.75, -0.55, 0.42), (-1.85, 0.5, 0.38)], seed=5)
    return [body, *_cabin(paint), *_wheels(), *_front(), *_back(), *_sides(paint), *_growth()]


def _prism(name, profile, half_width, material):
    """Profil de côté (x, z) extrudé sur la largeur, de -half_width à +half_width."""
    count = len(profile)
    verts = [(x, -half_width, z) for x, z in profile] + [(x, half_width, z) for x, z in profile]
    faces = [tuple(range(count)), tuple(range(2 * count - 1, count - 1, -1))]
    faces += [(k, (k + 1) % count, count + (k + 1) % count, count + k) for k in range(count)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.validate()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def _subdivide(obj, cuts=3):
    """Assez de facettes pour que rouille et mousse fassent des plaques, pas des faces entières.
    Les sommets au milieu d'un panneau glissent un peu dans son plan et tout finit en triangles :
    les bords des plaques sont irréguliers, la tôle reste plane."""
    rng = random.Random(obj.name)
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(mesh, edges=mesh.edges[:], cuts=cuts, use_grid_fill=True)
    mesh.normal_update()
    for vertex in mesh.verts:
        normal = vertex.normal
        if all(face.normal.dot(normal) > 0.999 for face in vertex.link_faces):
            reach = 0.33 * min(edge.calc_length() for edge in vertex.link_edges)
            push = Vector([rng.uniform(-reach, reach) for _ in range(3)])
            vertex.co += push - normal * push.dot(normal)
    bmesh.ops.triangulate(mesh, faces=mesh.faces[:])
    mesh.to_mesh(obj.data)
    mesh.free()


def _cabin(paint):
    """Vitres sombres (un bloc), toit et montants peints par-dessus."""
    glass = flat_material("vitre", (0.10, 0.13, 0.15))
    roof = box("toit", (1.12, 2 * CABIN_HALF_W + 0.04, 0.06), paint, location=(-0.32, 0, 1.44))
    _subdivide(roof, cuts=9)
    bpy.context.view_layer.update()  # place du toit à jour, pour semer la mousse au bon endroit
    blotches(roof, flat_material("rouille"), count=3, radius=0.14, seed=2)
    _grow_moss(roof, [(-0.6, 0.55, 0.34), (-0.25, 0.7, 0.24), (0.1, -0.6, 0.2)], seed=8)
    parts = [_prism("vitres", CABIN, CABIN_HALF_W, glass), roof]
    for side in (-1, 1):
        y = side * (CABIN_HALF_W + 0.005)
        parts += [box(f"montant_a_{side}", (0.89, 0.05, 0.07), paint, location=(0.575, y, 1.19),
                      rotation_deg=(0, 32, 0)),
                  box(f"montant_b_{side}", (0.1, 0.05, 0.47), paint, location=(-0.35, y, 1.19)),
                  box(f"montant_c_{side}", (0.72, 0.05, 0.08), paint, location=(-1.12, y, 1.19),
                      rotation_deg=(0, -40, 0))]
    parts.append(box("fissure", (0.6, 0.02, 0.02), flat_material("fissure_vitre", (0.55, 0.6, 0.62)),
                     location=(0.6, 0.2, 1.17), rotation_deg=(30, 32, 20)))
    return parts


def _wheels():
    """Pneus à plat (écrasés en bas), jantes rouillées, passages de roue noirs derrière."""
    tyre = flat_material("pneu", (0.10, 0.10, 0.10))
    rim = flat_material("rouille")
    well = flat_material("passage_roue", (0.05, 0.05, 0.05))
    parts = []
    for i, (x, side) in enumerate(WHEELS):
        y = side * (HALF_W - 0.1)
        wheel = cylinder(f"pneu_{i}", 0.34, 0.24, tyre, vertices=10, location=(x, y, 0.29), rotation_deg=(90, 0, 0))
        wheel.scale.z = 0.86  # à plat (axe du cylindre tourné : z local = hauteur de la roue)
        parts += [wheel,
                  cylinder(f"jante_{i}", 0.17, 0.26, rim, vertices=8, location=(x, y, 0.29), rotation_deg=(90, 0, 0)),
                  cylinder(f"passage_{i}", 0.43, 0.02, well, vertices=12, location=(x, side * (HALF_W + 0.003), 0.36),
                           rotation_deg=(90, 0, 0))]
    return parts


def _front():
    chrome = flat_material("chrome_pique", (0.55, 0.55, 0.52))
    dark = flat_material("calandre", (0.08, 0.08, 0.08))
    lamp = flat_material("phare", (0.82, 0.80, 0.68))
    return [box("pare_chocs_avant", (0.14, 1.86, 0.16), chrome, location=(2.24, 0, 0.42)),
            box("calandre", (0.04, 0.95, 0.22), dark, location=(2.2, 0, 0.68)),
            cylinder("phare_g", 0.11, 0.05, lamp, vertices=8, location=(2.19, 0.62, 0.68), rotation_deg=(0, 90, 0)),
            cylinder("phare_d_casse", 0.11, 0.05, dark, vertices=8, location=(2.19, -0.62, 0.68),
                     rotation_deg=(0, 90, 0)),
            box("plaque_avant", (0.03, 0.5, 0.12), flat_material("plaque", (0.78, 0.78, 0.72)),
                location=(2.32, 0, 0.42))]


def _back():
    chrome = flat_material("chrome_pique", (0.55, 0.55, 0.52))
    red = flat_material("feu_arriere", (0.55, 0.10, 0.08))
    return [box("pare_chocs_arriere", (0.14, 1.86, 0.16), chrome, location=(-2.22, 0, 0.42)),
            *[box(f"feu_{side}", (0.04, 0.3, 0.14), red, location=(-2.2, side * 0.62, 0.72)) for side in (-1, 1)]]


def _sides(paint):
    """Joints des portières, poignées, rétroviseurs (un arraché)."""
    seam = flat_material("joint", (0.12, 0.12, 0.12))
    chrome = flat_material("chrome_pique", (0.55, 0.55, 0.52))
    parts = []
    for side in (-1, 1):
        y = side * (HALF_W + 0.004)
        for x in (0.92, -0.35, -1.38):
            parts.append(box(f"joint_{side}_{x}", (0.02, 0.01, 0.6), seam, location=(x, y, 0.64)))
        for x in (0.62, -0.62):
            parts.append(box(f"poignee_{side}_{x}", (0.14, 0.03, 0.03), chrome, location=(x, y + side * 0.01, 0.86)))
    parts.append(box("retro", (0.1, 0.16, 0.1), paint, location=(0.85, HALF_W + 0.07, 1.02)))
    return parts


def _grow_moss(obj, centers, seed):
    """Mousse à même la tôle : les facettes tournées vers le ciel, autour de quelques points
    (x, y, rayon), passent en vert sourd ; deux nuances et des bords irréguliers."""
    first = len(obj.data.materials)
    for material in shade_variants("mousse_tole", MOSS, 0.14, 2):
        obj.data.materials.append(material)
    rng = random.Random(seed)
    for face in obj.data.polygons:
        at = obj.matrix_world @ face.center
        near = any(math.hypot(at.x - x, at.y - y) < radius * rng.uniform(0.7, 1.15) for x, y, radius in centers)
        if face.normal.z > 0.7 and near:
            face.material_index = first + rng.randrange(2)


def _growth():
    """Feuilles mortes au pied du pare-brise et sur le coffre, touffes d'herbe contre les roues."""
    rng = random.Random(11)
    leaves = shade_variants("feuilles_mortes", (0.46, 0.33, 0.17), 0.2, 3)
    parts = []
    for i in range(22):
        x, z = (rng.uniform(1.0, 1.35), 0.975) if i < 14 else (rng.uniform(-1.9, -1.5), 0.965)
        parts.append(box(f"feuille_{i}", (rng.uniform(0.06, 0.13), 0.07, 0.012), leaves[i % 3],
                         location=(x, rng.uniform(-0.7, 0.7), z),
                         rotation_deg=(rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(0, 180))))
    grass = shade_variants("herbe_roue", (0.34, 0.44, 0.19), 0.2, 3)
    for i, (wheel, side) in enumerate(WHEELS):
        for k in range(5):
            height = rng.uniform(0.2, 0.42)
            parts.append(cone(f"brin_{i}_{k}", 0.035, height, grass[k % 3], vertices=3,
                              location=(wheel + rng.uniform(-0.45, 0.45), side * rng.uniform(0.86, 0.9), height / 2),
                              rotation_deg=(rng.uniform(-14, 14), rng.uniform(-18, 18), 0)))
    return parts
