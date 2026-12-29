"""Pièces plaquées sur un volume : poche, rustine, trou, tache, sourcil… Un contour plat est projeté sur les
pièces du dessous et en épouse la forme."""
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from ..limb import link
from ..materials import flat_material

FAR = 40.0  # au-delà de tout corps, en mètres comme en centimètres


def decal(name, targets, outline, color, thickness=0.004, toward=(0, -1, 0), up=(0, 0, 1), origin=(0, 0, 0), grid=0.03):
    """`outline` : [(droite, haut)…] vu de face, autour de `origin` ; `toward` : sens de la projection."""
    toward, up = Vector(toward).normalized(), Vector(up)
    up = (up - toward * up.dot(toward)).normalized()
    right = toward.cross(up)
    if abs(toward.y) > 0.5:  # de face comme de dos, « droite » reste +x
        right = right if right.x > 0 else -right
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(Vector(origin) + right * a + up * b) for a, b in outline])
    _slice(bm, right, up, grid)
    _drape(bm, _tree(targets), toward, thickness)
    return link(name, bm, [flat_material(name, color)])


def _slice(bm, right, up, grid):
    """Quadrillage : la pièce peut plier avec le corps."""
    for axis in (right, up):
        spans = [v.co.dot(axis) for v in bm.verts]
        at = min(spans) + grid
        while at < max(spans) - grid * 0.3:
            bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=axis * at, plane_no=axis)
            at += grid
    bmesh.ops.triangulate(bm, faces=bm.faces[:])


def _tree(targets):
    vertices, faces = [], []
    for obj in targets:
        base = len(vertices)
        vertices += [obj.matrix_world @ v.co for v in obj.data.vertices]
        faces += [[base + i for i in p.vertices] for p in obj.data.polygons]
    return BVHTree.FromPolygons(vertices, faces)


def _drape(bm, tree, toward, thickness):
    """Pose chaque sommet sur la surface, puis épaissit vers l'extérieur."""
    found = []
    for v in bm.verts:
        hit = tree.ray_cast(v.co - toward * FAR, toward)[0]
        if hit is not None:
            found.append((v, hit))
            v.co = hit
    depth = sum((h.dot(toward) for _, h in found), 0.0) / max(1, len(found))
    known = {v for v, _ in found}
    for v in bm.verts:  # au-delà du bord du corps : à la profondeur moyenne
        if v not in known:
            v.co += toward * (depth - v.co.dot(toward))
    outer = [f for f in bm.faces]
    made = bmesh.ops.extrude_face_region(bm, geom=outer)["geom"]
    for v in (g for g in made if isinstance(g, bmesh.types.BMVert)):
        v.co -= toward * thickness
