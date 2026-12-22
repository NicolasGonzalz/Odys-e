"""Feuilles, folioles et pétales : de petites lames fermées (4 faces), assez légères pour les plantes
dessinées par milliers, et visibles des deux côtés."""
import bpy
from mathutils import Vector


def leaves(name, blades, material):
    """Un seul objet pour toutes les lames. Chaque lame = (base, pointe, demi-largeur) ; elle est
    plate, un peu bombée vers le haut à sa base."""
    vertices, faces = [], []
    for base, tip, half_width in blades:
        base, tip = Vector(base), Vector(tip)
        along = (tip - base).normalized()
        side = along.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 0.01 else Vector((1, 0, 0))
        ridge = side.cross(along).normalized() * half_width * 0.35
        widest = base.lerp(tip, 0.3)
        k = len(vertices)
        vertices += [base, widest + side * half_width, widest - side * half_width, tip, widest + ridge]
        faces += [(k, k + 2, k + 3, k + 1), (k, k + 1, k + 4), (k + 1, k + 3, k + 4), (k + 3, k + 2, k + 4), (k + 2, k, k + 4)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in vertices], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj
