"""Peau (ressource) : obtenue en dépeçant un animal au couteau. Cuir, sacs, vêtements chauds.

Sans concept : peau de cerf étalée, fourrure vers le haut. Bande sombre le long de l'échine,
flancs fauves mouchetés de clair, bord de cuir pâle qui rebique ; cou, quatre pattes et courte
queue reconnaissables. ~1,1 × 0,8 m (un petit cerf). Choix de design à valider.
"""
import math
import random

import bmesh
import bpy

from lowpoly.materials import flat_material
from lowpoly.shading import shade_variants

SOFT_DEG = 58  # objet rond : pans adoucis, arêtes vives gardées

ICON = True
VIEW = (0.25, -0.75, 1.3)

FUR, BACK = (0.60, 0.41, 0.25), (0.36, 0.24, 0.15)
SPOT, LEATHER = (0.80, 0.69, 0.53), (0.83, 0.72, 0.56)

# Moitié haute du contour (x, y), du cou (x > 0) à la queue ; l'autre moitié en est le miroir,
# un peu déformé pour ne pas faire « découpé au gabarit ».
HALF = [(0.53, 0.05), (0.45, 0.085), (0.37, 0.12), (0.355, 0.24), (0.34, 0.35), (0.27, 0.385), (0.225, 0.34),
        (0.225, 0.23), (0.16, 0.19), (0.04, 0.215), (-0.09, 0.21), (-0.2, 0.185), (-0.27, 0.24), (-0.345, 0.365),
        (-0.42, 0.385), (-0.445, 0.32), (-0.405, 0.2), (-0.41, 0.1), (-0.47, 0.045), (-0.57, 0.022)]
RINGS = (0.0, 0.3, 0.58, 0.8, 0.95, 1.0)  # de l'échine au bord


def build():
    rng = random.Random(4)
    lower = [(x + rng.uniform(-0.015, 0.015), -y * rng.uniform(0.94, 1.06)) for x, y in reversed(HALF)]
    outline = HALF + [(-0.6, 0.0)] + lower + [(0.545, 0.0)]
    hide = _surface(outline, rng)
    _paint(hide, outline, rng)
    skin = hide.modifiers.new("Epaisseur", "SOLIDIFY")  # le dessous est le côté chair
    skin.thickness, skin.offset = 0.012, -1.0
    skin.material_offset = skin.material_offset_rim = len(hide.data.materials)  # ramené au dernier : le cuir
    return [hide]


def _surface(outline, rng):
    """Anneaux qui vont de l'échine au contour ; la peau ondule et ses bords rebiquent."""
    count, vertices = len(outline), []
    for t in RINGS:
        for x, y in outline:
            spine = max(-0.4, min(0.4, x * 0.88))
            px, py = spine + (x - spine) * t, y * t
            wave = 0.012 * math.sin(9 * px + 4 * py) + 0.010 * math.cos(13 * py)
            curl = 0.05 * max(0.0, t - 0.75) / 0.25 * (0.4 + 0.6 * abs(math.sin(5 * px + 7 * py)))
            jitter = 0 if t in (0.0, 1.0) else 0.008
            vertices.append((px + rng.uniform(-jitter, jitter), py + rng.uniform(-jitter, jitter),
                             0.035 + wave + curl + 0.018 * (1 - t)))
    faces = [(r * count + k, r * count + (k + 1) % count, (r + 1) * count + (k + 1) % count, (r + 1) * count + k)
             for r in range(len(RINGS) - 1) for k in range(count)]
    mesh = bpy.data.meshes.new("peau")
    mesh.from_pydata(vertices, [], faces)
    work = bmesh.new()
    work.from_mesh(mesh)
    bmesh.ops.remove_doubles(work, verts=work.verts[:], dist=0.0015)
    bmesh.ops.triangulate(work, faces=work.faces[:])
    for face in work.faces:
        face.normal_update()
        if face.normal.z < 0:
            face.normal_flip()
    work.to_mesh(mesh)
    work.free()
    hide = bpy.data.objects.new("peau", mesh)
    bpy.context.scene.collection.objects.link(hide)
    return hide


def _paint(hide, outline, rng):
    """Couleur selon la distance au bord et à l'échine : dos sombre, flancs fauves, bord de cuir."""
    for material in (*shade_variants("peau_dos", BACK, 0.12, 3), *shade_variants("peau_fourrure", FUR, 0.10, 3),
                     flat_material("peau_tache", SPOT), flat_material("peau_cuir", LEATHER)):
        hide.data.materials.append(material)
    for face in hide.data.polygons:
        x, y, _ = face.center
        edge = min(math.hypot(x - (ax + (bx - ax) * t), y - (ay + (by - ay) * t))
                   for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]) for t in (0.0, 0.33, 0.66))
        if edge < 0.018:
            face.material_index = 7
        elif abs(y) < 0.055 + rng.uniform(-0.015, 0.02):
            face.material_index = rng.randrange(3)
        else:
            face.material_index = 6 if rng.random() < 0.09 and abs(y) < 0.2 else 3 + rng.randrange(3)
