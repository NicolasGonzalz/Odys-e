"""Feuillages : des touffes couvertes de vraies feuilles, posées en écailles.

Une touffe = un cœur sombre (on ne voit pas à travers) + des dizaines de feuilles qui en dépassent
et donnent le motif et le relief. Pour que l'ensemble reste doux à l'œil, chaque feuille prend
l'éclairage de sa touffe (une « normale douce ») et non celui de son petit triangle : sinon le
feuillage scintille. Ces normales sont gardées dans un attribut du maillage, puis appliquées une
fois le modèle assemblé (apply_soft_normals).

Les feuilles ont leur propre matériau (split_leaves) : le jeu en dessine moins de loin.
"""
import math

import bmesh
import bpy
from mathutils import Vector, noise

from .materials import flat_material

SOFT = "normale_douce"  # par sommet : direction d'éclairage imposée (nulle : calcul habituel)
LEAF = "feuille"        # par sommet : 1 sur les feuilles, 0 ailleurs
SHARP_ANGLE_DEG = 50.0


def shades(name, dark, light, count=7):
    """Nuances du sombre au clair, partagées par toutes les touffes d'un modèle."""
    steps = [i / (count - 1) for i in range(count)]
    return [flat_material(f"{name}_{i}", tuple(d + (c - d) * t for d, c in zip(dark, light)))
            for i, t in enumerate(steps)]


def shade_at(light, count):
    """Numéro de la nuance pour une clarté de 0 (sombre) à 1 (plein soleil)."""
    return min(count - 1, max(0, round(light * (count - 1))))


def clump(name, center, radii, materials, rng, leaf=0.42, density=6.0, height_light=0.5):
    """Une touffe ellipsoïdale de demi-axes `radii`. `density` : feuilles par m² ; `height_light` :
    clarté due à la place dans la couronne (0 en bas, 1 au sommet)."""
    center, radii = Vector(center), Vector(radii)
    area = 4 * math.pi * ((radii.x * radii.y) ** 1.6 / 3 + 2 * (radii.x * radii.z) ** 1.6 / 3) ** (1 / 1.6)
    seed = Vector((rng.uniform(0, 50), rng.uniform(0, 50), 0))
    cards = [_scale_leaf(center, radii, direction, leaf, seed, height_light, len(materials), rng)
             for direction in _spread_directions(int(area * density), rng)]
    return [_core(f"{name}_coeur", center, radii * 0.80, materials, seed), leaf_cards(name, cards, materials)]


def _spread_directions(count, rng):
    """Directions réparties sur la sphère (spirale de Fibonacci), un peu bousculées."""
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        flat = math.sqrt(1 - z * z)
        a = golden * i + rng.uniform(-0.25, 0.25)
        yield Vector((math.cos(a) * flat, math.sin(a) * flat, z + rng.uniform(-0.08, 0.08))).normalized()


def _surface_point(center, radii, direction, seed):
    """Point de la touffe dans cette direction : ellipsoïde bosselé, dessous plus plat."""
    bump = 1 + 0.22 * noise.noise(direction * 1.7 + seed)
    under = 0.72 if direction.z < 0 else 1.0
    return center + Vector((direction.x * radii.x, direction.y * radii.y, direction.z * radii.z * under)) * bump


def _outward(radii, direction):
    return Vector((direction.x / radii.x, direction.y / radii.y, direction.z / radii.z)).normalized()


def _scale_leaf(center, radii, direction, size, seed, height_light, count, rng):
    """Une feuille en écaille : elle part de la surface, tombe et s'écarte vers l'extérieur."""
    base = _surface_point(center, radii, direction, seed)
    outward = _outward(radii, direction)
    fall = Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), -0.9 if direction.z < 0.75 else 0.1))
    along = (fall - outward * fall.dot(outward)).normalized() + outward * rng.uniform(0.35, 0.95)
    length = size * rng.uniform(0.75, 1.3)
    light = 0.42 + 0.34 * outward.z + 0.30 * (height_light - 0.5) + rng.uniform(-0.13, 0.13)
    return {"base": base - outward * size * 0.12, "tip": base + along.normalized() * length,
            "width": length * rng.uniform(0.40, 0.52), "normal": (outward + Vector((0, 0, 0.25))).normalized(),
            "shade": shade_at(light, count)}


def _core(name, center, radii, materials, seed):
    """Cœur de la touffe, dans les nuances sombres."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    directions = [v.co.normalized() for v in bm.verts]
    for vertex, direction in zip(bm.verts, directions):
        vertex.co = _surface_point(center, radii, direction, seed)
    for face in bm.faces:
        face.material_index = shade_at(0.05 + 0.16 * face.calc_center_median().normalized().z, len(materials))
    return _link(name, bm, materials, [_outward(radii, d) for d in directions], leaf=0.0)


def leaf_cards(name, cards, materials):
    """Un seul objet pour toutes les feuilles. Chaque feuille : un losange plié sur sa nervure."""
    bm = bmesh.new()
    normals = []
    for card in cards:
        along = card["tip"] - card["base"]
        side = along.cross(card["normal"]).normalized() * card["width"]
        widest = card["base"].lerp(card["tip"], card.get("widest", 0.42)) - card["normal"] * card["width"] * 0.25
        base, left, tip, right = [bm.verts.new(p) for p in
                                  (card["base"], widest + side, card["tip"], widest - side)]
        for face in (bm.faces.new((base, right, tip)), bm.faces.new((base, tip, left))):
            face.material_index = card["shade"]
        normals += [card["normal"]] * 4
    return _link(name, bm, materials, normals, leaf=1.0)


def _link(name, bm, materials, normals, leaf):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for material in materials:
        mesh.materials.append(material)
    soft = mesh.attributes.new(SOFT, "FLOAT_VECTOR", "POINT")
    soft.data.foreach_set("vector", [c for normal in normals for c in normal])
    flag = mesh.attributes.new(LEAF, "FLOAT", "POINT")
    flag.data.foreach_set("value", [leaf] * len(mesh.vertices))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# --- Une fois le modèle assemblé ----------------------------------------------------------------

def has_foliage(model):
    return SOFT in model.data.attributes


def apply_soft_normals(model):
    """Éclairage doux : normales imposées sur le feuillage, lissées (hors arêtes vives) ailleurs."""
    mesh = model.data
    _face_soft_side(mesh)
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(SHARP_ANGLE_DEG))
    soft = [Vector(item.vector) for item in mesh.attributes[SOFT].data]
    usual = [Vector(item.vector) for item in mesh.corner_normals]
    mesh.normals_split_custom_set([soft[loop.vertex_index] if soft[loop.vertex_index].length > 0.5
                                   else usual[loop.index] for loop in mesh.loops])


def _face_soft_side(mesh):
    """Retourne les feuilles dont la face visible regarde à l'opposé de leur éclairage."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    layer = bm.verts.layers.float_vector[SOFT]
    bm.normal_update()
    hidden = [f for f in bm.faces if sum((v[layer] for v in f.verts), Vector()).dot(f.normal) < -1e-6]
    bmesh.ops.reverse_faces(bm, faces=hidden)
    bm.to_mesh(mesh)
    bm.free()


def split_leaves(model, name):
    """Les feuilles passent sur un second matériau, copie de la palette."""
    mesh = model.data
    leaves = mesh.materials[0].copy()
    for material in (mesh.materials[0], leaves):  # mat : un reflet donnerait un air de plastique
        shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        shader.inputs["Roughness"].default_value = 1.0
        shader.inputs["Specular IOR Level"].default_value = 0.0
    leaves.name = f"M_{name}_feuilles"
    mesh.materials.append(leaves)
    index = len(mesh.materials) - 1
    flags = [item.value for item in mesh.attributes[LEAF].data]
    for polygon in mesh.polygons:
        if flags[polygon.vertices[0]] > 0.5:
            polygon.material_index = index
