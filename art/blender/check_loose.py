"""Cherche les morceaux en l'air d'un modèle : chaque pièce doit toucher le sol, ou une pièce qui y mène.

    blender -b -t 2 --python art/blender/check_loose.py -- [dossier ou noms]     # sans nom : tous les modèles

Deux pièces se touchent si leurs surfaces se croisent ou sont à moins de GAP_M l'une de l'autre."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources"
ELEMENTS = json.loads((HERE.parents[1] / "tools" / "worldgen" / "elements.json").read_text(encoding="utf-8"))
SINK = {spec["mesh"]: spec.get("sink_m", 0) for spec in ELEMENTS.values() if isinstance(spec, dict) and spec.get("mesh")}
AIRBORNE = ("feuille", "feuillage", "flocon", "lumineux", "lueur")  # feuillage, neige, étincelles, spores : en l'air exprès
GAP_M, GROUND_M = 0.025, 0.12
SEEN_GAP_M, SHOWN = 0.04, 5  # un vide plus petit ne se voit pas en jeu


class Piece:
    """Un morceau de maillage d'un seul tenant."""

    def __init__(self, points, faces, material):
        self.points, self.faces, self.material = points, faces, material
        self.low = Vector([min(p[i] for p in points) for i in range(3)])
        self.high = Vector([max(p[i] for p in points) for i in range(3)])
        self.tree = BVHTree.FromPolygons(points, faces)

    def touches(self, other):
        if any(self.low[i] > other.high[i] + GAP_M or other.low[i] > self.high[i] + GAP_M for i in range(3)):
            return False
        if self.tree.overlap(other.tree):
            return True
        return _near(self, other) or _near(other, self)


def _near(one, other):
    """Un sommet ou un milieu de face de `one` contre la surface de `other`, ou dans son volume."""
    probes = one.points + [sum((one.points[i] for i in face), Vector()) / len(face) for face in one.faces]
    return any(other.tree.find_nearest(p, GAP_M)[0] is not None for p in probes)


def pieces_of(obj):
    """Les morceaux d'un objet : sommets confondus soudés, puis faces reliées par un sommet."""
    matrix, mesh = obj.matrix_world, obj.data
    ids, points, faces = {}, [], []
    remap = []
    for vertex in mesh.vertices:
        point = matrix @ vertex.co
        key = tuple(round(c, 4) for c in point)
        if key not in ids:
            ids[key] = len(points)
            points.append(point)
        remap.append(ids[key])
    parent = list(range(len(points)))
    for polygon in mesh.polygons:
        face = list(dict.fromkeys(remap[v] for v in polygon.vertices))
        if len(face) < 3:
            continue
        faces.append((face, polygon.material_index))
        for v in face[1:]:
            parent[_root(parent, v)] = _root(parent, face[0])
    groups = {}
    for face, material in faces:
        groups.setdefault(_root(parent, face[0]), []).append((face, material))
    return [_piece(points, group, mesh) for group in groups.values()]


def _root(parent, v):
    while parent[v] != v:
        parent[v] = parent[parent[v]]
        v = parent[v]
    return v


def _piece(points, group, mesh):
    local = {v: k for k, v in enumerate(dict.fromkeys(v for face, _ in group for v in face))}
    material = mesh.materials[group[0][1]].name if mesh.materials and mesh.materials[group[0][1]] else "?"
    return Piece([points[v] for v in local], [[local[v] for v in face] for face, _ in group], material)


def split_held(pieces, ground):
    """(ce qui tient au sol, ce qu'aucun chemin de contacts n'y relie)."""
    floor = max(min(p.low.z for p in pieces), ground) + GROUND_M
    held, waiting = [p for p in pieces if p.low.z <= floor], [p for p in pieces if p.low.z > floor]
    todo = list(held)
    while todo and waiting:
        caught, waiting = _caught(todo.pop(), waiting)
        held += caught
        todo += caught
    return held, waiting


def _caught(support, waiting):
    caught, left = [], []
    for piece in waiting:
        (caught if piece.touches(support) else left).append(piece)
    return caught, left


def clusters(waiting):
    """Les morceaux en l'air, regroupés quand ils se tiennent entre eux."""
    groups = []
    while waiting:
        group, waiting = [waiting[0]], waiting[1:]
        for piece in group:  # s'allonge pendant le parcours
            caught, waiting = _caught(piece, waiting)
            group += caught
        groups.append(group)
    return groups


def gap_to(group, support):
    """Le vide (m) entre un groupe et `support`, l'arbre de tout ce qui tient."""
    return min(support.find_nearest(p)[3] or 0.0 for piece in group for p in piece.points[:60])


def tree_of(pieces):
    points, faces = [], []
    for piece in pieces:
        faces += [[v + len(points) for v in face] for face in piece.faces]
        points += piece.points
    return BVHTree.FromPolygons(points, faces)


def check(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render]
    meshes = [o for o in meshes if o.data.polygons]
    pieces = [piece for o in meshes for piece in pieces_of(o) if not any(word in piece.material for word in AIRBORNE)]
    held, waiting = split_held(pieces, SINK.get(f"{path.parent.name}/{path.stem}", 0.0)) if pieces else ([], [])
    if not held:
        return
    support = tree_of(held)
    seen = [(gap_to(group, support), group) for group in clusters(waiting)]
    seen = sorted(((gap, g) for gap, g in seen if gap > SEEN_GAP_M), key=lambda found: -found[0] * _size(found[1]).length)
    print(f"LOOSE {path.parent.name}/{path.stem} {len(seen)}")
    for gap, group in seen[:SHOWN]:
        low = [min(p.low[i] for p in group) for i in range(3)]
        middle = tuple(round(v + s / 2, 2) for v, s in zip(low, _size(group)))
        print(f"LOOSE     vide {gap:.2f} m, {len(group)} pièce(s) {group[0].material} en {middle}, taille {tuple(round(s, 2) for s in _size(group))}")


def _size(group):
    return Vector([max(p.high[i] for p in group) - min(p.low[i] for p in group) for i in range(3)])


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for path in sorted(SOURCES.rglob("*.blend")):
        if not names or path.stem in names or path.parent.name in names:
            check(path)
    sys.stdout.flush()


if __name__ == "__main__":
    main()
