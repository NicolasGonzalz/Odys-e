"""Une armoire électrique du grand bunker : porte ouverte, disjoncteurs, grosse manette. Contre un mur, face à +x."""
from lowpoly.grand_bunker.colors import palette
from lowpoly.quads import UP, Quads
from mathutils import Vector

OUTLINE = False
CENTERED = False
ICON = True
VIEW = (1.0, 0.5, 0.35)
AXES = ((1, 0, 0), (0, 1, 0), UP)


def build():
    c, quads = palette(), Quads()
    quads.box((0.05, 0, 0.1), AXES, (0.4, 1.3, 0.2), c["dark"])
    quads.box((0.02, 0, 1.25), AXES, (0.30, 1.2, 2.1), c["iron"])
    quads.box((0.18, 0, 1.25), AXES, (0.03, 1.04, 1.94), c["iron_dark"])
    swing = Vector((0.80, 0.60, 0)).normalized()                                     # la porte, ouverte aux trois quarts
    quads.box(Vector((0.18, 0.60, 1.25)) + swing * 0.52, (swing, Vector((-swing.y, swing.x, 0)), UP), (1.04, 0.05, 1.98), c["iron"])
    quads.box(Vector((0.18, 0.60, 1.75)) + swing * 0.52 + Vector((swing.y, -swing.x, 0)) * 0.035, (swing, Vector((-swing.y, swing.x, 0)), UP), (0.36, 0.02, 0.36), c["yellow"])
    for row in range(3):
        for k in range(6):
            if (row, k) in ((1, 4), (2, 1)):
                continue
            quads.box((0.23, -0.40 + 0.13 * k, 0.55 + 0.27 * row), AXES, (0.08, 0.10, 0.18), c["black"])
            quads.box((0.28, -0.40 + 0.13 * k, 0.51 + 0.27 * row), AXES, (0.04, 0.04, 0.07), c["yellow" if (row + k) % 5 else "red"])
    quads.box((0.24, 0, 1.72), AXES, (0.10, 0.34, 0.52), c["black"])
    quads.beam((0.30, -0.09, 1.60), (0.46, -0.09, 1.42), 0.05, c["red"])
    quads.beam((0.30, 0.09, 1.60), (0.46, 0.09, 1.42), 0.05, c["red"])
    quads.beam((0.46, -0.13, 1.42), (0.46, 0.13, 1.42), 0.06, c["red"])
    for y in (-0.4, -0.2, 0.3):
        quads.beam((0.0, y, 2.3), (0.0, y, 2.74), 0.08, c["iron_dark"])     # les câbles montent, puis rentrent dans le mur
        quads.beam((0.04, y, 2.7), (-0.4, y, 2.7), 0.08, c["iron_dark"])
    return [quads.build("armoire")]
