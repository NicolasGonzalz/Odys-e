"""La cave de décontamination, sous une des grandes serres : le plancher de béton a cédé et l'on tombe au milieu de
l'arène du Décontamineur. Carrelage jauni, portique de douches, cuves encore pleines, champignons ; un escalier de
service remonte dehors, vers +x.

Repère : x selon la longueur de la serre, z = 0 au sol de la cave ; la dalle de la serre est à 6,6 m. Les volumes de
collision (tools/worldgen/elements.json) sont produits par `colliders()` : python3 <ce fichier> les affiche.
"""
import json
import math

LONG, WIDE, HIGH = 26.0, 18.0, 6.0
SLAB = 0.6                    # épaisseur du plancher de la serre
TOP = HIGH + SLAB
HOLE_X, HOLE_Y = 7.0, 6.0     # l'ouverture par où l'on tombe
WALL = 0.5
STAIR_W, RISE, RUN = 3.0, 0.2, 0.385
STEPS = round(TOP / RISE)
DOOR_H = 3.0
BURIED = 0.4                  # épaisseur du sol, sous z = 0
FOOT = 0.02                   # le modèle descend de 2 cm sous le sol (gravats)
OPEN_X = 18.0                 # à partir d'ici l'escalier est à ciel ouvert, bordé de dalles
CURB = 2.2                    # largeur de ces dalles
PILLARS = [(-7.0, -5.0), (-7.0, 5.0), (7.0, -5.0), (7.0, 5.0)]
TANKS = [(-10.6, -6.2), (-10.6, 6.2), (0.0, -7.4), (0.0, 7.4)]
STAIR_X = LONG / 2 + WALL     # pied de l'escalier

OUTLINE = False
CENTERED = False
VIEW = (-0.6, -0.8, 1.2)


def colliders():
    """[(forme, taille, centre)] : sol, murs, plancher percé, escalier, piliers et cuves."""
    side = (LONG - HOLE_X) / 2
    edge = (WIDE - HOLE_Y) / 2
    jamb = (WIDE - STAIR_W) / 2
    end = STAIR_X + STEPS * RUN
    boxes = [("cube", (LONG + 2, WIDE + 2, BURIED), (0, 0, -BURIED / 2)),
             ("cube", (WALL, WIDE, HIGH), (-LONG / 2 - WALL / 2, 0, HIGH / 2))]
    for way in (-1, 1):
        boxes += [("cube", (LONG + 1, WALL, HIGH), (0, way * (WIDE / 2 + WALL / 2), HIGH / 2)),
                  ("cube", (WALL, jamb, HIGH), (LONG / 2 + WALL / 2, way * (STAIR_W + jamb) / 2, HIGH / 2)),
                  ("cube", (side, WIDE, SLAB), (way * (HOLE_X + side) / 2, 0, HIGH + SLAB / 2)),
                  ("cube", (HOLE_X, edge, SLAB), (0, way * (HOLE_Y + edge) / 2, HIGH + SLAB / 2)),
                  ("cube", (OPEN_X - STAIR_X, 0.4, TOP - 0.1), ((OPEN_X + STAIR_X) / 2, way * (STAIR_W / 2 + 0.2), TOP / 2)),
                  ("cube", (end - OPEN_X, 0.4, TOP + 0.9), ((end + OPEN_X) / 2, way * (STAIR_W / 2 + 0.2), (TOP + 0.9) / 2)),
                  ("cube", (end + CURB - OPEN_X, CURB, SLAB), ((end + CURB + OPEN_X) / 2, way * (STAIR_W / 2 + 0.4 + CURB / 2), TOP - SLAB / 2))]
    boxes.append(("cube", (CURB, STAIR_W + 0.8, SLAB), (end + CURB / 2, 0, TOP - SLAB / 2)))
    boxes.append(("cube", (WALL, STAIR_W, HIGH - DOOR_H), (LONG / 2 + WALL / 2, 0, (HIGH + DOOR_H) / 2)))
    boxes += [("cube", (RUN, STAIR_W, RISE * (k + 1)), (STAIR_X + RUN * (k + 0.5), 0, RISE * (k + 1) / 2)) for k in range(STEPS)]
    boxes += [("cylinder", (1.1, 1.1, HIGH), (x, y, HIGH / 2)) for x, y in PILLARS]
    boxes += [("cylinder", (2.8, 2.8, 4.2), (x, y, 2.1)) for x, y in TANKS]
    return boxes


def as_elements():
    """Les mêmes, dans le repère du modèle exporté (son pied est le dessous du sol)."""
    return [{"shape": shape, "size": [round(v, 3) for v in size], "offset": [round(at[0], 3), round(at[1], 3), round(at[2] + FOOT, 3)]}
            for shape, size, at in colliders()]


def build():
    from lowpoly.decontamination import cellar_parts
    return cellar_parts(sys_module())


def sys_module():
    import types
    return types.SimpleNamespace(**{k: v for k, v in globals().items() if k.isupper()})


if __name__ == "__main__":
    print(json.dumps(as_elements()))
