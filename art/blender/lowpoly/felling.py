"""Abattre un arbre : le même arbre coupé à la scie, ce qui tombe d'un côté, la souche de l'autre."""
import bmesh
from mathutils import Vector

from .materials import flat_material

FLUSH = 1e-4


def fallen_part(parts, height):
    """Ce qui est au-dessus de la coupe : tronc et couronne, avec le bois clair sous le tronc."""
    return _cut(parts, height, keep_above=True)


def stump_part(parts, height):
    """Ce qui reste en terre : le pied et ses racines, bois clair sur le dessus."""
    return _cut(parts, height, keep_above=False)


def _cut(parts, height, keep_above):
    kept = []
    for obj in parts:
        if _saw(obj, height, keep_above):
            kept.append(obj)
    return kept


def _saw(obj, height, keep_above):
    """Coupe une pièce ; faux s'il n'en reste rien."""
    zs = [vertex.co.z for vertex in obj.data.vertices]
    if (keep_above and max(zs) <= height) or (not keep_above and min(zs) >= height):
        return False
    if (keep_above and min(zs) >= height) or (not keep_above and max(zs) <= height):
        return True

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=Vector((0, 0, height)),
                           plane_no=Vector((0, 0, 1)), clear_inner=keep_above, clear_outer=not keep_above)
    rim = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - height) < FLUSH for v in e.verts)]
    _cap(bm, rim, len(obj.data.materials))
    obj.data.materials.append(flat_material("bois_clair"))
    bm.to_mesh(obj.data)
    bm.free()
    return True


def _cap(bm, rim, material_index):
    for face in bmesh.ops.contextual_create(bm, geom=rim)["faces"]:
        face.material_index = material_index
