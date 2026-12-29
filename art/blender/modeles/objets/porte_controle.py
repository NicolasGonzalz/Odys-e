"""La porte d'acier de la salle de contrôle, 3 m sur 3 : elle monte dans le mur quand le courant est revenu. Deux faces, ±x."""
from lowpoly.grand_bunker.colors import palette
from lowpoly.quads import UP, Quads
from lowpoly.sign import lettering

OUTLINE = False
VIEW = (-1.0, 0.4, 0.3)
AXES = ((1, 0, 0), (0, 1, 0), UP)


def build():
    c, quads = palette(), Quads()
    quads.box((0, 0, 1.5), AXES, (0.18, 2.96, 3.0), c["iron_dark"])
    for way in (-1, 1):
        x = way * 0.12
        for y in (-0.74, 0.74):
            for z, high in ((0.62, 1.0), (2.3, 1.2)):
                quads.box((x, y, z), AXES, (0.08, 1.36, high), c["iron"])
        quads.box((x, 0, 1.4), AXES, (0.10, 2.96, 0.36), c["black"])
        for k in range(6):
            quads.box((way * 0.175, -1.22 + 0.49 * k, 1.4), AXES, (0.02, 0.24, 0.36), c["yellow"])
        quads.box((way * 0.17, 0, 2.3), AXES, (0.06, 0.26, 0.26), c["red"])
    return [quads.build("porte")]
