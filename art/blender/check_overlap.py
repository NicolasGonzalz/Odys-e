"""Cherche les faces superposées d'un modèle : même plan, même sens, couleurs différentes. En jeu, elles clignotent.

    blender -b -t 2 --python art/blender/check_overlap.py -- [dossier ou noms]     # sans nom : tous les modèles"""
import sys
from collections import defaultdict
from pathlib import Path

import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))

from lowpoly.overlap import overlapping  # noqa: E402

SOURCES = Path(__file__).resolve().parent / "sources"
SEEN_M2, SHOWN = 0.004, 4
AIRBORNE = ("feuille", "feuillage", "flocon", "contour")


def surfaces(objects):
    """(points, faces, normales, couleurs) de tout le modèle, dans le repère du monde."""
    points, faces, normals, colors = [], [], [], []
    for obj in objects:
        mesh, matrix = obj.data, obj.matrix_world
        turn, start, uvs = matrix.to_3x3(), len(points), mesh.uv_layers.active
        points += [matrix @ v.co for v in mesh.vertices]
        for polygon in mesh.polygons:
            material = mesh.materials[polygon.material_index] if mesh.materials else None
            name = material.name if material else ""
            if polygon.area < SEEN_M2 or any(word in name for word in AIRBORNE):
                continue
            faces.append([start + v for v in polygon.vertices])
            normals.append((turn @ polygon.normal).normalized())
            spot = tuple(round(c, 2) for c in uvs.data[polygon.loop_start].uv) if uvs else ()
            colors.append((name, spot))
    return points, faces, normals, colors


def overlaps(points, faces, normals, colors):
    """{(couleur, couleur): [points]} des faces qui se recouvrent dans le même plan."""
    found = defaultdict(list)
    for index, other, probe in overlapping(points, faces, normals, colors):
        found[tuple(sorted((str(colors[index]), str(colors[other]))))].append(probe)
    return found


def check(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    found = overlaps(*surfaces([o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render]))
    print(f"OVERLAP {path.parent.name}/{path.stem} {sum(map(len, found.values()))}")
    for pair, spots in sorted(found.items(), key=lambda item: -len(item[1]))[:SHOWN]:
        print(f"OVERLAP     {len(spots)} fois, par ex. en {tuple(round(c, 2) for c in spots[0])} et {tuple(round(c, 2) for c in spots[-1])}")


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for path in sorted(SOURCES.rglob("*.blend")):
        if not names or path.stem in names or path.parent.name in names:
            check(path)
    sys.stdout.flush()


if __name__ == "__main__":
    main()
