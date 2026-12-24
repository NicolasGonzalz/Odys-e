"""Accumulateur de faces planes : chaque face a ses propres sommets et sa normale, donnée d'avance.

Pour les grandes constructions (immeubles) : seules les faces visibles existent, un seul objet, des
milliers de faces sans ralentir Blender."""
import bmesh
from mathutils import Vector

from .foliage import _link

UP = Vector((0, 0, 1))


class Quads:
    def __init__(self):
        self.faces = []      # (sommets, une normale par sommet, matériau)
        self.materials = []

    def face(self, points, normal, material, normals=None):
        """`normals` : une normale par sommet, pour une surface courbe éclairée sans facettes."""
        if material not in self.materials:
            self.materials.append(material)
        self.faces.append(([Vector(p) for p in points], [Vector(n) for n in normals or [normal] * len(points)], self.materials.index(material)))

    def box(self, center, axes, size, material):
        """Boîte orientée : `axes` = trois directions perpendiculaires, `size` = ses dimensions."""
        center = Vector(center)
        half = [Vector(axis) * s / 2 for axis, s in zip(axes, size)]
        for k in range(3):
            a, b, out = half[(k + 1) % 3], half[(k + 2) % 3], half[k]
            for way in (-1, 1):
                middle = center + out * way
                self.face((middle - a - b, middle + a - b, middle + a + b, middle - a + b), out * way, material)

    def beam(self, start, end, thickness, material):
        """Barre droite d'un point à un autre."""
        start, end = Vector(start), Vector(end)
        along = (end - start).normalized()
        side = along.cross(UP if abs(along.z) < 0.9 else Vector((1, 0, 0))).normalized()
        self.box((start + end) / 2, (along, side, along.cross(side)), ((end - start).length, thickness, thickness), material)

    def build(self, name):
        bm = bmesh.new()
        normals = []
        for points, soft, index in self.faces:
            face = bm.faces.new([bm.verts.new(p) for p in points])
            face.material_index = index
            normals += [n.normalized() for n in soft]
        return _link(name, bm, self.materials, normals, leaf=0.0)
