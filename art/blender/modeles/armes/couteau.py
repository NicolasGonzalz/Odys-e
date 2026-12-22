"""Couteau : l'arme et l'outil du début (dépecer, couper des fibres, se défendre).

Référence : art/concepts/objets/outils-et-ressources.png (les deux couteaux).
Lame à dos droit et pointe relevée, fil plus clair, taches de rouille ; petite garde ; manche en
bois à deux rivets. Debout, pointe en haut, tranchant vers -x. Longueur 0,26 m.
"""
import bpy

from lowpoly.finish import outward_normals
from lowpoly.materials import flat_material
from lowpoly.shapes import bevel, box, cylinder
from lowpoly.tool_parts import TOOL_COLORS, haft, material, rust_spots

ICON = True
VIEW = (0.0, -1.0, 0.15)
OUTLINE_THICKNESS = 0.002  # petit objet : trait plus fin, sinon il bave à la pointe
PREVIEW_ROTATION_DEG = (0, 30, 0)

HANDLE = 0.11
BLADE_BASE = HANDLE + 0.012

# Tranches de la lame, de la garde à la pointe : (z, tranchant x, arête de l'émouture x, dos x).
# Dos droit, ventre courbe qui remonte ; la dernière tranche est la pointe elle-même.
BLADE = [(0.0, -0.022, -0.010, 0.014), (0.035, -0.0235, -0.011, 0.014), (0.070, -0.0235, -0.011, 0.014),
         (0.100, -0.020, -0.009, 0.0135), (0.125, -0.0145, -0.006, 0.010), (0.143, -0.0085, -0.003, 0.004)]
TIP = (0.158, -0.004)
HALF_THICK = 0.0030  # demi-épaisseur entre l'émouture et le dos


def _blade():
    """Lame en facettes franches : fil clair (l'émouture), plat plus sombre, dos sombre."""
    vertices, faces, shades = [], [], []
    for z, edge, ridge, spine in BLADE:
        half = HALF_THICK * (1.0 - 0.5 * z / TIP[0])
        vertices += [(edge, 0, z), (ridge, -half, z), (spine, -half, z), (spine, half, z), (ridge, half, z)]
    vertices.append((TIP[1], 0, TIP[0]))
    last = len(BLADE) - 1
    for k in range(len(BLADE)):
        ring = [k * 5 + n for n in range(5)]
        for n in range(5):
            a, b = ring[n], ring[(n + 1) % 5]
            faces.append((a, b, b + 5, a + 5) if k < last else (a, b, len(vertices) - 1))
            shades.append((0, 1, 2, 1, 0)[n])
    faces.append((0, 1, 2, 3, 4))
    shades.append(2)
    mesh = bpy.data.meshes.new("lame")
    mesh.from_pydata([(x, y, BLADE_BASE + z) for x, y, z in vertices], [], faces)
    blade = bpy.data.objects.new("lame", mesh)
    bpy.context.scene.collection.objects.link(blade)
    for name in ("metal_clair", "metal", "metal_sombre"):
        mesh.materials.append(material(name))
    for polygon, shade in zip(mesh.polygons, shades):
        polygon.material_index = shade
    outward_normals(blade)
    spots = rust_spots("rouille", [(0.006, BLADE_BASE + 0.03, 0.005), (0.002, BLADE_BASE + 0.082, 0.0035)],
                       lambda _: HALF_THICK, seed=3)
    return [blade] + spots


def build():
    parts, _, _ = haft("manche", HANDLE, 0.013, 0.012, bend=0.002, seed=6, bare=(0.1, 0.9))
    for i, z in enumerate((0.035, 0.08)):
        for side in (-1, 1):
            parts.append(cylinder(f"rivet_{i}_{side}", 0.0035, 0.003, material("metal_clair"),
                                  vertices=6, location=(0.0, side * 0.0115, z),
                                  rotation_deg=(90, 0, 0)))
    guard = box("garde", (0.042, 0.016, 0.01), flat_material("couteau_garde",
                                                               TOOL_COLORS["metal_sombre"]),
                location=(-0.002, 0, HANDLE + 0.005))
    return parts + [bevel(guard, 0.002)] + _blade()
