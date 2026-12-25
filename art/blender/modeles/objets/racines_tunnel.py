"""Les racines qui ferment le tunnel du grand bunker, tant que la muraille tient : 5,2 m de large, 4,2 m de haut."""
import random

from lowpoly.grand_bunker.colors import palette
from lowpoly.grand_bunker.growth import root, shelf_fungus

OUTLINE = False
CENTERED = False
VIEW = (-1.0, 0.35, 0.25)
HALF, HIGH = 2.6, 4.2


def build():
    rng, c, parts = random.Random(77), palette(), []
    for k in range(17):
        a, b = rng.uniform(-HALF, HALF), rng.uniform(-HALF, HALF)
        x = rng.uniform(-0.9, 0.9)
        parts.append(root(f"bouchon_{k}", [(x, a, 0.0), (x - rng.uniform(-0.3, 0.5), (a + b) / 2, HIGH / 2), (x + rng.uniform(-0.2, 0.3), b, HIGH)], rng.uniform(0.30, 0.52), c["bark"], rng))
    for k in range(5):
        z = 0.7 + 0.7 * k
        parts.append(root(f"travers_{k}", [(rng.uniform(-0.6, 0.3), -HALF, z + rng.uniform(-0.4, 0.4)), (-0.6, 0, z), (rng.uniform(-0.6, 0.3), HALF, z + rng.uniform(-0.4, 0.4))], 0.28, c["bark"], rng))
    for k, (y, z) in enumerate(((-1.6, 1.0), (0.4, 2.2), (1.7, 1.3))):
        parts += shelf_fungus(f"polypore_{k}", (-1.05, y, z), (-1, 0, 0), 1.0, c, rng)
    return parts
