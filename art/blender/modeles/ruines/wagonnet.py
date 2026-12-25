"""Wagonnet de mine renversé, sa charge de glace répandue. 2,4 m de long."""
from lowpoly.materials import flat_material
from lowpoly.rock import rock
from lowpoly.shading import blotches
from lowpoly.shapes import box, cylinder, wedge

CENTERED = False


def build():
    steel, dark = flat_material("tole_wagonnet", (0.42, 0.36, 0.34)), flat_material("tole_sombre", (0.24, 0.24, 0.28))
    rust, ice = flat_material("rouille", (0.55, 0.30, 0.18)), flat_material("glace", (0.52, 0.76, 0.92), emission=0.15)
    parts = [blotches(wedge("caisse", 2.0, (1.15, 1.0), (1.15, 1.0), steel, location=(-1.0, 0, 0.72), rotation_deg=(62, 0, 0)), rust, 5, 0.5, seed=2),
             box("dedans", (1.8, 0.10, 0.85), dark, location=(0, 0.50, 0.95), rotation_deg=(62, 0, 0))]
    for x in (-0.65, 0.65):
        for z in (0.35, 1.15):
            parts.append(cylinder(f"roue_{x}_{z}", 0.24, 0.12, dark, vertices=10, location=(x, -0.62 - z * 0.12, z), rotation_deg=(62, 0, 0)))
    for k, (x, y, s) in enumerate(((-0.5, 1.2, 0.34), (0.2, 1.4, 0.42), (0.8, 1.05, 0.28), (0.0, 1.95, 0.24), (-0.9, 1.7, 0.2))):
        parts.append(_chunk(k, x, y, s, ice))
    return parts


def _chunk(k, x, y, size, ice):
    chunk = rock(f"glace_{k}", (size, size * 0.8, size * 0.8), ice, count=14, seed=k)
    chunk.location = (x, y, size * 0.45)
    return chunk
