"""Couleurs simples pour le jeu : une teinte par matière, usée en douceur, écrite dans les sommets."""
import bpy
from mathutils import Vector, noise

RUST = Vector((0.23, 0.105, 0.05))
SNOW = Vector((0.80, 0.85, 0.92))


def paint(obj, colors, height, top=(SNOW, 0.75), melted=()):
    """Rouille par larges taches, bas du corps sali, et ce qui se pose sur ce qui regarde le ciel : (couleur, force).
    `melted` : matières d'une même peau, fondues d'une face à l'autre au lieu de dessiner des carreaux."""
    mesh = obj.data
    names = [slot.material.name for slot in obj.material_slots]
    points = [(v.co.copy(), v.normal.copy()) for v in mesh.vertices]
    corners = [loop.vertex_index for loop in mesh.loops]
    skin = _melt(mesh, names, colors, melted)
    known, values = {}, [0.0] * (4 * len(corners))
    for face in mesh.polygons:
        for corner in face.loop_indices:
            key = (corners[corner], face.material_index)
            if key not in known:
                base, wear = skin.get(key, colors[names[face.material_index]][:2])
                known[key] = (*_worn(Vector(base), wear, *points[key[0]], height, top), 1.0)
            values[4 * corner:4 * corner + 4] = known[key]
    mesh.color_attributes.new("Couleur", "FLOAT_COLOR", "CORNER").data.foreach_set("color", values)


def _melt(mesh, names, colors, melted):
    """{(sommet, matière): (couleur, usure)} : la moyenne des peaux qui se rejoignent en chaque sommet."""
    around = {}
    for face in mesh.polygons:
        if names[face.material_index] in melted:
            for vertex in face.vertices:
                around.setdefault(vertex, []).append(face.material_index)
    skin = {}
    for vertex, found in around.items():
        shades = [colors[names[index]] for index in found]
        mean = sum((Vector(shade[0]) for shade in shades), Vector()) / len(shades), sum(shade[1] for shade in shades) / len(shades)
        skin.update({(vertex, index): mean for index in found})
    return skin


def _worn(color, wear, at, normal, height, top):
    if wear <= 0:
        return color
    patches = noise.noise(at * 0.9) * 0.5 + noise.noise(at * 2.3) * 0.25
    color = color * (1.0 + 0.35 * patches * wear)
    rust = max(0.0, min(1.0, (noise.noise(at * 1.4 + Vector((7, 3, 1))) - 0.18) * 3.0))
    color = color.lerp(RUST, 0.55 * rust * wear)
    color = color * (0.72 + 0.28 * min(1.0, at.z / (0.35 * height)))
    settled = max(0.0, normal.z - 0.72) / 0.28 * min(1.0, max(0.0, at.z / height - 0.35) * 2.5)
    return color.lerp(Vector(top[0]), top[1] * settled)


def simple_materials(colors):
    """Remplace les matières procédurales de Blender, que le jeu ne sait pas lire."""
    for name, (color, _wear, rough, metal, light) in colors.items():
        material = bpy.data.materials.get(name)
        if material is None:
            continue
        material.use_nodes = True
        tree = material.node_tree
        tree.nodes.clear()
        out, shader = tree.nodes.new("ShaderNodeOutputMaterial"), tree.nodes.new("ShaderNodeBsdfPrincipled")
        tree.links.new(shader.outputs[0], out.inputs[0])
        shader.inputs["Roughness"].default_value, shader.inputs["Metallic"].default_value = rough, metal
        shader.inputs["Base Color"].default_value = (*color, 1)
        if light > 0:
            shader.inputs["Emission Color"].default_value, shader.inputs["Emission Strength"].default_value = (*color, 1), light
        else:
            vertex = tree.nodes.new("ShaderNodeVertexColor")
            vertex.layer_name = "Couleur"
            tree.links.new(vertex.outputs[0], shader.inputs["Base Color"])
