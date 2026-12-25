"""Ce qui traîne dans les salles : caisses, fûts, bancs, valises, tuyaux, papiers, panneaux écrits."""
import math

from mathutils import Vector

from ..materials import flat_material
from ..organic import tube
from ..quads import UP
from ..shapes import cylinder
from ..sign import lettering
from .shell import AXES

SIGN_INK = (0.86, 0.87, 0.88)


def turned(angle):
    return Vector((math.cos(angle), math.sin(angle), 0)), Vector((-math.sin(angle), math.cos(angle), 0)), UP


def crate(quads, colors, x, y, side, high, z=0.0):
    """Une caisse de bois cerclée de planches, comme dans les Hangars de la planche."""
    quads.box((x, y, z + high / 2), AXES, (side - 0.12, side - 0.12, high - 0.06), colors["wood_dark"])
    for a in (-1, 1):
        for b in (-1, 1):
            quads.box((x + a * (side / 2 - 0.09), y + b * (side / 2 - 0.09), z + high / 2), AXES, (0.18, 0.18, high), colors["wood"])
        for level in (0.1, high / 2, high - 0.1):
            quads.box((x + a * (side / 2 - 0.05), y, z + level), AXES, (0.09, side - 0.3, 0.2), colors["wood"])
            quads.box((x, y + a * (side / 2 - 0.05), z + level), AXES, (side - 0.3, 0.09, 0.2), colors["wood"])
    for k in range(3):
        quads.box((x + (k - 1) * side / 3.2, y, z + high - 0.02), AXES, (side / 3.6, side - 0.2, 0.06), colors["wood"])


def barrel(name, x, y, colors, blue=False):
    body = colors["blue" if blue else "rust"]
    return [cylinder(f"fut_{name}", 0.36, 1.05, body, vertices=12, location=(x, y, 0.525)),
            *[cylinder(f"fut_{name}_{z}", 0.385, 0.06, colors["rust_dark"], vertices=12, location=(x, y, z)) for z in (0.1, 0.4, 0.72, 1.0)]]


def bench(quads, colors, x, y):
    for dx in (-0.22, 0.0, 0.22):
        quads.box((x + dx, y, 0.5), AXES, (0.18, 3.0, 0.07), colors["wood"])
    for dy in (-1.1, 1.1):
        quads.box((x, y + dy, 0.235), AXES, (0.6, 0.12, 0.47), colors["iron_dark"])


def suitcase(quads, colors, x, y, angle, tone, fallen=False):
    """Une valise debout, ou tombée à plat."""
    axes = turned(angle)
    size, z = ((0.7, 0.5, 0.24), 0.12) if fallen else ((0.7, 0.24, 0.5), 0.25)
    quads.box((x, y, z), axes, size, colors[tone])
    for way in (-0.22, 0.22):
        quads.box(Vector((x, y, z)) + axes[0] * way, axes, (0.06, size[1] + 0.03, size[2] + 0.03), colors["wood_dark"])
    if not fallen:
        quads.box((x, y, 0.53), axes, (0.2, 0.05, 0.06), colors["black"])


def papers(quads, colors, x, y, z, count, spread, rng):
    for _ in range(count):
        axes = turned(rng.uniform(0, math.pi))
        quads.box((x + rng.gauss(0, spread), y + rng.gauss(0, spread), z + 0.012), axes, (0.22, 0.3, 0.012), colors["paper"])


def pipe(name, points, radius, material, sides=8):
    return tube(name, points, [radius] * len(points), material, sides=sides)


def text(words, size, at, facing=0.0, ink=SIGN_INK):
    """Des lettres en relief ; `facing` : le cap (degrés) vers lequel elles regardent."""
    letters = lettering(words, size, ink, at)
    letters.rotation_euler = (math.pi / 2, 0, math.pi / 2 + math.radians(facing))
    return letters


def sign(quads, colors, side, u, z, words, size, wide, facing):
    """Un panneau d'acier au mur et son texte."""
    side.block(quads, (u - wide / 2, u + wide / 2), (z - size * 0.75, z + size * 0.75), (0.0, 0.34), colors["iron_dark"])
    return text(words, size, side.point(u, z, 0.35), facing)


def glowing(name, color, power):
    return flat_material(f"gb_{name}", color, emission=power)
