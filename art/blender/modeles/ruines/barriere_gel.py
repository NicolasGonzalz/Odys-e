"""Barrière de police rouillée, plantée de travers dans la neige du lac gelé. 2,6 m de long selon y."""
import random

from lowpoly.materials import flat_material
from lowpoly.quads import Quads
from lowpoly.snowy import blanket, drift

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.5, 0.4)


def build():
    rng, quads = random.Random(1), Quads()
    rust = flat_material("rouille", (0.42, 0.26, 0.20))
    lean = lambda y, z: (0.22 * z, y, z + 0.10 * y)  # noqa: E731
    for a, b in ((lean(-1.3, 0), lean(-1.3, 1.0)), (lean(1.3, 0), lean(1.3, 1.0)), (lean(-1.2, 1.1), lean(1.2, 1.1)), (lean(-1.3, 0.25), lean(1.3, 0.25)),
                 (lean(-1.3, 1.0), lean(-1.2, 1.1)), (lean(1.3, 1.0), lean(1.2, 1.1))):
        quads.beam(a, b, 0.07, rust)
    for k in range(9):
        if k != 5:
            quads.beam(lean(-1.04 + 0.26 * k, 0.25), lean(-1.04 + 0.26 * k, 1.1), 0.035, rust)
    top = [lean(-1.2, 1.13), lean(1.2, 1.13)]
    blanket(quads, [(top[0][0] - 0.05, top[0][1], top[0][2]), (top[0][0] + 0.05, top[0][1], top[0][2]), (top[1][0] + 0.05, top[1][1], top[1][2]), (top[1][0] - 0.05, top[1][1], top[1][2])], 0.08, rng, (1, 5), 0.2)
    drift(quads, (0.05, 0.4, -0.02), (1.3, 2.4, 0.28), rng)
    return [quads.build("barriere_gel")]
