"""Aplats peints dans le tissu : ombres de plis, facettes claires, boue. Le maillage est découpé le long du
contour et les faces changent de couleur : ni épaisseur, ni trait d'encre autour, contrairement à `decal`."""
import bmesh
from mathutils import Vector

from ..materials import flat_material

FACING = -0.15  # une face compte si elle regarde (à peu près) d'où l'on peint


def paint(obj, outline, color, toward=(0, -1, 0), up=(0, 0, 1), origin=(0, 0, 0), name="pli"):
    """`outline` : contour convexe [(droite, haut)…] vu de face, autour de `origin` ; `toward` : sens du regard."""
    toward, right, up = axes(toward, up)
    corners = [Vector(origin) + right * a + up * b for a, b in outline]
    center = sum(corners, Vector()) / len(corners)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    for a, b in zip(corners, corners[1:] + corners[:1]):
        _cut(bm, _touched(bm, corners, toward, right, up), a, (b - a).cross(toward))
    bm.normal_update()
    slot = _slot(obj, flat_material(name, color))
    for face in _touched(bm, corners, toward, right, up):
        if _inside(face.calc_center_median(), corners, center, toward):
            face.material_index = slot
    bm.to_mesh(obj.data)
    bm.free()


def paint_where(obj, wanted, color, name="pli", bare=False):
    """Recolore les faces entières dont le centre satisfait `wanted` ; `bare` : seulement celles que rien n'a encore peintes."""
    slot = _slot(obj, flat_material(name, color))
    for face in obj.data.polygons:
        if wanted(face.center) and not (bare and face.material_index):
            face.material_index = slot


def axes(toward, up):
    toward, up = Vector(toward).normalized(), Vector(up)
    up = (up - toward * up.dot(toward)).normalized()
    right = toward.cross(up)
    if abs(toward.y) > 0.5 and right.x < 0:  # de face comme de dos, « droite » reste +x
        right = -right
    return toward, right, up


def _touched(bm, corners, toward, right, up):
    """Les faces tournées vers nous que le rectangle du contour recouvre."""
    spans = [(axis, min(c.dot(axis) for c in corners), max(c.dot(axis) for c in corners)) for axis in (right, up)]
    found = []
    for face in bm.faces:
        if face.normal.dot(toward) > FACING:
            continue
        if all(max(v.co.dot(axis) for v in face.verts) > low and min(v.co.dot(axis) for v in face.verts) < high for axis, low, high in spans):
            found.append(face)
    return found


def _cut(bm, faces, at, normal):
    geometry = list({item for f in faces for item in (*f.verts, *f.edges, f)})
    bmesh.ops.bisect_plane(bm, geom=geometry, plane_co=at, plane_no=normal, dist=1e-5)


def _inside(point, corners, center, toward):
    for a, b in zip(corners, corners[1:] + corners[:1]):
        normal = (b - a).cross(toward)
        if (point - a).dot(normal) * (center - a).dot(normal) < 0:
            return False
    return True


def _slot(obj, material):
    names = [m.name for m in obj.data.materials]
    if material.name not in names:
        obj.data.materials.append(material)
        return len(names)
    return names.index(material.name)
