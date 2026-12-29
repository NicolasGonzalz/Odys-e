"""Un battant de la porte du wagon (lowpoly/grand_bunker/wagon.py) : 1,5 m de large, sa vitre, son joint. Face à +x. Le client
en pose deux et les fait coulisser (ride_view.gd)."""
from lowpoly.grand_bunker.colors import palette
from lowpoly.quads import UP, Quads

OUTLINE = False
VIEW = (1.0, 0.5, 0.3)
AXES = ((1, 0, 0), (0, 1, 0), UP)
WIDE, HIGH, SILL, HEAD = 1.5, 2.92, 1.15, 2.35


def build():
    c, quads = palette(), Quads()
    for z0, z1 in ((0.0, SILL), (HEAD, HIGH)):
        quads.box((0, 0, (z0 + z1) / 2), AXES, (0.06, WIDE, z1 - z0), c["iron"])
    for y in (-WIDE / 2 + 0.16, WIDE / 2 - 0.16):
        quads.box((0, y, (SILL + HEAD) / 2), AXES, (0.06, 0.32, HEAD - SILL), c["iron"])
    for way in (-1, 1):
        quads.box((way * 0.035, 0, 0.62), AXES, (0.02, WIDE - 0.1, 0.22), c["yellow"])
        quads.box((way * 0.045, WIDE / 2 - 0.2, 1.3), AXES, (0.03, 0.05, 0.5), c["iron_dark"])
    return [quads.build("battant")]
