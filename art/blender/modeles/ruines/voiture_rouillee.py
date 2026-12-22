"""Voiture abandonnée : carrosserie rouillée, vitres sombres, roues à plat, mousse sur le toit et
le capot. Les routes bloquées de la zone 1, les avenues de la ville.

Longueur ~4,2 m.
"""
from lowpoly.materials import flat_material
from lowpoly.shapes import blob, box, cylinder, roughen, taper

WHEELS = [(1.3, 0.78), (1.3, -0.78), (-1.3, 0.78), (-1.3, -0.78)]


def build():
    paint = flat_material("peinture_passee", (0.38, 0.46, 0.50))
    body = roughen(box("caisse", (4.2, 1.75, 0.75), paint, location=(0, 0, 0.62)), 0.03, seed=1)
    cabin = box("habitacle", (2.2, 1.6, 0.6), paint, location=(-0.25, 0, 1.28))
    taper(cabin, 2, -1, 0.72)
    glass = flat_material("vitre", (0.10, 0.13, 0.15))
    windows = box("vitres", (2.25, 1.62, 0.36), glass, location=(-0.25, 0, 1.3))
    taper(windows, 2, -1, 0.72)
    rust = flat_material("rouille")
    patches = [roughen(box(f"rouille_{i}", size, rust, location=at), 0.02, seed=i)
               for i, (size, at) in enumerate([((1.0, 1.77, 0.3), (1.5, 0, 0.5)),
                                               ((0.8, 1.77, 0.25), (-1.6, 0, 0.42))])]
    tyre = flat_material("pneu", (0.10, 0.10, 0.10))
    wheels = [cylinder(f"roue_{i}", 0.34, 0.24, tyre, vertices=8, location=(x, y, 0.3),
                       rotation_deg=(90, 0, 0)) for i, (x, y) in enumerate(WHEELS)]
    moss = flat_material("mousse")
    mosses = [blob("mousse_toit", 0.55, moss, scale=(1.4, 1.1, 0.25), location=(-0.3, 0.1, 1.6)),
              blob("mousse_capot", 0.5, moss, scale=(1.0, 1.2, 0.25), location=(1.5, -0.2, 1.0))]
    return [body, cabin, windows, *patches, *wheels, *mosses]
