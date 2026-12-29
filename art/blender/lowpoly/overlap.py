"""Faces superposées : même plan, même sens, couleurs différentes. Le jeu ne sait pas laquelle montrer, et elles clignotent."""
from mathutils.bvhtree import BVHTree

SAME_PLANE_M, SAME_WAY = 0.0015, 0.999
LIFT_M, LIFT_SHARE, PASSES = 0.006, 0.003, 4  # écart entre deux faces : 6 mm, moins sur un petit objet


def overlapping(points, faces, normals, colors):
    """Les couples (face, autre, point) qui se recouvrent dans le même plan, et n'ont pas la même couleur."""
    tree = BVHTree.FromPolygons(points, faces)
    for index, face in enumerate(faces):
        if colors[index] is None:
            continue
        middle = sum((points[v] for v in face[1:]), points[face[0]].copy()) / len(face)
        for probe in [middle] + [middle.lerp(points[v], 0.7) for v in face]:
            for _spot, _normal, other, _gap in tree.find_nearest_range(probe, SAME_PLANE_M):
                if other != index and colors[other] not in (None, colors[index]) and normals[other].dot(normals[index]) > SAME_WAY:
                    yield index, other, probe


def separate_overlaps(model, skip=("feuille", "feuillage", "contour")):
    """Avance de quelques millimètres la plus petite des deux faces. Renvoie le nombre de faces avancées."""
    mesh, moved = model.data, 0
    lift = min(LIFT_M, LIFT_SHARE * max(model.dimensions))
    names = [m.name if m else "" for m in mesh.materials] or [""]
    colors = [None if any(word in names[p.material_index] for word in skip) else p.material_index for p in mesh.polygons]
    for _ in range(PASSES):
        points, normals = [v.co.copy() for v in mesh.vertices], [p.normal.copy() for p in mesh.polygons]
        front = set()
        for index, other, _probe in overlapping(points, [list(p.vertices) for p in mesh.polygons], normals, colors):
            front.add(min(index, other, key=lambda f: (round(mesh.polygons[f].area, 5), f)))
        if not front:
            break
        pushes = {(v, tuple(round(c, 2) for c in normals[f])): normals[f] for f in front for v in mesh.polygons[f].vertices}
        for (vertex, _way), normal in pushes.items():  # une seule fois par sommet et par direction
            mesh.vertices[vertex].co += normal * lift
        mesh.update()
        moved += len(front)
    return moved
