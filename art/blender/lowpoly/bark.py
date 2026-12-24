"""Troncs et branches : tubes courbes à écorce cannelée, évasés sur leurs racines."""
import math

import bmesh
import bpy
from mathutils import Vector, noise

from .materials import flat_material


def bark_materials(name, color, moss=(0.24, 0.34, 0.12)):
    """Creux, écorce, crête éclairée, mousse."""
    tones = [tuple(c * k for c in color) for k in (0.86, 1.0, 1.10)]  # écarts doux : pas de carrés + [moss]
    return [flat_material(f"{name}_{i}", tone) for i, tone in enumerate(tones)]


def curve_point(points, t):
    """Point de la courbe lisse (Catmull-Rom) qui passe par `points`, t de 0 à 1."""
    last = len(points) - 1
    k = min(last - 1, int(t * last))
    f = t * last - k
    a, b, c, d = (points[min(last, max(0, k + i))] for i in (-1, 0, 1, 2))
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3)


def _radius_at(radii, t):
    last = len(radii) - 1
    k = min(last - 1, int(t * last))
    return radii[k] + (radii[k + 1] - radii[k]) * (t * last - k)


def bark_tube(name, points, radii, materials, sides=9, rings=8, ridges=4, ridge=0.10, seed=0.0, mossy=0.0):
    """Tube cannelé (`ridges` crêtes, profondeur `ridge`), qui vrille un peu. `mossy` : hauteur
    jusqu'où la mousse monte, d'un côté."""
    points = [Vector(p) for p in points]
    bm = bmesh.new()
    loops, crest, side = [], [], None
    for i in range(rings):
        t = i / (rings - 1)
        at = curve_point(points, t)
        along = (curve_point(points, min(1, t + 0.02)) - curve_point(points, max(0, t - 0.02))).normalized()
        side = along.orthogonal() if side is None else side - along * side.dot(along)
        side.normalize()
        other = along.cross(side)
        loop = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            wave = math.cos(ridges * a + t * 2.2 + seed) + 0.8 * noise.noise(Vector((a * 1.3, t * 5, seed)))
            loop.append(bm.verts.new(at + (side * math.cos(a) + other * math.sin(a))
                                     * _radius_at(radii, t) * (1 + ridge * wave)))
            crest.append(wave)
        loops.append(loop)
    for i in range(rings - 1):
        for k in range(sides):
            n = (k + 1) % sides
            for quad in ((loops[i][k], loops[i][n], loops[i + 1][n]), (loops[i][k], loops[i + 1][n], loops[i + 1][k])):
                face = bm.faces.new(quad)
                face.material_index = _tone(crest[i * sides + k] + crest[i * sides + n], face, mossy, seed)
    bm.faces.new(loops[0][::-1])
    bm.faces.new(loops[-1])
    return _link(name, bm, materials)


def _tone(wave, face, mossy, seed):
    center = face.calc_center_median()
    if center.z < mossy * (0.7 + 0.6 * noise.noise(center * 2 + Vector((seed, 0, 0)))) and center.y > 0:
        return 3
    return 0 if wave < -0.9 else 2 if wave > 1.1 else 1


def _link(name, bm, materials):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for material in materials:
        mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
