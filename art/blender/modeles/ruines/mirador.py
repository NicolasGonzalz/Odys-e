"""Mirador d'acier : quatre pieds croisillonnés, une plateforme, une cabine et son projecteur. 11 m de haut. Regarde +x.

Référence : art/concepts/ambiances/zone-4-site-des-portes-lieux.jpeg (L'Avant-poste)."""
from lowpoly.materials import flat_material
from lowpoly.quads import UP, Quads

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.6, 0.25)
AXES = ((1, 0, 0), (0, 1, 0), UP)
FOOT, TOP, DECK = 1.9, 1.35, 7.4


def build():
    quads = Quads()
    steel, rust = flat_material("acier_mirador", (0.35, 0.27, 0.25)), flat_material("rouille", (0.50, 0.27, 0.16))
    sheet, roof = flat_material("tole_mirador", (0.42, 0.40, 0.40)), flat_material("toit_mirador", (0.30, 0.31, 0.35))
    lamp = flat_material("projecteur", (1.0, 0.94, 0.75), emission=1.5)
    levels = [-0.4, 1.9, 4.6, DECK]
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]

    def leg(corner, z):
        reach = FOOT + (TOP - FOOT) * (z + 0.4) / (DECK + 0.4)
        return (corner[0] * reach, corner[1] * reach, z)

    for a, b in zip(corners, corners[1:] + corners[:1]):
        quads.beam(leg(a, levels[0]), leg(a, DECK), 0.24, steel)
        for low, high in zip(levels, levels[1:]):
            quads.beam(leg(a, low), leg(b, high), 0.10, rust)
            quads.beam(leg(b, low), leg(a, high), 0.10, steel)
            quads.beam(leg(a, high), leg(b, high), 0.14, steel)
    quads.box((0, 0, DECK + 0.1), AXES, (4.4, 4.4, 0.2), steel)
    for a, b in zip(corners, corners[1:] + corners[:1]):
        for z in (0.65, 1.15):
            quads.beam((a[0] * 2.1, a[1] * 2.1, DECK + z), (b[0] * 2.1, b[1] * 2.1, DECK + z), 0.08, rust)
        quads.beam((a[0] * 2.1, a[1] * 2.1, DECK), (a[0] * 2.1, a[1] * 2.1, DECK + 1.2), 0.10, steel)
        quads.beam((a[0] * 1.2, a[1] * 1.2, DECK), (a[0] * 1.2, a[1] * 1.2, DECK + 3.0), 0.14, steel)
    for x, y, size in ((-1.2, 0, (0.08, 2.4, 2.6)), (0, -1.2, (2.4, 0.08, 1.3)), (0, 1.2, (2.4, 0.08, 1.3)), (1.2, 0, (0.08, 2.4, 1.1))):
        quads.box((x, y, DECK + 0.2 + size[2] / 2), AXES, size, sheet)
    quads.box((0, 0, DECK + 3.1), AXES, (3.3, 3.3, 0.18), roof)
    quads.box((0, 0, DECK + 3.3), AXES, (2.2, 2.2, 0.28), roof)
    quads.box((2.0, 0, DECK + 1.6), AXES, (0.5, 0.7, 0.7), steel)
    quads.beam((2.0, 0, DECK + 1.1), (2.0, 0, DECK + 1.3), 0.16, steel)  # posé sur la rambarde
    quads.box((2.27, 0, DECK + 1.6), AXES, (0.06, 0.55, 0.55), lamp)
    for k in range(18):
        z = 0.3 + 0.4 * k
        quads.beam((-FOOT - 0.1, -0.28, z), (-FOOT - 0.1, 0.28, z), 0.06, rust)
    for y in (-0.28, 0.28):
        quads.beam((-FOOT - 0.1, y, -0.3), (-FOOT - 0.1, y, DECK), 0.07, steel)
    return [quads.build("mirador")]
