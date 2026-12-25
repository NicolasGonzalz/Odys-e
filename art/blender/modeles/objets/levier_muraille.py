"""Le bras du levier de la muraille : la barre et sa poignée rouge. Son axe est en bas ; le client le bascule vers +x."""
from lowpoly.grand_bunker.colors import palette
from lowpoly.quads import UP, Quads
from lowpoly.shapes import cylinder

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.5, 0.3)
AXES = ((1, 0, 0), (0, 1, 0), UP)


def build():
    c, quads = palette(), Quads()
    for way in (-0.09, 0.09):
        quads.box((0, way, 0.5), AXES, (0.10, 0.05, 1.0), c["iron"])
    quads.box((0, 0, 0.55), AXES, (0.08, 0.22, 0.08), c["iron_dark"])
    return [quads.build("bras"), cylinder("axe", 0.10, 0.30, c["steel"], vertices=10, location=(0, 0, 0.1), rotation_deg=(90, 0, 0)),
            cylinder("poignee", 0.07, 0.56, c["red"], vertices=8, location=(0, 0, 1.02), rotation_deg=(90, 0, 0))]
